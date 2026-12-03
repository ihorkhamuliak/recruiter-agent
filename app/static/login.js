document.getElementById("login").addEventListener("submit", async (e) => {
  e.preventDefault();
  const error = document.getElementById("error");
  error.textContent = "";
  const r = await fetch("/login", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({password: document.getElementById("password").value}),
  });
  if (r.ok) location.reload();
  else error.textContent = r.status === 429 ? "Za dużo prób, spróbuj za minutę." : "Nieprawidłowe hasło.";
});
