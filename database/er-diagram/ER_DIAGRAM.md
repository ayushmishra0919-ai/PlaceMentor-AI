# PlaceMentor AI — Database ER Diagram

This Entity-Relationship diagram reflects the exact relational schema defined in [`database/schema.sql`](../schema.sql) and implemented via SQLAlchemy models in `backend/app/models/`.

```mermaid
erDiagram
    users ||--o| students : "has profile"
    users ||--o| placement_officers : "has profile"
    users ||--o{ password_reset_tokens : "requests"
    users ||--o{ companies : "creates"
    users ||--o{ placement_drives : "publishes"
    users ||--o{ test_cases : "authors"
    users ||--o{ test_executions : "runs"

    students ||--o{ student_skills : "possesses"
    students ||--o{ certifications : "earns"
    students ||--o{ projects : "builds"
    students ||--o{ resume_records : "uploads"
    students ||--o{ applications : "submits"
    students ||--o{ ai_recommendations : "receives"
    students ||--o{ skill_gap_reports : "generates"

    companies ||--o{ placement_drives : "hosts"
    placement_drives ||--o{ applications : "receives"
    placement_drives ||--o{ ai_recommendations : "scored for"
    placement_drives ||--o{ skill_gap_reports : "benchmark for"

    applications ||--o{ recruitment_rounds : "progresses through"
    test_cases ||--o{ test_executions : "logged by"

    users {
        int id PK
        string email UK
        string password_hash
        enum role "student | officer"
        string full_name
        bool is_active
        datetime created_at
        datetime updated_at
    }

    students {
        int id PK
        int user_id FK, UK
        string roll_number UK
        string college_name
        string branch
        int graduation_year
        decimal cgpa
        int active_backlogs
        int internship_count
        int internship_months
        enum placement_status
        decimal placed_package_lpa
        string placed_company_name
    }

    placement_officers {
        int id PK
        int user_id FK, UK
        string employee_id UK
        string department
        string designation
        string phone
    }

    companies {
        int id PK
        string name UK
        string industry
        string website
        string location
        text description
        string hr_contact_name
        string hr_contact_email
        int created_by FK
    }

    placement_drives {
        int id PK
        int company_id FK
        string job_title
        enum job_type
        decimal package_lpa
        string academic_year
        decimal min_cgpa
        int max_backlogs
        string eligible_branches
        string eligible_grad_years
        text required_skills
        date application_deadline
        enum status
    }

    applications {
        int id PK
        int student_id FK
        int drive_id FK
        enum status
        enum eligibility_status
        decimal match_score
        decimal offered_package_lpa
        datetime applied_at
    }

    recruitment_rounds {
        int id PK
        int application_id FK
        int round_number
        string round_name
        datetime scheduled_date
        enum status
        text feedback
    }

    student_skills {
        int id PK
        int student_id FK
        string skill_name
        enum category
        enum proficiency
    }

    certifications {
        int id PK
        int student_id FK
        string title
        string issuer
        date issue_date
        string credential_url
    }

    projects {
        int id PK
        int student_id FK
        string title
        text description
        string tech_stack
        string project_url
    }

    resume_records {
        int id PK
        int student_id FK
        string original_filename
        string stored_filename
        string file_type
        int file_size_bytes
        longtext extracted_text
        json analysis_json
        bool is_active
    }

    ai_recommendations {
        int id PK
        int student_id FK
        int drive_id FK
        decimal similarity_score
        text matching_skills
        text missing_skills
        string eligibility_status
        text explanation
    }

    skill_gap_reports {
        int id PK
        int student_id FK
        int drive_id FK
        string target_role
        text matched_skills
        text missing_skills
        json learning_priorities_json
        decimal readiness_score
    }

    test_cases {
        int id PK
        string case_code UK
        string module
        string scenario
        text test_steps
        text expected_result
        enum priority
        enum status
        bool automated
    }

    test_executions {
        int id PK
        int test_case_id FK
        enum status
        text actual_result
        int executed_by FK
        enum execution_type
        int duration_ms
        datetime executed_at
    }
```

## Key Integrity Rules
- **Uniqueness**: `users.email`, `students.roll_number`, `placement_officers.employee_id`, `companies.name`, `test_cases.case_code`, `(student_id, skill_name)` on `student_skills`, and `(student_id, drive_id)` on `applications` (prevents duplicate applications at the DB level).
- **Cascades**: Deleting a user removes their profile, reset tokens, skills, certs, projects, resumes, and applications. Deleting a company removes its drives and linked applications.
- **Indexes**: Foreign keys, `students.branch`, `students.cgpa`, `students.placement_status`, `placement_drives.status`, `placement_drives.academic_year`, `applications.status`, and `test_cases.module/status/priority` are indexed for analytics and filtering performance.
