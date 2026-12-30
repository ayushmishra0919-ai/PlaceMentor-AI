# PlaceMentor AI — System Architecture

## High-Level Architecture

```mermaid
flowchart TB
    subgraph Client["Frontend (React 18 + Vite + Tailwind CSS)"]
        UI1["Student Portal"]
        UI2["Placement Officer Portal"]
        UI3["AI Studio · Analytics BI · QA Dashboard"]
    end

    subgraph API["Backend (Flask REST API + SQLAlchemy + JWT)"]
        AUTH["Auth & RBAC Middleware"]
        CORE["Students · Companies · Drives · Applications"]
        ELIG["Automatic Eligibility Engine"]
        AI["AI/ML Modules (NLP · TF-IDF · Skill Gap · Chatbot · Interview · RF ML)"]
        BI["Analytics Engine (Pandas · NumPy · CSV)"]
        QA["QA Engine (Test Cases · Executions · Live Pytest)"]
    end

    subgraph Data["Persistence & External Services"]
        DB[("MySQL 8.0+ / SQLite Dev")]
        FS["Secure Local Resume Storage (PDF/DOCX)"]
        LLM["Optional LLM API (OpenAI / Gemini via env)"]
    end

    Client -->|"HTTPS / JSON + Bearer JWT"| AUTH
    AUTH --> CORE
    CORE --> ELIG
    AUTH --> AI
    AUTH --> BI
    AUTH --> QA
    CORE --> DB
    AI --> DB
    AI --> FS
    AI -.->|"Only if key configured"| LLM
    BI --> DB
    QA --> DB
```

## Key Design Decisions

1. **Strict Separation of Concerns**: Flask blueprints handle HTTP parsing and serialization; pure domain services (`services/eligibility.py`, `ai/*.py`, `analytics/metrics.py`) contain reusable, unit-testable business logic.
2. **Dual Database Portability**: Schema is authored for MySQL 8.0 (`database/schema.sql`) with full InnoDB FKs, unique constraints, and indexes. SQLAlchemy models also run seamlessly against SQLite for zero-friction local dev and automated isolated Pytest runs.
3. **Security by Default**: PBKDF2-SHA256 password hashing (600,000 iterations), JWT Bearer auth with role decorators, token revocation on logout, magic-byte PDF/DOCX validation, randomized stored filenames, parameterized ORM queries, and ownership enforcement.
4. **Honest AI & Data Ethics**:
   - External LLM calls happen only when API keys exist in `.env`. Otherwise the chatbot and interview generator transparently disclose local knowledge/DB fallback.
   - TF-IDF job similarity scores are explicitly labeled as *similarity*, never selection probability.
   - ML placement prediction excludes post-outcome fields (`placed_package_lpa`, `placed_company_name`), trains/evaluates via stratified split inside a scikit-learn `Pipeline`, refuses to predict when data is insufficient, and warns users that estimates ≠ guarantees.
   - Unexecuted QA test cases remain `not_run` until actually executed.
