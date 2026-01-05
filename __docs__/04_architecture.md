# Architektura Systemu

## Diagram Architektury
```mermaid
flowchart TD
    A[Użytkownik] --> B[REST API]
    B --> C[Moduł ML]
    B --> D[TimescaleDB]
    C --> D
    C --> E[Genetic Algorithms]
    C --> F[CMA-ES (opcjonalnie)]
    E --> C
    F --> C
