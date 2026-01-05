
# API Usage and Instructions

## Uruchomienie API

Aby uruchomić API:
1. Upewnij się, że wszystkie zależności są zainstalowane (np. FastAPI, uvicorn, prometheus-fastapi-instrumentator).
2. Aktywuj odpowiednie środowisko (np. `agent-env39`).
3. Uruchom serwer FastAPI:
   ```bash
   uvicorn src.api.app:app --reload --port 8000
   ```
   
## Dostęp do API

Po uruchomieniu serwera API, aplikacja będzie dostępna pod adresem:
- **Główny adres API:** [http://localhost:8000](http://localhost:8000)
- **Swagger UI (dokumentacja interfejsu):** [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc (alternatywna dokumentacja):** [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **Endpoint metryk:** [http://localhost:8000/metrics](http://localhost:8000/metrics)

## Dodatkowe Informacje

- API automatycznie wystawia metryki dla Prometheusa dzięki pakietowi `prometheus-fastapi-instrumentator`.
- W przypadku problemów, przejrzyj logi serwera oraz sprawdź konfigurację zmiennych środowiskowych.
- Do testowania endpointów możesz używać narzędzi takich jak curl, Postman lub FastAPI TestClient.
