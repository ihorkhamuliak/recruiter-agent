const log = document.getElementById("log");
const form = document.getElementById("ask");
const input = document.getElementById("question");
let history = [];

function bubble(role, text) {
  const div = document.createElement("div");
  div.className = "msg " + role;
  div.textContent = text;  // never innerHTML: model output is plain text
  log.appendChild(div);
  log.scrollTop = log.scrollHeight;
  return div;
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const question = input.value.trim();
  if (!question) return;
  input.value = "";
  bubble("user", question);
  const pending = bubble("assistant", "...");
  const button = form.querySelector("button");
  button.disabled = true;
  try {
    const r = await fetch("/api/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({question, history: history.slice(-10)}),
    });
    const data = await r.json().catch(() => ({}));
    if (r.status === 401) { location.reload(); return; }
    const text = r.ok ? data.answer : (typeof data.detail === "string" ? data.detail : "Błąd zapytania.");
    pending.textContent = text;
    if (r.ok) history.push({role: "user", content: question}, {role: "assistant", content: text});
  } catch {
    pending.textContent = "Brak połączenia. Spróbuj ponownie.";
  } finally {
    button.disabled = false;
    input.focus();
  }
});

input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); }
});

document.getElementById("logout").addEventListener("click", async () => {
  await fetch("/logout", {method: "POST"});
  location.reload();
});
