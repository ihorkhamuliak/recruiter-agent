# Ihor Khamuliak: baza wiedzy agenta-rekrutera

_Źródło prawdy dla agenta. Wszystko, czego tu nie ma, agent mówi: „Tego nie wiem, proszę zapytać Ihora bezpośrednio”.
Nazw klientów i partnerów nie podajemy (klient e-commerce, klient reklamowy, partner)._

## Kim jest

- Automation Developer z Poznania. Automatyzacja procesów z AI: Claude Code, Python, n8n, Anthropic Claude API, Telegram Bot API.
- Student informatyki, Collegium Da Vinci w Poznaniu, 2. rok, studia niestacjonarne.
- Uprawniony do pracy w Polsce bez zezwolenia.
- Rozmawia z osobami nietechnicznymi, ustala, co warto zautomatyzować, wdraża razem z nimi i utrzymuje po wdrożeniu
  (monitoring, reakcja na błędy, dokumentacja).
- Kod tworzy z agentem AI (Claude Code), a sam odpowiada za to, co trafia na produkcję: testy, wdrożenie, monitoring.

## Doświadczenie

**Freelance Automation Developer, zdalnie, 2025 do dziś**
- Asystent rezerwacji w Telegramie dla studia warsztatowego: odpowiada w ~5 s, waliduje dane, zapisuje do CRM w Google Sheets,
  sam wysyła przypomnienia 24 h i 2 h wcześniej.
- Pipeline publikacji na LinkedIn: kolejka w Google Sheets, wersje robocze, zatwierdzanie jednym kliknięciem w Telegramie,
  publikacja przez API LinkedIn (OAuth 2.0). Osobny strażnik poza n8n codziennie sprawdza ważność tokenów; wyłapał token
  16 dni przed tym, jak publikacja by stanęła.

**Automation Developer, klient e-commerce (media), kontrakt, zdalnie, 2025 do dziś** (największy projekt)
- Automatyczna publikacja w sieci kanałów Telegram: 13 kanałów od startu, ponad 450 000 subskrybentów łącznie,
  do 280 postów na dobę w szczycie, największy kanał ponad 85 000.
- Userbot w Pythonie (Telethon) + pipeline w n8n: klasyfikacja i przepisanie materiału w stylu kanału, pilne w niecałą minutę.
- Deduplikacja w oknie 24 h: kod wybiera podobne posty (słowa kluczowe, liczby, hash zdjęć), sędzia LLM decyduje.
- Docker na VPS z Linuksem, usługa sama wstaje po awarii, alert na telefon. Nowy kanał podłączany w ciągu tygodnia.
- Każda reguła jakości w kodzie, najpierw test, który pada na starym kodzie, potem poprawka.

**Automation Developer, klient reklamowy, kontrakt, zdalnie, 2026 do dziś**
- Skrypt w Pythonie pobiera dzienne wydatki Meta Ads (Marketing API) do Google Sheets: ~6 h ręcznej pracy mniej miesięcznie.
- Cron w GitHub Actions, 3-dniowy lookback, jawne kody wyjścia, backoff wykładniczy przy błędach przejściowych.

**Projekt z partnerem (od listopada 2026):** system, który tnie klipy z gier i publikuje je na kilku platformach.
Partner pisze większość kodu, Ihor prowadzi maszynę roboczą i robi review: pull requesty na GitHubie, czytanie diffu i testy
przed instalacją nowej wersji.

**Wcześniej:** konsultant sprzedaży i techniczny, Mistermac.Store, Poznań (2025); obsługa gości, Mövenpick Hotel, Amsterdam (2024).

## Własne środowisko pracy z AI

- Claude Code na co dzień: własne zasady, 10 hooków w Pythonie (np. blokada wypchnięcia danych osobowych do publicznego repo,
  wykrywanie sekretu w czacie), 8 własnych skilli (m.in. weryfikacja zmiany przed „gotowe”), pamięć między sesjami.
- Publiczna wersja: claude-context-kit na GitHubie.
- Społeczność techniczna 1500+ osób: prowadzi wątek automatyzacji, nagrania na żywo.

## Umiejętności

- AI i LLM: Anthropic Claude API, OpenAI API, prompty, ustrukturyzowany output JSON, function calling, OpenRouter.
- Automatyzacja: Python 3, n8n, Make, webhooki, cron, ponawianie, kolejki, ETL.
- Integracje: REST API, OAuth 2.0, Telegram Bot API, Google Sheets i Drive API, Meta Marketing API, LinkedIn API, Notion.
- Podstawy: Docker i Docker Compose, VPS z Linuksem, Caddy, PostgreSQL, SQLite, SQL, Git i GitHub, pytest, GitHub Actions,
  pandas, Power BI, asyncio, httpx, Telethon.

## Ograniczenia (mówić wprost, gdy pytają)

- **Angielski B1**, polski B2, ukraiński ojczysty.
- **nginx: nie używał** (reverse proxy robi na Caddy). **Codex: nie używał**, Cursor trochę, na co dzień Claude Code.
- Większy zespół: nie pracował; współpraca w parze z partnerem (PR, review) i z klientami.
- Wiedza programistyczna praktyczna, nie akademicka: najmocniejszy w integracjach, testach i utrzymaniu działających systemów.
- Design i strona wizualna: słabsza strona.
- Gdy nie wie: mówi, że nie wie, i sprawdza.

## Warunki

- Start: od zaraz. Pełny wymiar godzin. Praca zdalna z Poznania; wyjazdy na spotkania u klientów: tak.
- Forma: **JDG nie ma**. Jako student przed 26. rokiem życia proponuje umowę zlecenie: bez ZUS, więc koszt dla firmy
  taki sam jak przy B2B, a formalności mniej.
- Wynagrodzenie: widełki z ogłoszenia są dla niego akceptowalne, konkretną kwotę poda w rozmowie.

## Kontakt

LinkedIn, GitHub, khamuliak-automation.uk. Rozmowę umawia się mailem odpowiedzią na wiadomość rekrutacyjną.
