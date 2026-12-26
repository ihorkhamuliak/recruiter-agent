# Agent rekrutacyjny Ihora Khamuliaka

Agent odpowiada na pytania o Ihora jako kandydata: doświadczenie, projekty, umiejętności, ograniczenia i warunki.
Odpowiada tylko na podstawie [`knowledge/profile.md`](knowledge/profile.md). Czego tam nie ma, tego nie zgaduje.

- Czat w przeglądarce: `https://agent.khamuliak-automation.uk` (hasło dostępu)
- REST API: `POST /api/chat`, dokumentacja OpenAPI: `/docs`, `/openapi.json` (klucz API)
- MCP (streamable HTTP, bezstanowy, JSON): `/mcp`, narzędzie `ask_about_ihor` (ten sam klucz API)

Hasło i klucz API przekazuję osobno (link jednorazowy). Dostęp działa do 31.01.2027.

## REST

```bash
curl -s https://agent.khamuliak-automation.uk/api/chat \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"question": "Jakie ma doświadczenie z n8n?"}'
# {"answer": "..."}
```

Kontynuacja rozmowy: przekaż poprzednie tury w `history` (na przemian user/assistant, maks. 10, zaczyna się od user, kończy na assistant):

```json
{"question": "A jakie ma ograniczenia?",
 "history": [{"role": "user", "content": "Jakie ma doświadczenie z n8n?"},
             {"role": "assistant", "content": "..."}]}
```

Kody: `401` brak lub zły klucz, `422` niepoprawne dane (pytanie 1-1500 znaków), `429` limit zapytań, `503` wyczerpany budżet.

## MCP

Konfiguracja klienta MCP (np. Claude Code, Claude Desktop, własny agent):

```json
{"mcpServers": {"ihor-recruiter": {
  "type": "http",
  "url": "https://agent.khamuliak-automation.uk/mcp",
  "headers": {"Authorization": "Bearer <API_KEY>"}}}}
```

Surowe wywołanie (JSON-RPC):

```bash
curl -s https://agent.khamuliak-automation.uk/mcp \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"ask_about_ihor","arguments":{"question":"Czy zna Dockera?"}}}'
```

## Uruchomienie u siebie

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt pytest httpx
.venv/bin/python -m pytest -q tests        # testy na atrapie modelu, bez klucza i bez kosztów
cp .env.example .env                        # hasła 16+ znaków
echo "<klucz Anthropic>" > anthropic_key && mkdir -p data
docker compose up -d --build
```

Architektura i decyzje: [ARCHITECTURE.md](ARCHITECTURE.md).
