-- ============================================================================
-- PlaceMentor AI - Relational Database Schema (MySQL 8.0+)
-- ============================================================================
-- Character set: utf8mb4 for full Unicode support.
-- Engine: InnoDB for ACID transactions and Foreign Key integrity.
-- ============================================================================

CREATE DATABASE IF NOT EXISTS placementor_ai
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE placementor_ai;

-- ----------------------------------------------------------------------------
-- 1. users (authentication & RBAC root table)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    email           VARCHAR(191) NOT NULL,
    password_hash   VARCHAR(255) NOT NULL,
    role            ENUM('student', 'officer') NOT NULL DEFAULT 'student',
    full_name       VARCHAR(150) NOT NULL,
    is_active       TINYINT(1) NOT NULL DEFAULT 1,
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_users_email (email),
    INDEX idx_users_role (role)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 2. password_reset_tokens (secure one-time reset tokens, hashed)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS password_reset_tokens (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id         INT UNSIGNED NOT NULL,
    token_hash      VARCHAR(128) NOT NULL,
    expires_at      DATETIME NOT NULL,
    used_at         DATETIME NULL,
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_prt_token_hash (token_hash),
    INDEX idx_prt_user (user_id),
    CONSTRAINT fk_prt_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 3. placement_officers
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS placement_officers (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id         INT UNSIGNED NOT NULL,
    employee_id     VARCHAR(50) NOT NULL,
    department      VARCHAR(100) NOT NULL DEFAULT 'Training & Placement Cell',
    designation     VARCHAR(100) NOT NULL DEFAULT 'Placement Officer',
    phone           VARCHAR(25) NULL,
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_officers_user (user_id),
    UNIQUE KEY uq_officers_emp_id (employee_id),
    CONSTRAINT fk_officers_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 4. students
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS students (
    id                  INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id             INT UNSIGNED NOT NULL,
    roll_number         VARCHAR(50) NOT NULL,
    phone               VARCHAR(25) NULL,
    college_name        VARCHAR(180) NOT NULL DEFAULT 'PlaceMentor Institute of Technology',
    branch              VARCHAR(50) NOT NULL,
    graduation_year     SMALLINT UNSIGNED NOT NULL,
    cgpa                DECIMAL(4,2) NOT NULL DEFAULT 0.00,
    active_backlogs     TINYINT UNSIGNED NOT NULL DEFAULT 0,
    internship_count    TINYINT UNSIGNED NOT NULL DEFAULT 0,
    internship_months   SMALLINT UNSIGNED NOT NULL DEFAULT 0,
    tenth_percentage    DECIMAL(5,2) NULL,
    twelfth_percentage  DECIMAL(5,2) NULL,
    bio                 TEXT NULL,
    linkedin_url        VARCHAR(255) NULL,
    github_url          VARCHAR(255) NULL,
    portfolio_url       VARCHAR(255) NULL,
    placement_status    ENUM('unplaced', 'in_process', 'placed') NOT NULL DEFAULT 'unplaced',
    placed_package_lpa  DECIMAL(6,2) NULL,
    placed_company_name VARCHAR(150) NULL,
    created_at          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_students_user (user_id),
    UNIQUE KEY uq_students_roll (roll_number),
    INDEX idx_students_branch (branch),
    INDEX idx_students_grad_year (graduation_year),
    INDEX idx_students_cgpa (cgpa),
    INDEX idx_students_status (placement_status),
    CONSTRAINT fk_students_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT chk_students_cgpa CHECK (cgpa >= 0.00 AND cgpa <= 10.00)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 5. student_skills
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS student_skills (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    student_id      INT UNSIGNED NOT NULL,
    skill_name      VARCHAR(80) NOT NULL,
    category        ENUM('technical', 'soft', 'tool', 'domain') NOT NULL DEFAULT 'technical',
    proficiency     ENUM('beginner', 'intermediate', 'advanced') NOT NULL DEFAULT 'intermediate',
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_student_skill (student_id, skill_name),
    INDEX idx_skills_name (skill_name),
    CONSTRAINT fk_skills_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 6. certifications
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS certifications (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    student_id      INT UNSIGNED NOT NULL,
    title           VARCHAR(180) NOT NULL,
    issuer          VARCHAR(150) NOT NULL,
    issue_date      DATE NULL,
    credential_url  VARCHAR(255) NULL,
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_certs_student (student_id),
    CONSTRAINT fk_certs_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 7. projects
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS projects (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    student_id      INT UNSIGNED NOT NULL,
    title           VARCHAR(180) NOT NULL,
    description     TEXT NOT NULL,
    tech_stack      VARCHAR(255) NULL,
    project_url     VARCHAR(255) NULL,
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_projects_student (student_id),
    CONSTRAINT fk_projects_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 8. resume_records
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS resume_records (
    id                  INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    student_id          INT UNSIGNED NOT NULL,
    original_filename   VARCHAR(255) NOT NULL,
    stored_filename     VARCHAR(255) NOT NULL,
    file_type           VARCHAR(16) NOT NULL,
    file_size_bytes     INT UNSIGNED NOT NULL,
    extracted_text      LONGTEXT NULL,
    analysis_json       JSON NULL,
    is_active           TINYINT(1) NOT NULL DEFAULT 1,
    uploaded_at         DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_resumes_student (student_id),
    CONSTRAINT fk_resumes_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 9. companies
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS companies (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(160) NOT NULL,
    industry        VARCHAR(100) NOT NULL,
    website         VARCHAR(255) NULL,
    location        VARCHAR(150) NULL,
    description     TEXT NULL,
    hr_contact_name VARCHAR(120) NULL,
    hr_contact_email VARCHAR(191) NULL,
    created_by      INT UNSIGNED NULL,
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_companies_name (name),
    INDEX idx_companies_industry (industry),
    CONSTRAINT fk_companies_creator FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 10. placement_drives
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS placement_drives (
    id                  INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    company_id          INT UNSIGNED NOT NULL,
    job_title           VARCHAR(160) NOT NULL,
    job_type            ENUM('full_time', 'internship', 'ppo') NOT NULL DEFAULT 'full_time',
    package_lpa         DECIMAL(6,2) NOT NULL,
    location            VARCHAR(150) NOT NULL,
    academic_year       VARCHAR(20) NOT NULL,
    min_cgpa            DECIMAL(4,2) NOT NULL DEFAULT 6.00,
    max_backlogs        TINYINT UNSIGNED NOT NULL DEFAULT 0,
    eligible_branches   VARCHAR(255) NOT NULL,
    eligible_grad_years VARCHAR(100) NOT NULL,
    required_skills     TEXT NOT NULL,
    job_description     TEXT NOT NULL,
    application_deadline DATE NOT NULL,
    drive_date          DATE NULL,
    openings            SMALLINT UNSIGNED NOT NULL DEFAULT 1,
    status              ENUM('open', 'closed', 'completed', 'draft') NOT NULL DEFAULT 'open',
    created_by          INT UNSIGNED NULL,
    created_at          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_drives_company (company_id),
    INDEX idx_drives_status (status),
    INDEX idx_drives_academic_year (academic_year),
    INDEX idx_drives_deadline (application_deadline),
    CONSTRAINT fk_drives_company FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    CONSTRAINT fk_drives_creator FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 11. applications
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS applications (
    id                  INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    student_id          INT UNSIGNED NOT NULL,
    drive_id            INT UNSIGNED NOT NULL,
    status              ENUM('applied', 'shortlisted', 'interviewing', 'offered', 'selected', 'rejected', 'withdrawn') NOT NULL DEFAULT 'applied',
    eligibility_status  ENUM('eligible', 'not_eligible') NOT NULL DEFAULT 'eligible',
    match_score         DECIMAL(5,2) NULL,
    offered_package_lpa DECIMAL(6,2) NULL,
    remarks             TEXT NULL,
    applied_at          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_student_drive (student_id, drive_id),
    INDEX idx_apps_drive (drive_id),
    INDEX idx_apps_status (status),
    CONSTRAINT fk_apps_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    CONSTRAINT fk_apps_drive FOREIGN KEY (drive_id) REFERENCES placement_drives(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 12. recruitment_rounds
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS recruitment_rounds (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    application_id  INT UNSIGNED NOT NULL,
    round_number    TINYINT UNSIGNED NOT NULL,
    round_name      VARCHAR(120) NOT NULL,
    scheduled_date  DATETIME NULL,
    status          ENUM('scheduled', 'passed', 'failed', 'pending', 'skipped') NOT NULL DEFAULT 'scheduled',
    feedback        TEXT NULL,
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_rounds_app (application_id),
    CONSTRAINT fk_rounds_app FOREIGN KEY (application_id) REFERENCES applications(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 13. ai_recommendations
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ai_recommendations (
    id                  INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    student_id          INT UNSIGNED NOT NULL,
    drive_id            INT UNSIGNED NOT NULL,
    similarity_score    DECIMAL(5,2) NOT NULL,
    matching_skills     TEXT NULL,
    missing_skills      TEXT NULL,
    eligibility_status  VARCHAR(20) NOT NULL,
    explanation         TEXT NOT NULL,
    generated_at        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_airec_student (student_id),
    INDEX idx_airec_drive (drive_id),
    CONSTRAINT fk_airec_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    CONSTRAINT fk_airec_drive FOREIGN KEY (drive_id) REFERENCES placement_drives(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 14. skill_gap_reports
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS skill_gap_reports (
    id                      INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    student_id              INT UNSIGNED NOT NULL,
    drive_id                INT UNSIGNED NULL,
    target_role             VARCHAR(160) NOT NULL,
    matched_skills          TEXT NULL,
    missing_skills          TEXT NULL,
    skills_to_improve       TEXT NULL,
    learning_priorities_json JSON NULL,
    readiness_score         DECIMAL(5,2) NOT NULL DEFAULT 0.00,
    summary                 TEXT NOT NULL,
    created_at              DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_gap_student (student_id),
    INDEX idx_gap_drive (drive_id),
    CONSTRAINT fk_gap_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    CONSTRAINT fk_gap_drive FOREIGN KEY (drive_id) REFERENCES placement_drives(id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 15. test_cases (QA module)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS test_cases (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    case_code       VARCHAR(30) NOT NULL,
    module          VARCHAR(80) NOT NULL,
    scenario        VARCHAR(255) NOT NULL,
    preconditions   TEXT NULL,
    test_steps      TEXT NOT NULL,
    expected_result TEXT NOT NULL,
    priority        ENUM('critical', 'high', 'medium', 'low') NOT NULL DEFAULT 'medium',
    status          ENUM('pass', 'fail', 'blocked', 'not_run') NOT NULL DEFAULT 'not_run',
    actual_result   TEXT NULL,
    automated       TINYINT(1) NOT NULL DEFAULT 0,
    created_by      INT UNSIGNED NULL,
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_test_case_code (case_code),
    INDEX idx_tc_module (module),
    INDEX idx_tc_status (status),
    INDEX idx_tc_priority (priority),
    CONSTRAINT fk_tc_creator FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 16. test_executions (QA execution audit history)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS test_executions (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    test_case_id    INT UNSIGNED NOT NULL,
    status          ENUM('pass', 'fail', 'blocked', 'not_run') NOT NULL,
    actual_result   TEXT NOT NULL,
    executed_by     INT UNSIGNED NULL,
    execution_type  ENUM('manual', 'automated') NOT NULL DEFAULT 'manual',
    duration_ms     INT UNSIGNED NULL,
    executed_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_exec_case (test_case_id),
    INDEX idx_exec_status (status),
    CONSTRAINT fk_exec_case FOREIGN KEY (test_case_id) REFERENCES test_cases(id) ON DELETE CASCADE,
    CONSTRAINT fk_exec_user FOREIGN KEY (executed_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB;
