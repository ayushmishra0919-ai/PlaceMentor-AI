# PlaceMentor AI

**AI-Powered College Placement Management & Analytics Platform**

![Landing Page](screenshots/01-landing-page.png)

PlaceMentor AI is a full-stack, real-world college placement management platform connecting **students**, **placement officers**, and **AI/ML, Business Intelligence, and QA Automation** workflows in a single cohesive web application.

> **Data Ethics Notice:** The reproducible seed dataset contains **clearly labeled synthetic demo data** (`(Demo)` companies, synthetic cohort students) created for demonstration, analytics visualization, and interview portfolios. It does **not** represent real students or actual college placement outcomes.

---

## Table of Contents
1. [Project Introduction](#1-project-introduction)
2. [Problem Statement](#2-problem-statement)
3. [Objectives](#3-objectives)
4. [Key Features](#4-key-features)
5. [AI & Machine Learning Modules](#5-ai--machine-learning-modules)
6. [Data Analytics & BI Features](#6-data-analytics--bi-features)
7. [QA & Software Testing Module](#7-qa--software-testing-module)
8. [Technology Stack](#8-technology-stack)
9. [System Architecture](#9-system-architecture)
10. [Database ER Diagram](#10-database-er-diagram)
11. [Project Folder Structure](#11-project-folder-structure)
12. [Installation & Local Setup](#12-installation--local-setup)
13. [MySQL Configuration](#13-mysql-configuration)
14. [Backend Startup](#14-backend-startup)
15. [Frontend Startup](#15-frontend-startup)
16. [Environment Variables](#16-environment-variables)
17. [Demo Login Instructions](#17-demo-login-instructions)
18. [API Documentation](#18-api-documentation)
19. [AI Model Explanation](#19-ai-model-explanation)
20. [Testing Instructions](#20-testing-instructions)
21. [Actual Verified Test Results](#21-actual-verified-test-results)
22. [Application Screenshots](#22-application-screenshots)
23. [Future Enhancements & Known Limitations](#23-future-enhancements--known-limitations)
24. [Author Information](#24-author-information)

---

## 1. Project Introduction
PlaceMentor AI replaces fragmented spreadsheets, manual eligibility filtering, and generic resume reviews with an integrated relational web platform featuring automated eligibility checks, Python NLP resume analysis, Scikit-learn TF-IDF job matching, ML placement prediction, interactive Pandas/NumPy analytics, and live Pytest QA reporting.

## 2. Problem Statement
Campus placement cells frequently struggle with:
- Manually checking hundreds of students against differing CGPA, backlog, branch, graduation year, and skill criteria.
- Lack of visibility into why a student is ineligible or which skills they are missing.
- No centralized tracking of interview rounds, recruitment status transitions, and branch/company conversion rates.
- Absence of structured, explainable AI resume analysis, job matching, and automated software quality checks.

## 3. Objectives
- Automate placement eligibility with transparent pass/fail reasons and missing-skill reporting.
- Empower students with self-service profile/resume management, AI recommendations, skill gap roadmaps, chatbot assistance, and interview preparation.
- Equip placement officers with complete company, drive, student directory, application/round management, and CSV exports.
- Provide real-time database-backed analytics and a dedicated QA test management + automated Pytest portal.

## 4. Key Features
### Student Portal (`/student/*`)
- Self-registration with duplicate email/roll-number prevention & strong password validation.
- Profile CRUD: personal details, college, branch, graduation year, CGPA, active backlogs, internships, links, bio.
- Technical & soft skills manager (with categories & proficiency levels), certifications, and projects.
- Secure PDF/DOCX resume upload (extension + magic-byte validation, max 5 MB).
- Live placement drives with automatic eligibility badges, criteria checks, reasons for ineligibility, and one-click apply.
- Application & recruitment round timeline tracking.

### Placement Officer Portal (`/officer/*`)
- Operational KPI dashboard with branch-wise placement chart and conversion funnel.
- Partner company CRUD (add, edit, delete, search).
- Placement drive CRUD with eligibility criteria builder & full **Eligible vs Not Eligible** student inspector modal.
- Student directory with search, branch, CGPA, backlog, and placement-status filters.
- Application status management, interview round scheduling/feedback, automatic placed-status sync, and CSV exports.

### Authentication & Security
- PBKDF2-SHA256 password hashing (600,000 iterations in production config).
- JWT Bearer authentication with role-based access control (`student` vs `officer`).
- Token revocation on logout, hashed one-time password reset tokens, SQLAlchemy ORM parameterization, ownership checks, and strict upload validation.

## 5. AI & Machine Learning Modules
All six AI/ML modules run real Python backend implementations under `backend/app/ai/`:
1. **AI Resume Analyzer (`resume_analyzer.py`)** — Extracts PDF (`pypdf`) / DOCX (`python-docx`) text, identifies programming languages, skills, education, projects, certifications, experience, and contact signals, compares against target drive skills, and produces heuristic scores & improvement suggestions.
2. **Job Recommendation Engine (`recommender.py`)** — Scikit-learn `TfidfVectorizer` + `cosine_similarity` blended with required skill overlap. Clearly discloses that match % represents similarity, **not** selection probability.
3. **Skill Gap Analysis (`skill_gap.py`)** — Compares profile + resume skills against a target role or drive, flags missing or beginner-level skills, builds a prioritized learning roadmap, and persists reports to `skill_gap_reports`.
4. **AI Placement Assistant Chatbot (`chatbot.py`)** — Grounded in live database eligibility/application data. Uses OpenAI or Gemini **only** when configured via environment variables; otherwise transparently discloses its local knowledge & DB fallback mode.
5. **Interview Preparation (`interview_prep.py`)** — Domain- and difficulty-filtered Q&A with model answers & tips across Python, SQL, OOP, Data Analytics, QA Testing, Software Development, and HR (LLM when configured, structured local bank otherwise).
6. **Placement Prediction (`predictor.py`)** — Scikit-learn `RandomForestClassifier` inside a `Pipeline` + `ColumnTransformer` with stratified train/test splitting, strict leakage prevention, evaluation metrics, feature importance chart, and an insufficient-data guard.

## 6. Data Analytics & BI Features
Computed dynamically via SQLAlchemy, **Pandas**, and **NumPy** (`backend/app/analytics/metrics.py`):
- Total students, placed/unplaced/in-process counts, placement percentage, average/median/highest package, total companies, active drives, conversion rate.
- Branch-wise placement breakdown, company-wise recruitment summary, monthly application & selection trends, CGPA band vs placement outcome, eligible vs ineligible student donut, and 4-stage conversion funnel.
- Filters for academic year, branch, company, and placement status.
- Authenticated officer **CSV report exports** (`students`, `applications`, `drives`).

## 7. QA & Software Testing Module
- **18 pre-defined test scenarios** (`TC-001` through `TC-018`) covering registration, login, invalid creds, duplicate prevention, profile updates, resume upload, drives, eligibility, applications, RBAC, analytics, CSV export, and all AI modules.
- **Honest status policy**: Newly created/seeded test cases are initialized as `not_run` — never falsely pre-marked passed.
- Create/edit test cases, log manual/automated executions with audit history (`test_executions`), filter by module/status/priority, export QA CSV reports, and execute the live backend **Pytest** suite directly from `/qa`.

## 8. Technology Stack
- **Frontend:** React 18, Vite 6, JavaScript, Tailwind CSS v4, React Router v6, Axios, Recharts, Lucide React
- **Backend:** Python 3.13, Flask 3, Flask-CORS, Flask-JWT-Extended, Flask-SQLAlchemy, SQLAlchemy 2, Werkzeug
- **Database:** MySQL 8.0+ (InnoDB, `schema.sql` / `seed.sql`), portable SQLite mode for zero-config local dev & isolated Pytest runs
- **AI/ML & Analytics:** Pandas, NumPy, Scikit-learn, pypdf, python-docx, TF-IDF, Cosine Similarity, RandomForestClassifier, optional OpenAI/Gemini REST APIs
- **Testing & Tooling:** Pytest, Git, GitHub, Postman

## 9. System Architecture
See full architecture details in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

```mermaid
flowchart LR
    React["React + Vite + Tailwind"] -->|JSON + JWT| Flask["Flask REST API"]
    Flask --> Auth["RBAC & JWT"]
    Flask --> Elig["Eligibility Engine"]
    Flask --> AI["AI/ML Modules (NLP, TF-IDF, RF)"]
    Flask --> BI["Pandas & NumPy Analytics"]
    Flask --> QA["QA & Live Pytest"]
    Flask --> DB[("MySQL 8.0 / SQLite")]
```

## 10. Database ER Diagram
Full relational diagram and integrity rules: [`database/er-diagram/ER_DIAGRAM.md`](database/er-diagram/ER_DIAGRAM.md) and [`database/er-diagram/er_diagram.svg`](database/er-diagram/er_diagram.svg).

![ER Diagram](database/er-diagram/er_diagram.svg)

## 11. Project Folder Structure
```text
PlaceMentor-AI/
├── frontend/
│   ├── src/
│   │   ├── components/         # Reusable UI primitives (StatCard, StatusBadge, Modal, etc.)
│   │   ├── context/            # AuthContext, ToastContext
│   │   ├── layouts/            # Responsive DashboardLayout with sidebar & notifications
│   │   ├── pages/
│   │   │   ├── student/        # StudentDashboard, StudentProfile, StudentDrives, StudentApplications
│   │   │   ├── officer/        # OfficerDashboard, OfficerCompanies, OfficerDrives, OfficerStudents, OfficerApplications
│   │   │   ├── LandingPage.jsx
│   │   │   ├── AuthPages.jsx   # Login, Register, ForgotPassword, ResetPassword
│   │   │   ├── AIStudioPage.jsx
│   │   │   ├── AnalyticsPage.jsx
│   │   │   └── QADashboardPage.jsx
│   │   ├── services/           # Axios client & authenticated CSV downloader
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── backend/
│   ├── app/
│   │   ├── ai/                 # resume_analyzer, recommender, skill_gap, chatbot, interview_prep, predictor
│   │   ├── analytics/          # Pandas/NumPy BI & CSV engine
│   │   ├── models/             # 16 SQLAlchemy relational models
│   │   ├── routes/             # auth, students, companies, drives, applications, ai, analytics, qa
│   │   ├── services/           # eligibility engine, security helpers, demo seeder
│   │   ├── tests/              # 28 automated Pytest unit & integration tests
│   │   ├── utils/              # validators
│   │   ├── __init__.py
│   │   ├── config.py
│   │   └── extensions.py
│   ├── uploads/
│   ├── requirements.txt
│   ├── run.py
│   └── seed_db.py
├── database/
│   ├── schema.sql              # MySQL 8.0 DDL (16 tables)
│   ├── seed.sql                # Master demo company catalog SQL
│   ├── SETUP.md
│   └── er-diagram/
│       ├── ER_DIAGRAM.md
│       └── er_diagram.svg
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API_DOCUMENTATION.md
│   ├── TESTING_DOCUMENTATION.md
│   └── AI_MODEL_DOCUMENTATION.md
├── screenshots/                # Real captured UI screenshots
├── .env.example
├── .gitignore
└── README.md
```

## 12. Installation & Local Setup
```bash
git clone https://github.com/ayushmishra0919-ai/PlaceMentor-AI.git
cd PlaceMentor-AI
cp .env.example backend/.env
```

## 13. MySQL Configuration
See [`database/SETUP.md`](database/SETUP.md) for full details.
```bash
mysql -u root -p < database/schema.sql
```
Then set `DATABASE_URL` in `backend/.env`:
```env
DATABASE_URL=mysql+pymysql://placementor_user:YOUR_PASSWORD@127.0.0.1:3306/placementor_ai
```
*(For quick local evaluation without MySQL credentials, leave `DATABASE_URL` pointing to `sqlite:///placementor_dev.db`.)*

## 14. Backend Startup
```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
python seed_db.py
python run.py
```
Backend API runs at `http://127.0.0.1:5000` (health check: `GET /api/health`).

## 15. Frontend Startup
```bash
cd frontend
npm install
npm run dev
```
Frontend runs at `http://localhost:5173` (production build: `npm run build`).

## 16. Environment Variables
All keys are documented in [`.env.example`](.env.example). Never commit `.env` or secret keys.
- `SECRET_KEY`, `JWT_SECRET_KEY`, `JWT_ACCESS_TOKEN_EXPIRES_MINUTES`
- `DATABASE_URL` (MySQL 8.0 or SQLite fallback)
- `CORS_ORIGINS`, `UPLOAD_FOLDER`, `MAX_CONTENT_LENGTH_MB`
- Optional LLM: `LLM_PROVIDER` (`none` | `openai` | `gemini`), `OPENAI_API_KEY`, `OPENAI_MODEL`, `GEMINI_API_KEY`, `GEMINI_MODEL`
- Demo seeder: `DEMO_OFFICER_PASSWORD`, `DEMO_STUDENT_PASSWORD`

## 17. Demo Login Instructions
After running `python backend/seed_db.py`:
- **Student Demo Email:** `student@placementor.demo` (password from `DEMO_STUDENT_PASSWORD` in `.env`; default local dev template in `.env.example`)
- **Officer Demo Email:** `officer@placementor.demo` (password from `DEMO_OFFICER_PASSWORD` in `.env`; default local dev template in `.env.example`)

*(For security, change demo passwords before any public deployment.)*

## 18. API Documentation
Complete endpoint reference, auth requirements, parameters, and response shapes: [`docs/API_DOCUMENTATION.md`](docs/API_DOCUMENTATION.md).

## 19. AI Model Explanation
Detailed NLP, TF-IDF cosine similarity, skill gap mapping, chatbot disclosure, interview prep, and RandomForest leakage-prevention documentation: [`docs/AI_MODEL_DOCUMENTATION.md`](docs/AI_MODEL_DOCUMENTATION.md).

## 20. Testing Instructions
See [`docs/TESTING_DOCUMENTATION.md`](docs/TESTING_DOCUMENTATION.md).
```bash
cd backend
pytest app/tests -v
```
You can also trigger the live suite inside the web app from **QA Testing Suite → Run Automated Pytest** while signed in as a Placement Officer.

## 21. Actual Verified Test Results
Results from executing the real test suite and live browser verification:
- **Backend Pytest CLI (`pytest app/tests -v`):** `28 passed, 0 failed, 52 SQLAlchemy 2.0 deprecation warnings in 15.48s`
- **In-App QA Dashboard Live Pytest (`POST /api/qa/run-automated`):** `PASSED: 28, FAILED: 0` (`28 passed, 52 warnings in 19.50s`, total round-trip `39,593 ms`)
- **Frontend Production Build (`npm run build`):** Passed cleanly (`2,085 modules transformed`, zero errors)
- **End-to-End Browser Verification (`http://127.0.0.1:5173`):** All 10 major workflows (Landing, Student Login/Dashboard/Drives, AI Recommendations/Chatbot/ML Prediction, Analytics BI, Logout, Officer Login/Dashboard/Eligibility Modal, QA Testing Suite + live Pytest) passed with **zero console errors** and **zero HTTP 4xx/5xx API errors**.
- **Manual QA Matrix (`TC-001`–`TC-018`):** Honestly initialized as `Not Run` in fresh databases until manually executed and logged.

## 22. Application Screenshots
All screenshots below were captured directly from the live running PlaceMentor AI application:

| Student Dashboard | Student Drives & Eligibility |
| :---: | :---: |
| ![Student Dashboard](screenshots/02-student-dashboard.png) | ![Student Drives](screenshots/03-student-drives-eligibility.png) |

| AI Job Recommendations (TF-IDF) | AI Placement Assistant Chatbot |
| :---: | :---: |
| ![AI Recommendations](screenshots/04-ai-job-recommendations.png) | ![AI Chatbot](screenshots/05-ai-chatbot.png) |

| ML Placement Prediction & Metrics | Analytics & BI Charts |
| :---: | :---: |
| ![ML Prediction](screenshots/06-ai-ml-prediction.png) | ![Analytics BI](screenshots/07-analytics-bi.png) |

| Officer Dashboard | Drive Eligibility Inspector |
| :---: | :---: |
| ![Officer Dashboard](screenshots/08-officer-dashboard.png) | ![Eligibility Modal](screenshots/09-officer-eligibility-modal.png) |

| QA Testing Suite & Live Pytest Output |
| :---: |
| ![QA Dashboard](screenshots/10-qa-pytest-dashboard.png) |

## 23. Future Enhancements & Known Limitations
**Known Limitations (Honest Disclosure):**
- Local environment MySQL root account requires user-supplied credentials, so live verification ran against SQLite via SQLAlchemy's portable schema; `database/schema.sql` and `PyMySQL` are included and ready for MySQL 8.0 deployment.
- No external LLM API key is configured by default; chatbot and interview prep transparently run in local fallback mode until keys are added to `.env`.
- Password reset token preview (`dev_reset_token`) is returned for local evaluation because SMTP email delivery is not configured.
- JWT logout revocation uses an in-memory set (use Redis for multi-worker deployments).
- 52 non-blocking SQLAlchemy 2.0 `LegacyAPIWarning` notices remain for `Query.get()` calls; migrate to `db.session.get()` in a follow-up cleanup.
- Synthetic demo cohort achieves high separation on ML evaluation metrics (`Accuracy: 100%` on 10 held-out demo rows) — real historical college data will exhibit noisier, realistic metrics.

**Future Enhancements:**
- Redis-backed JWT blocklist and Celery async resume parsing queue.
- SMTP transactional emails for password reset & drive notifications.
- Alembic database migrations and Docker Compose deployment (Nginx + Gunicorn + MySQL 8.0).
- Frontend route-level code splitting to reduce bundle chunk size.

## 24. Author Information
- **Author:** Ayush Mishra
- **GitHub:** [@ayushmishra0919-ai](https://github.com/ayushmishra0919-ai)
- **Repository:** [PlaceMentor-AI](https://github.com/ayushmishra0919-ai/PlaceMentor-AI)
