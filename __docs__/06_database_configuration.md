---

### __docs__/06_database_configuration.md

```markdown
# Konfiguracja Bazy Danych (TimescaleDB)

## 1. Uruchomienie Kontenerów Docker

Aby uruchomić bazę danych TimescaleDB oraz inne usługi (np. Prometheus) skonfigurowane w pliku `docker-compose.yml`, wykonaj poniższe kroki:

1. **Uruchomienie kontenerów:**
   ```bash
   docker-compose up -d
   ```
2. **Sprawdzenie statusu kontenerów:**
   ```bash
   docker ps
   ```
   Upewnij się, że kontener dla TimescaleDB (oraz inne usługi, jeśli są) jest uruchomiony.

## 2. Weryfikacja Połączenia z Bazą Danych

### a) Połączenie przy użyciu `psql`

1. Uruchom terminal i wpisz polecenie:
   ```bash
   psql -h localhost -p 55432 -U admin -d trading_data
   ```
2. Po udanym połączeniu powinieneś zobaczyć konsolę `psql`, gdzie możesz wykonywać zapytania SQL.

### b) Test Połączenia z Użyciem Python (psycopg2)

1. Upewnij się, że masz skonfigurowany plik `.env` z wymaganymi zmiennymi środowiskowymi (patrz `env.example`)
2. Użyj istniejącego skryptu testowego:
   ```bash
   python utils/test_db_connection.py
   ```
   
   Lub utwórz własny skrypt testowy z poniższą zawartością:
   ```python
   import psycopg2
   import os
   from dotenv import load_dotenv

   # Load environment variables from .env file
   load_dotenv()

   DB_CONFIG = {
       "host": os.getenv("DB_HOST", "localhost"),
       "port": int(os.getenv("DB_PORT", "55432")),
       "dbname": os.getenv("DB_NAME", "trading_data"),
       "user": os.getenv("DB_USER", "admin"),
       "password": os.getenv("DB_PASS")
   }

   try:
       conn = psycopg2.connect(**DB_CONFIG)
       print("Połączenie z TimescaleDB powiodło się!")
       conn.close()
   except Exception as e:
       print("Błąd podczas łączenia z bazą:", e)
   ```
   
   Jeśli wszystko jest skonfigurowane poprawnie, powinieneś zobaczyć komunikat: "Połączenie z TimescaleDB powiodło się!".

## 3. Aktualizacja i Utrzymanie Dokumentacji

- **Aktualizacje:**  
  Wszelkie zmiany w konfiguracji bazy danych należy od razu aktualizować w tym pliku, aby cały zespół miał dostęp do najnowszych informacji.

- **Dostęp:**  
  Dokument ten jest częścią centralnej dokumentacji projektu (folder **__docs__**), co umożliwia łatwy dostęp do informacji o konfiguracji środowiska.
