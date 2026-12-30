# PlaceMentor AI — QA & Testing Documentation

## Testing Strategy

PlaceMentor AI combines **automated Pytest testing** and **in-app manual QA test management**.

### Automated Test Suites (`backend/app/tests/`)
- `test_auth.py` — Registration, PBKDF2 password hashing check, duplicate email/roll conflict (409), invalid login (401), JWT logout revocation, password reset one-time token flow, input validation.
- `test_eligibility.py` — Unit tests covering Boundary Value Analysis (CGPA 6.99 vs 7.00), backlogs, branch/year filtering, missing skills, and skill alias matching.
- `test_students_companies_drives.py` — Student profile & skills CRUD, invalid resume file rejection, officer company & drive CRUD, eligibility inspector counts.
- `test_applications_rbac.py` — Student RBAC 403 checks on all officer endpoints, application submission, duplicate application 409 prevention, round scheduling, status transitions.
- `test_ai_modules.py` — NLP resume analysis, TF-IDF recommendation disclaimer & scores, skill gap report generation, chatbot honest fallback disclosure, interview prep filtering, ML RandomForest evaluation & insufficient-data guard.
- `test_analytics.py` — KPI reconciliation against real DB counts, branch filters, CSV export mimetype & headers.
- `test_qa_module.py` — Ensures new test cases start as `not_run` (never pre-marked passed), execution logging & audit history, pass-percentage calculations, QA CSV export.

### Running Tests Locally

```bash
cd backend
pytest -v
```

### Live QA Dashboard (`/qa`)
Placement officers can also:
1. Create/edit/filter manual test cases across modules and priorities.
2. Execute manual runs and log observed actual results.
3. Click **Run Automated Pytest** to execute the actual backend suite and inspect real stdout/counts.
4. Export QA execution reports to CSV.
