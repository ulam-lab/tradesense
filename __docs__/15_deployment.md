# Deployment Instructions

## Środowisko produkcyjne

### Wymagania
- Docker
- Docker Compose
- Plik `.env` z wymaganymi zmiennymi środowiskowymi (patrz sekcja "Konfiguracja zmiennych środowiskowych")
- Upewnij się, że wszystkie zależności (wymienione w requirements.txt) są zainstalowane

## Konfiguracja zmiennych środowiskowych

**WAŻNE:** Przed uruchomieniem projektu, skopiuj plik `env.example` do `.env` i uzupełnij go swoimi danymi:

```bash
cp env.example .env
```

Następnie edytuj plik `.env` i uzupełnij wszystkie wymagane wartości:
- `BINANCE_API_KEY` i `BINANCE_API_SECRET` - Twoje klucze API z Binance
- `DB_PASS` - Bezpieczne hasło do bazy danych
- `POSTGRES_PASSWORD` - To samo hasło co DB_PASS
- `GRAFANA_ADMIN_PASSWORD` - Bezpieczne hasło do Grafany

**NIGDY nie commituj pliku `.env` do repozytorium!**

## Dockerfile
Utwórz plik `Dockerfile` w głównym katalogu projektu:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Kopiowanie zależności
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Kopiowanie kodu
COPY src/ ./src/
COPY __docs__/ ./__docs__/
COPY __tests__/ ./__tests__/
COPY scripts/ ./scripts/

# Domyślny port
EXPOSE 8000

# Uruchomienie aplikacji
CMD ["uvicorn", "src.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

## docker-compose.yml
W pliku `docker-compose.yml` mamy skonfigurowane usługi:
- **TimescaleDB** – baza danych
- **Prometheus** – zbieranie metryk
- **Grafana** – wizualizacja metryk

Przykładowa konfiguracja:
```yaml
services:
  prometheus:
    image: prom/prometheus:latest
    container_name: prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml

  grafana:
    image: grafana/grafana:latest
    container_name: grafana
    ports:
      - "3300:3000"
    environment:
      - GF_SECURITY_ADMIN_USER=${GRAFANA_ADMIN_USER:-admin}
      - GF_SECURITY_ADMIN_PASSWORD=${GRAFANA_ADMIN_PASSWORD}
    volumes:
      - ./monitoring/grafana.ini:/etc/grafana/grafana.ini
      - grafana_data:/var/lib/grafana
    restart: unless-stopped

  timescaledb:
    image: timescale/timescaledb:latest-pg14
    container_name: timescaledb
    environment:
      - POSTGRES_USER=${POSTGRES_USER:-admin}
      - POSTGRES_PASSWORD=${POSTGRES_PASSWORD}
      - POSTGRES_DB=${POSTGRES_DB:-trading_data}
      - POSTGRES_HOST_AUTH_METHOD=trust
    ports:
      - "55432:5432"
    volumes:
      - timescale_data:/var/lib/postgresql/data
    restart: unless-stopped

  api:
    build: .
    container_name: trading_agent_api
    ports:
      - "8000:8000"
    depends_on:
      - timescaledb

volumes:
  timescale_data:
  grafana_data:
```

## Deployment Workflow

1. **Budowanie obrazu:**
   ```bash
   docker build -t trading-agent:latest .
   ```

2. **Uruchomienie kontenerów:**
   ```bash
   docker-compose up -d
   ```

3. **Weryfikacja działania:**
   - API: [http://localhost:8000/docs](http://localhost:8000/docs)
   - Prometheus: [http://localhost:9090/targets](http://localhost:9090/targets)
   - Grafana: [http://localhost:3300](http://localhost:3300)  
     (Dane logowania: użyj wartości z .env - GRAFANA_ADMIN_USER / GRAFANA_ADMIN_PASSWORD)

4. **Backup i Monitoring:**
   - Zadbaj o regularne backupy danych bazy TimescaleDB.
   - Monitoruj metryki systemu przez dashboardy Grafany i zapytania w Prometheusie.

## Dodatkowe Konfiguracje

- **Zmienne Środowiskowe:**  
  Projekt korzysta z pliku `.env` dla wszystkich poufnych danych (hasła, klucze API).
  Plik `.env` jest ignorowany przez Git i nie powinien być nigdy commitowany do repozytorium.
  
- **Bezpieczeństwo:**
  - Używaj silnych haseł w środowisku produkcyjnym
  - Regularnie rotuj klucze API Binance
  - Ogranicz uprawnienia kluczy API tylko do niezbędnych operacji (tylko odczyt dla danych rynkowych)
  
- **Skalowanie:**  
  W razie wzrostu obciążenia rozważ skalowanie usługi API (np. przy użyciu Docker Swarm lub Kubernetes).

## Finalne Kroki

- Testy produkcyjne – wykonaj testy integracyjne w środowisku produkcyjnym.
- Monitoring – regularnie sprawdzaj dashboardy i logi.
- Dokumentacja – upewnij się, że cały zespół ma dostęp do tej dokumentacji i instrukcji wdrożenia.