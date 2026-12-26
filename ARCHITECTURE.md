# Architektura

```
przeglądarka ──hasło→cookie──┐
agent REST ───Bearer─────────┼─► Caddy (TLS) ─► kontener mkm-agent (FastAPI) ─► Claude Haiku 5.5
agent MCP ────Bearer─────────┘                    │
                                                  ├─ knowledge/profile.md (jedyne źródło faktów)
                                                  └─ data/spend.json (licznik kosztów)
```

- **Jeden proces, jedna ścieżka do modelu.** Czat, REST i narzędzie MCP wołają tę samą funkcję `answer()`:
  limit zapytań → budżet → model → zapis kosztu. Nie da się ominąć zabezpieczeń inną drogą.
- **Model bez narzędzi i bez sekretów.** W kontekście jest tylko publiczny profil. Prompt injection nie ma czego wykraść
  ani czego wywołać; najwyżej zmieni ton odpowiedzi w swojej rozmowie. Pytanie trafia do modelu w znacznikach
  `<visitor>` z notą operatora, że to niezaufane dane (znaczniki z treści pytania są usuwane). Brak faktu w profilu = „nie wiem”.
- **Dostęp.** Ludzie: hasło → podpisane HMAC cookie (`HttpOnly`, `Secure`, `SameSite=Strict`), limit prób logowania.
  Agenci: klucz Bearer (REST i MCP). Porównania w stałym czasie. Dostęp wygasa sam 31.01.2027 (`ACCESS_UNTIL`). Brak jakichkolwiek funkcji administracyjnych.
- **Nadużycia.** 15 zapytań/min i 150/dzień na adres IP (osobno czat, REST i MCP), 2000/dzień łącznie; pytanie maks. 1500 znaków,
  historia maks. 10 tur; `max_tokens` 1024.
- **Koszty.** Twardy limit w kodzie: 0,50 USD/dzień i 2,50 USD łącznie (sprawdzany przed każdym wywołaniem),
  plus osobny workspace Anthropic z limitem 3 USD jako drugi bezpiecznik. Klucz tylko dla tego agenta, plik tylko do odczytu.
- **Kontener.** Bez publikowanych portów (osiągalny tylko z Caddy w osobnej sieci Docker), system plików tylko do odczytu,
  bez uprawnień (`cap_drop: ALL`), limit 256 MB RAM. Logi bez treści pytań: długość i koszt.
- **Testy.** 21 testów na atrapie modelu: dostęp, wygaśnięcie dostępu, CSRF, brute force, limity, budżet, injection, MCP.
  Każde zabezpieczenie sprawdzone mutacją: wyłączone powoduje czerwony test.
