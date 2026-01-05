# Context Diagram Documentation

## System Overview
[2-3 sentence description of system purpose and value proposition]

## External Entities

### Users/Personas
| Role | Description | Interaction Pattern |
|------|-------------|---------------------|
| [Role] | [Description] | [API/UI/Event] |

### External Systems
| System | Purpose | Integration Method |
|--------|---------|--------------------|
| [System] | [Description] | [REST/DB/Messaging] |

## Key Interactions
```mermaid
graph TD
    System[((System))] -->|HTTP| ExternalAPI
    System -->|SQL| Database
    User[User] -->|HTTPS| System
```

## Decision Log
| Date | Decision | Rationale |
|------|----------|-----------|
| [Date] | [Choice] | [Reason] |
