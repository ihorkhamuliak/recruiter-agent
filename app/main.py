"""HTTP surface: web chat (password -> cookie), REST (Bearer), MCP (Bearer). No admin endpoints exist."""
import contextlib
import contextvars
import logging
import os
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.security import HTTPBearer
from fastapi.staticfiles import StaticFiles
from mcp.server.mcpserver import MCPServer
from mcp.server.transport_security import TransportSecuritySettings
from pydantic import BaseModel, Field, field_validator

from app import agent
from app.guard import Access, Budget, RateLimit

log = logging.getLogger("agent")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")

STATIC = Path(__file__).resolve().parent / "static"
HOSTS = [h.strip() for h in os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1,testserver").split(",") if h.strip()]

access = Access()
limiter = RateLimit(per_minute=15, per_day=150, global_per_day=2000)
login_limiter = RateLimit(per_minute=5, per_day=50, global_per_day=500)
budget = Budget(os.environ.get("SPEND_FILE", "spend.json"))
call_model = None  # tests replace this with a stub
CLIENT_IP = contextvars.ContextVar("client_ip", default="?")  # set per request in gate()
bearer = HTTPBearer(auto_error=False)  # documents the scheme in OpenAPI; checked in _caller


class Turn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class ChatIn(BaseModel):
    question: str = Field(min_length=1, max_length=1500)
    history: list[Turn] = Field(default_factory=list, max_length=10)

    @field_validator("history")
    @classmethod
    def alternating(cls, turns):
        for i, t in enumerate(turns):
            if t.role != ("user" if i % 2 == 0 else "assistant"):
                raise ValueError("history must alternate user/assistant, starting with user")
        if turns and turns[-1].role != "assistant":
            raise ValueError("history must end with an assistant turn")
        return turns


class ChatOut(BaseModel):
    answer: str


class LoginIn(BaseModel):
    password: str = Field(max_length=200)


def answer(question, history, caller):
    """Single path to the model for REST, web and MCP: rate limit, spend cap, call, account."""
    if not limiter.allow(caller):
        raise HTTPException(429, "Too many questions. Please wait a minute.")
    if not budget.can_spend():
        raise HTTPException(503, "The assistant has reached its spending limit. Please contact Ihor directly.")
    text, cost = agent.ask(question, [t.model_dump() for t in history], call_model=call_model)
    budget.add(cost)
    log.info("answered caller=%s q_len=%d cost=%.6f", caller.split(":")[0], len(question), cost)
    return text


# --- MCP ------------------------------------------------------------------------------------------
mcp = MCPServer(name="ihor-khamuliak-recruiter",
                instructions="Ask questions about Ihor Khamuliak as a job candidate: experience, skills, limitations, conditions.")


@mcp.tool(description="Ask the recruiting assistant one question about Ihor Khamuliak (experience, projects, skills, "
                      "limitations, availability, contract). Answers come only from his profile; unknown facts get 'I don't know'.")
def ask_about_ihor(question: str) -> str:
    if not 1 <= len(question) <= 1500:
        return "Question must be 1-1500 characters."
    try:
        return answer(question, [], "mcp:" + CLIENT_IP.get())
    except HTTPException as e:
        return e.detail


mcp_app = mcp.streamable_http_app(
    stateless_http=True, json_response=True,
    transport_security=TransportSecuritySettings(allowed_hosts=HOSTS + [h + ":*" for h in HOSTS],
                                                 allowed_origins=[f"https://{h}" for h in HOSTS]),
)


@contextlib.asynccontextmanager
async def lifespan(_app):
    async with mcp.session_manager.run():
        yield


app = FastAPI(title="Ihor Khamuliak - recruiting assistant API", version="1.0", lifespan=lifespan,
              description="Ask about Ihor as a candidate. Auth: `Authorization: Bearer <API key>`. "
                          "MCP (streamable HTTP, stateless, JSON) at `/mcp`, same key.")
app.router.routes.extend(mcp_app.routes)
app.mount("/static", StaticFiles(directory=STATIC), name="static")

SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self'; frame-ancestors 'none'; base-uri 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
}


@app.middleware("http")
async def gate(request: Request, call_next):
    path = request.url.path
    CLIENT_IP.set(request.client.host if request.client else "?")
    if path == "/mcp" or path.startswith("/mcp/"):
        if not access.check_bearer(request.headers.get("authorization", "")):
            return JSONResponse({"detail": "Missing or invalid API key"}, status_code=401,
                                headers={"WWW-Authenticate": "Bearer"})
        if not limiter.allow("mcp-http:" + CLIENT_IP.get()):
            return JSONResponse({"detail": "Too many requests"}, status_code=429)
    response = await call_next(request)
    if not path.startswith(("/docs", "/redoc")):  # Swagger UI loads its own CDN assets
        response.headers.update(SECURITY_HEADERS)
    return response


def _caller(request: Request):
    """Bearer -> 'api:<ip>'; valid cookie -> 'web:<ip>'; otherwise 401. Per IP, so one flood does not lock others out.
    CSRF: cookie is SameSite=Strict and FastAPI parses only application/json bodies (test_web_login_cookie_flow)."""
    if access.check_bearer(request.headers.get("authorization", "")):
        return "api:" + CLIENT_IP.get()
    if access.check_cookie(request.cookies.get(Access.COOKIE)):
        return "web:" + CLIENT_IP.get()
    raise HTTPException(401, "Missing or invalid credentials", headers={"WWW-Authenticate": "Bearer"})


@app.post("/api/chat", response_model=ChatOut, summary="Ask one question (optionally with previous turns)")
def chat(body: ChatIn, request: Request, _auth=Depends(bearer)):
    return ChatOut(answer=answer(body.question, body.history, _caller(request)))


@app.post("/login", include_in_schema=False)
def login(body: LoginIn, request: Request):
    ip = request.client.host if request.client else "?"
    if not login_limiter.allow(ip):
        raise HTTPException(429, "Too many attempts")
    if not access.check_password(body.password):
        raise HTTPException(401, "Wrong password")
    resp = Response(status_code=204)
    resp.set_cookie(Access.COOKIE, access.issue_cookie(), max_age=Access.TTL, httponly=True,
                    secure=os.environ.get("COOKIE_SECURE", "1") == "1", samesite="strict")
    return resp


@app.post("/logout", include_in_schema=False)
def logout():
    resp = Response(status_code=204)
    resp.delete_cookie(Access.COOKIE)
    return resp


@app.get("/", include_in_schema=False)
def index(request: Request):
    logged_in = access.check_cookie(request.cookies.get(Access.COOKIE))
    return FileResponse(STATIC / ("chat.html" if logged_in else "login.html"))


@app.get("/health", include_in_schema=False)
def health():
    return {"ok": True}
