# Plan Projektu

## Harmonogram Sprintów

| Sprint | Czas trwania      | Kluczowe zadania                                                                                                                      |
|--------|-------------------|----------------------------------------------------------------------------------------------------------------------------------------|
| 1      | 1-2 tygodnie      | Planowanie, konfiguracja środowiska (agent-env, TimescaleDB), utworzenie repozytorium, dokumentacja w folderze __docs__.               |
| 2      | 1-2 tygodnie      | Import i walidacja danych, eksploracja danych, przygotowanie skryptów ETL.                                                             |
| 3      | 1-2 tygodnie      | Implementacja strategii long (interwał 5m), integracja wskaźników technicznych, wstępne testy na danych historycznych.                   |
| 4      | 2-3 tygodnie      | Implementacja Genetic Algorithms, uruchomienie eksperymentów, monitorowanie przy użyciu MLflow i TensorBoard.                            |
| 5      | 2-3 tygodnie      | Rozszerzenie eksperymentów (CMA-ES), integracja mikroserwisowa (REST/gRPC), aktualizacja dokumentacji technicznej.                        |
| 6      | 1-2 tygodnie      | Testy integracyjne i systemowe, optymalizacja modeli, wdrożenie narzędzi monitorujących (Prometheus, Grafana).                             |
| 7      | 1-2 tygodnie      | Finalizacja systemu, wdrożenie produkcyjne, pełna dokumentacja, prezentacja wyników, retrospektywa i plan dalszego rozwoju.               |

## Role w Zespole
- **PM (Project Manager):** Zarządza planowaniem sprintów, koordynacją zespołu i monitorowaniem postępów.
- **Software Architect:** Projektuje architekturę systemu i planuje integrację komponentów.
- **Senior Developer:** Odpowiada za implementację kluczowych modułów oraz integrację systemu.
- **Data Analyst:** Analiza danych historycznych i przygotowanie zbiorów danych.
- **Data Scientist:** Eksploracja danych, inżynieria cech i przygotowanie modeli ML.
- **ML Specialist:** Implementacja algorytmów Genetic Algorithms i eksperymenty ML.
- **QA:** Testowanie modułów i zapewnienie jakości oprogramowania.

## Kluczowe Kamienie Milowe Sprintu 1
- Ustalenie wymagań projektowych.
- Sporządzenie dokumentacji w formacie Markdown w folderze __docs__.
- Konfiguracja środowiska (Anaconda - agent-env).
- Utworzenie repozytorium oraz wstępna konfiguracja TimescaleDB.
