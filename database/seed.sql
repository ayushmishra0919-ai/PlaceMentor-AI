-- ============================================================================
-- PlaceMentor AI - DEMO Seed SQL (MySQL 8.0+)
-- ============================================================================
-- IMPORTANT:
--   All records below are clearly labeled SYNTHETIC DEMO DATA created solely
--   for demonstration, analytics testing, and academic evaluation. They do NOT
--   represent real students, real companies' actual hiring outcomes, or real
--   historical college placement statistics.
--
--   For security, user accounts with hashed passwords are NOT hardcoded here.
--   Run `python backend/seed_db.py` to populate users, students, drives,
--   applications, rounds, AI records, and QA test cases reproducibly using
--   environment-configurable passwords.
--
--   This SQL file seeds the non-credential master demo records (companies and
--   placement_drives) if you prefer loading catalog data manually via MySQL CLI.
-- ============================================================================

USE placementor_ai;

INSERT IGNORE INTO companies (name, industry, website, location, description, hr_contact_name, hr_contact_email) VALUES
('NovaTech Solutions (Demo)', 'Software & Cloud', 'https://example.com/novatech', 'Bengaluru, India', 'Enterprise cloud engineering and SaaS product development firm (demo dataset record).', 'Priya Nair', 'careers@novatech.demo'),
('DataPulse Analytics (Demo)', 'Data & AI', 'https://example.com/datapulse', 'Hyderabad, India', 'Data engineering, BI analytics, and applied ML consulting company (demo dataset record).', 'Rohan Kulkarni', 'talent@datapulse.demo'),
('SecureGrid Systems (Demo)', 'Cybersecurity & QA', 'https://example.com/securegrid', 'Pune, India', 'Automated QA engineering, security testing, and DevSecOps solutions provider (demo dataset record).', 'Meera Joshi', 'hr@securegrid.demo'),
('FinEdge Digital (Demo)', 'FinTech', 'https://example.com/finedge', 'Mumbai, India', 'Digital banking APIs, payments infrastructure, and risk analytics platform (demo dataset record).', 'Karan Mehta', 'campus@finedge.demo'),
('CloudBridge Labs (Demo)', 'Cloud Infrastructure', 'https://example.com/cloudbridge', 'Noida, India', 'Kubernetes platforms, microservices architecture, and SRE automation (demo dataset record).', 'Ananya Rao', 'university@cloudbridge.demo'),
('NexaCore Robotics (Demo)', 'Embedded & IoT', 'https://example.com/nexacore', 'Chennai, India', 'Industrial IoT, embedded firmware, and edge analytics systems (demo dataset record).', 'Vikram Iyer', 'hiring@nexacore.demo'),
('BrightPath Consulting (Demo)', 'IT Services', 'https://example.com/brightpath', 'Gurugram, India', 'Digital transformation, ERP engineering, and business analytics services (demo dataset record).', 'Sneha Verma', 'campus@brightpath.demo'),
('InsightAI Labs (Demo)', 'Artificial Intelligence', 'https://example.com/insightai', 'Bengaluru, India', 'Applied NLP, document intelligence, and predictive analytics startup (demo dataset record).', 'Siddharth Sen', 'jobs@insightai.demo');

-- Note: Run `python backend/seed_db.py` to seed the full relational demo dataset
-- including hashed users, students, skills, certifications, projects, drives,
-- applications, recruitment rounds, skill gap reports, and QA test cases.
