"""Access, rate limit and spend cap. State that must survive a restart (spend) lives in a JSON file."""
import hashlib
import hmac
import json
import os
import threading
import time
from collections import defaultdict, deque
from datetime import date, datetime, timezone
from pathlib import Path


def _secret(name):
    value = os.environ.get(name, "")
    if len(value) < 16:
        raise RuntimeError(f"{name} must be set (16+ chars)")
    return value


class Access:
    """Web: password -> signed cookie. Agents: Bearer API key. Constant-time comparisons.
    Everything stops working after ACCESS_UNTIL (access only for the evaluation period)."""
    COOKIE = "session"
    TTL = 14 * 24 * 3600

    def __init__(self):
        self.password = _secret("WEB_PASSWORD")
        self.api_key = _secret("API_KEY")
        self.signing = _secret("SESSION_SECRET").encode()
        self.until = date.fromisoformat(os.environ.get("ACCESS_UNTIL", "2026-12-31"))

    def active(self):
        return date.today() <= self.until

    def check_password(self, given):
        return self.active() and hmac.compare_digest(given.encode(), self.password.encode())

    def check_bearer(self, header):
        token = header[7:] if header.startswith("Bearer ") else ""
        return self.active() and bool(token) and hmac.compare_digest(token.encode(), self.api_key.encode())

    def issue_cookie(self):
        expires = str(int(time.time()) + self.TTL)
        return expires + "." + hmac.new(self.signing, expires.encode(), hashlib.sha256).hexdigest()

    def check_cookie(self, value):
        expires, _, sig = (value or "").partition(".")
        good = hmac.new(self.signing, expires.encode(), hashlib.sha256).hexdigest()
        return (self.active() and expires.isdigit() and hmac.compare_digest(sig, good)
                and int(expires) > time.time())


class RateLimit:
    """Sliding windows per caller: per minute and per day, plus one global daily ceiling."""

    def __init__(self, per_minute=10, per_day=150, global_per_day=600, clock=time.time):
        self.limits = {60: per_minute, 86400: per_day}
        self.global_per_day = global_per_day
        self.clock = clock
        self.hits = defaultdict(deque)
        self.global_hits = deque()
        self.lock = threading.Lock()

    def allow(self, caller):
        now = self.clock()
        with self.lock:
            q = self.hits[caller]
            while q and q[0] <= now - 86400:
                q.popleft()
            while self.global_hits and self.global_hits[0] <= now - 86400:
                self.global_hits.popleft()
            if len(self.global_hits) >= self.global_per_day:
                return False
            for window, limit in self.limits.items():
                if sum(1 for t in q if t > now - window) >= limit:
                    return False
            q.append(now)
            self.global_hits.append(now)
            return True


class Budget:
    """Hard USD caps checked before every model call; the provider-side workspace limit is the second fence."""

    def __init__(self, path, daily_usd=0.50, total_usd=2.50):
        self.path = Path(path)
        self.daily, self.total = daily_usd, total_usd
        self.lock = threading.Lock()

    def _load(self):
        if self.path.exists():
            return json.loads(self.path.read_text(encoding="utf-8"))
        return {"total": 0.0, "days": {}}

    def can_spend(self):
        with self.lock:
            s = self._load()
            return s["total"] < self.total and s["days"].get(date.today().isoformat(), 0.0) < self.daily

    def add(self, usd):
        with self.lock:
            s = self._load()
            day = date.today().isoformat()
            s["total"] = round(s["total"] + usd, 6)
            s["days"][day] = round(s["days"].get(day, 0.0) + usd, 6)
            s["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(s), encoding="utf-8")
            tmp.replace(self.path)
