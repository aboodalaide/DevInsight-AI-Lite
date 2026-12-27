# Week 02 — System Design Diagrams

Project: DevInsight AI Lite  
Author: Abdulrhman Younis (@aboodalaide)

These diagrams describe the planned system. They are design views, not evidence that each component is implemented.

## 1. Use-case view

```mermaid
flowchart LR
    Reporter([Reporter])
    Developer([Developer])
    Admin([Administrator])
    System((DevInsight AI Lite))

    Reporter --> UC1[Submit issue]
    Reporter --> UC2[View own issues]
    Reporter --> UC3[Search and filter]
    Reporter --> UC4[View duplicate suggestions]

    Developer --> UC5[View assigned issues]
    Developer --> UC6[Update issue status]
    Developer --> UC3
    Developer --> UC4
    Developer --> UC7[View classification suggestion]

    Admin --> UC8[Manage users]
    Admin --> UC9[Assign issues]
    Admin --> UC10[View issue statistics]
    Admin --> UC3

    UC1 --- System
    UC2 --- System
    UC3 --- System
    UC4 --- System
    UC5 --- System
    UC6 --- System
    UC7 --- System
    UC8 --- System
    UC9 --- System
    UC10 --- System
```

## 2. Entity-Relationship Diagram

```mermaid
erDiagram
    USER ||--o{ ISSUE : reports
    USER o|--o{ ISSUE : "is assigned"
    ISSUE }o--o| CATEGORY : "has predicted category"

    USER {
        int id PK
        string username UK
        string password_hash
        string role
        datetime created_at
    }
    ISSUE {
        int id PK
        string title
        text description
        string priority
        string status
        int reporter_id FK
        int assignee_id FK
        int category_id FK
        datetime created_at
        datetime updated_at
    }
    CATEGORY {
        int id PK
        string name UK
        string description
    }
```

Relationship notes:
- Each Issue has exactly one Reporter (a User); one User may report many Issues.
- An Issue may have zero or one assigned Developer; a User may be assigned many Issues.
- An Issue may have zero or one predicted Category; a Category may describe many Issues.
- The model prediction is stored as a suggestion and can be reviewed by a human.

## 3. System architecture (container-level)

```mermaid
flowchart TB
    Browser[Browser UI<br/>Jinja2 + Bootstrap + JavaScript]
    API[FastAPI application<br/>Routes + validation + authorization]
    DB[(Relational database<br/>SQLite locally / PostgreSQL in deployment)]
    ML[ML services<br/>TF-IDF + classifier]
    Similarity[Duplicate suggestion<br/>TF-IDF + cosine similarity]
    ModelFiles[(Versioned model artifacts)]

    Browser <-->|HTTPS / HTML forms or fetch| API
    API <-->|SQLAlchemy sessions| DB
    API -->|Issue text| ML
    API -->|Issue text and existing reports| Similarity
    ML --> ModelFiles
    Similarity --> ModelFiles
```

## 4. Key design decisions
- FastAPI owns request validation, authorization and HTTP responses.
- SQLAlchemy is the persistence boundary; database configuration is supplied through environment settings.
- SQLite is the local development database. Week 07 deployment target is Neon PostgreSQL.
- The browser improves usability but server-side validation remains authoritative.
- The classifier and similarity feature are separate services so issue management can continue if an ML artifact is unavailable.
- Passwords are stored as hashes, never as plain text.

## 5. Requirement traceability
See [BACKLOG.md](BACKLOG.md) for the requirement-to-feature-to-work-item mapping.
