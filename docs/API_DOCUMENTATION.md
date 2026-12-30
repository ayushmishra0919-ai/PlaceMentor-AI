# PlaceMentor AI — REST API Documentation

Base URL (local): `http://127.0.0.1:5000/api`  
Protected routes require header: `Authorization: Bearer <access_token>`

## Health
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/health` | Public | API status, DB connectivity & dialect, LLM config status |

## Authentication (`/api/auth`)
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/register` | Public | Register student account (duplicate email/roll returns 409) |
| POST | `/auth/login` | Public | Authenticate student or officer, returns JWT |
| POST | `/auth/logout` | JWT | Revoke current JWT token JTI |
| GET | `/auth/me` | JWT | Get current authenticated user & profile |
| POST | `/auth/forgot-password` | Public | Create hashed, expiring reset token |
| POST | `/auth/reset-password` | Public | Consume one-time token and update password |

## Students (`/api/students`)
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/students` | Officer | Search & filter students (`search`, `branch`, `min_cgpa`, `max_backlogs`, `placement_status`, `graduation_year`) |
| GET | `/students/me` | Student | Read own full profile (skills, certs, projects, active resume) |
| PUT/PATCH | `/students/me` | Student | Update own academic & contact details |
| GET | `/students/<id>` | Owner/Officer | Read specific student profile |
| PUT/PATCH | `/students/<id>` | Owner/Officer | Update profile (only Officer can override placement status/package) |
| POST | `/students/me/skills` | Student | Add or update skill |
| DELETE | `/students/me/skills/<id>` | Student | Remove skill |
| POST | `/students/me/certifications` | Student | Add certification |
| DELETE | `/students/me/certifications/<id>` | Student | Remove certification |
| POST | `/students/me/projects` | Student | Add project |
| DELETE | `/students/me/projects/<id>` | Student | Remove project |
| POST | `/students/me/resume` | Student | Upload PDF/DOCX resume (`multipart/form-data`, field `resume`) & run NLP |
| GET | `/students/me/resume` | Student | Retrieve active resume metadata & analysis |
| GET | `/students/me/dashboard-summary` | Student | Live student KPIs, upcoming rounds, recent applications |

## Companies (`/api/companies`)
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/companies` | JWT | List/search companies |
| GET | `/companies/<id>` | JWT | Company detail |
| POST | `/companies` | Officer | Create company |
| PUT/PATCH | `/companies/<id>` | Officer | Update company |
| DELETE | `/companies/<id>` | Officer | Delete company (cascades drives) |

## Placement Drives (`/api/drives`)
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/drives` | JWT | List drives (`status`, `search`, `company_id`, `eligible_only`) |
| GET | `/drives/<id>` | JWT | Drive detail (+ live student eligibility if student) |
| POST | `/drives` | Officer | Create drive with eligibility criteria |
| PUT/PATCH | `/drives/<id>` | Officer | Update drive |
| DELETE | `/drives/<id>` | Officer | Delete drive |
| GET | `/drives/<id>/eligibility` | JWT | Student: own eligibility breakdown; Officer: full eligible vs ineligible student lists |

## Applications (`/api/applications`)
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/applications` | JWT | Student: own applications; Officer: all applications (`status`, `drive_id`, `company_id`) |
| POST | `/applications` | Student | Apply for eligible open drive (409 on duplicate, 400 if ineligible) |
| GET | `/applications/<id>` | Owner/Officer | Application detail + rounds |
| PUT/PATCH | `/applications/<id>/status` | Officer | Update recruitment status & auto-sync placed status |
| POST | `/applications/<id>/rounds` | Officer | Schedule/log recruitment round |
| PUT/PATCH | `/applications/rounds/<id>` | Officer | Update round status/feedback |

## AI & ML (`/api/ai`)
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/ai/status` | JWT | LLM configuration status & active AI module catalog |
| POST | `/ai/resume-analyze` | JWT | Analyze PDF/DOCX file, pasted text, or stored active resume |
| GET | `/ai/recommendations` | JWT | TF-IDF + Cosine Similarity job recommendations (+ persisted top 10) |
| POST | `/ai/skill-gap` | JWT | Compute skill gap vs target role/drive & persist report |
| GET | `/ai/skill-gap/history` | JWT | Recent saved skill gap reports |
| POST | `/ai/chat` | JWT | Placement assistant chatbot (DB retrieval + optional LLM / honest fallback) |
| POST | `/ai/interview-prep` | JWT | Domain/difficulty interview Q&A (+ optional LLM / local bank) |
| GET | `/ai/predict/metrics` | JWT | Train & evaluate RandomForest pipeline metrics + feature importance |
| POST | `/ai/predict` | JWT | Return evaluation metrics + estimated placement probability (if ready) |

## Analytics & BI (`/api/analytics`)
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/analytics/overview` | JWT | Full KPIs, branch/company analytics, trends, CGPA bands, eligibility, funnel (`academic_year`, `branch`, `company_id`, `placement_status`) |
| GET | `/analytics/branches` | JWT | Branch-wise placement breakdown |
| GET | `/analytics/companies` | JWT | Company-wise recruitment summary |
| GET | `/analytics/trends` | JWT | Monthly trends, CGPA analysis & conversion funnel |
| GET | `/analytics/export/csv` | Officer | Download CSV (`report_type=students|applications|drives`) |

## QA & Testing (`/api/qa`)
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/qa/summary` | JWT | Live counts (`total`, `passed`, `failed`, `blocked`, `not_run`, pass %), module breakdown, recent executions |
| GET | `/qa/test-cases` | JWT | Filterable test case list |
| POST | `/qa/test-cases` | Officer | Create test case (always initialized as `not_run`) |
| PUT/PATCH | `/qa/test-cases/<id>` | Officer | Update test case |
| POST | `/qa/test-cases/<id>/execute` | Officer | Record actual result & execution history |
| POST | `/qa/run-automated` | Officer | Execute real `pytest` suite and return parsed results & output |
| GET | `/qa/export/csv` | Officer | Download QA execution report CSV |
