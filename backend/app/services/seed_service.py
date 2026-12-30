"""Reproducible SYNTHETIC DEMO dataset seeder for PlaceMentor AI.

All records generated here are strictly synthetic demo data for testing,
analytics visualization, and academic demonstration. They do NOT represent real
students or actual college placement statistics.
"""

from __future__ import annotations

import os
import random
from datetime import date, datetime, timedelta
from app.extensions import db
from app.models import (
    Application,
    Certification,
    Company,
    PlacementDrive,
    PlacementOfficer,
    Project,
    RecruitmentRound,
    Student,
    StudentSkill,
    TestCase,
    User,
)

DEMO_COMPANIES = [
    ("NovaTech Solutions (Demo)", "Software & Cloud", "https://example.com/novatech", "Bengaluru, India", "Cloud-native SaaS and enterprise platform engineering firm.", "Priya Nair", "careers@novatech.demo"),
    ("DataPulse Analytics (Demo)", "Data & AI", "https://example.com/datapulse", "Hyderabad, India", "Business intelligence, data engineering, and applied ML analytics.", "Rohan Kulkarni", "talent@datapulse.demo"),
    ("SecureGrid Systems (Demo)", "Cybersecurity & QA", "https://example.com/securegrid", "Pune, India", "Automated QA engineering, API testing, and DevSecOps solutions.", "Meera Joshi", "hr@securegrid.demo"),
    ("FinEdge Digital (Demo)", "FinTech", "https://example.com/finedge", "Mumbai, India", "Digital payments infrastructure, banking APIs, and risk analytics.", "Karan Mehta", "campus@finedge.demo"),
    ("CloudBridge Labs (Demo)", "Cloud Infrastructure", "https://example.com/cloudbridge", "Noida, India", "Kubernetes platforms, CI/CD automation, and site reliability.", "Ananya Rao", "university@cloudbridge.demo"),
    ("NexaCore Robotics (Demo)", "Embedded & IoT", "https://example.com/nexacore", "Chennai, India", "Industrial IoT, embedded firmware, and edge computing systems.", "Vikram Iyer", "hiring@nexacore.demo"),
    ("BrightPath Consulting (Demo)", "IT Services", "https://example.com/brightpath", "Gurugram, India", "Digital transformation, ERP systems, and enterprise analytics.", "Sneha Verma", "campus@brightpath.demo"),
    ("InsightAI Labs (Demo)", "Artificial Intelligence", "https://example.com/insightai", "Bengaluru, India", "NLP document intelligence and predictive analytics startup.", "Siddharth Sen", "jobs@insightai.demo"),
]

DEMO_DRIVES = [
    # (company_idx, title, type, pkg, loc, year, min_cgpa, max_bl, branches, grad_years, skills, desc, days_ahead, openings, status)
    (0, "Software Engineer - Backend (Python/Flask)", "full_time", 12.0, "Bengaluru, India", "2025-26", 7.0, 0, "CSE, IT, ECE, DS", "2026", "Python, SQL, REST APIs, Flask, Git", "Design scalable REST APIs, optimize relational queries, and build reliable cloud services.", 35, 8, "open"),
    (1, "Junior Data Analyst", "full_time", 9.5, "Hyderabad, India", "2025-26", 6.8, 0, "CSE, IT, DS, ECE, EE", "2026", "SQL, Python, Pandas, Power BI, Excel", "Analyze business datasets, build executive BI dashboards, and deliver actionable SQL insights.", 28, 6, "open"),
    (2, "QA Automation Engineer", "full_time", 8.0, "Pune, India", "2025-26", 6.5, 1, "CSE, IT, ECE, EE, ME", "2026", "QA Testing, Pytest, API Testing, SQL, Postman", "Author automated regression suites, validate REST APIs, and champion release quality.", 40, 10, "open"),
    (3, "Associate Full Stack Developer", "full_time", 14.5, "Mumbai, India", "2025-26", 7.5, 0, "CSE, IT", "2026", "JavaScript, React, Python, SQL, REST APIs", "Build modern fintech web portals with React frontends and secure Python APIs.", 22, 5, "open"),
    (4, "Cloud & DevOps Trainee", "full_time", 10.5, "Noida, India", "2025-26", 7.0, 0, "CSE, IT, ECE", "2026", "Linux, Docker, Git, Python, CI/CD", "Automate deployment pipelines, containerize microservices, and monitor cloud reliability.", 45, 4, "open"),
    (5, "Embedded & IoT Engineer", "full_time", 8.5, "Chennai, India", "2025-26", 6.8, 1, "ECE, EE, ME, CSE", "2026", "C++, Python, Linux, Git", "Develop edge firmware and telemetry pipelines for industrial automation hardware.", 30, 5, "open"),
    (6, "Graduate Engineer Trainee", "full_time", 6.5, "Gurugram, India", "2025-26", 6.0, 2, "CSE, IT, ECE, EE, ME", "2025, 2026", "SQL, Python, Object-Oriented Programming", "Join enterprise software engineering and analytics teams across client engagements.", 50, 15, "open"),
    (7, "Applied AI/ML Intern (PPO)", "ppo", 16.0, "Bengaluru, India", "2025-26", 8.0, 0, "CSE, IT, DS", "2026", "Python, Pandas, NumPy, Scikit-learn, Machine Learning, NLP", "Build NLP extraction pipelines, recommendation engines, and evaluated ML classifiers.", 18, 3, "open"),
    (0, "Frontend Engineering Intern", "internship", 7.2, "Remote", "2024-25", 6.5, 0, "CSE, IT, ECE", "2025, 2026", "JavaScript, React, HTML, CSS, Git", "Build accessible React components and interactive analytics charts.", -15, 4, "completed"),
    (1, "Business Intelligence Associate", "full_time", 10.0, "Hyderabad, India", "2024-25", 7.0, 0, "CSE, IT, DS, ECE", "2025, 2026", "SQL, Power BI, Excel, Data Analytics", "Deliver KPI reporting packs and cohort retention dashboards.", -25, 5, "completed"),
]

SKILL_POOLS = {
    "dev": ["Python", "SQL", "JavaScript", "React", "Flask", "REST APIs", "Git", "Object-Oriented Programming", "Data Structures & Algorithms", "HTML", "CSS", "Docker"],
    "data": ["Python", "SQL", "Pandas", "NumPy", "Scikit-learn", "Machine Learning", "NLP", "Power BI", "Excel", "Data Analytics", "Tableau"],
    "qa": ["QA Testing", "Manual Testing", "API Testing", "Pytest", "Selenium", "Postman", "SQL", "Python", "Git"],
    "core": ["C++", "Python", "Linux", "Git", "SQL", "Object-Oriented Programming", "MATLAB"],
}

SOFT_SKILLS = ["Communication", "Problem Solving", "Teamwork", "Leadership"]

QA_TEST_SCENARIOS = [
    ("TC-001", "Authentication", "Student registration with valid details", "No existing account with test email/roll number", "1. POST /api/auth/register with valid payload\n2. Verify HTTP status and JWT returned\n3. Query database for new user & student record", "HTTP 201 Created; password stored hashed; JWT access token returned.", "critical", True),
    ("TC-002", "Authentication", "Login with valid student and officer credentials", "Seeded demo users exist in database", "1. POST /api/auth/login with valid email & password\n2. Verify response token and role claim", "HTTP 200 OK with valid JWT token matching user role.", "critical", True),
    ("TC-003", "Authentication", "Login rejection for invalid credentials", "Valid user exists in DB", "1. POST /api/auth/login with wrong password\n2. Check response status and message", "HTTP 401 Unauthorized; no token issued.", "critical", True),
    ("TC-004", "Authentication", "Duplicate registration prevention (email & roll number)", "Existing student account in DB", "1. POST /api/auth/register using existing email\n2. Repeat using new email but duplicate roll number", "HTTP 409 Conflict returned for both duplicate email and duplicate roll number.", "high", True),
    ("TC-005", "Student Profile", "Student updates academic & contact profile", "Authenticated as student", "1. PUT /api/students/me with updated CGPA, bio, and GitHub URL\n2. GET /api/students/me", "HTTP 200 OK; changes persist in database.", "high", True),
    ("TC-006", "Resume Upload", "Upload valid PDF/DOCX resume and reject invalid files", "Authenticated as student", "1. POST /api/students/me/resume with valid PDF\n2. POST with fake .exe/.txt file", "Valid PDF returns HTTP 201 with extracted text; invalid file rejected with HTTP 400.", "high", True),
    ("TC-007", "Placement Drives", "Officer creates new placement drive with criteria", "Authenticated as officer", "1. POST /api/drives with valid company_id, min_cgpa, branches, required_skills\n2. Verify GET /api/drives lists it", "HTTP 201 Created and persisted in placement_drives table.", "critical", True),
    ("TC-008", "Eligibility Engine", "Automatic eligibility calculation (pass & fail reasons)", "Student profile and drive criteria exist", "1. Run evaluate_eligibility for matching student\n2. Run for low CGPA, excess backlogs, wrong branch, missing skills", "Eligible student returns True; ineligible returns False with accurate reasons and missing skills.", "critical", True),
    ("TC-009", "Applications", "Eligible student applies for open drive", "Student meets drive criteria", "1. POST /api/applications with drive_id\n2. GET /api/applications", "HTTP 201 Created; application persisted with initial screening round.", "critical", True),
    ("TC-010", "Applications", "Duplicate application prevention", "Student already applied to drive", "1. Repeat POST /api/applications with same drive_id", "HTTP 409 Conflict; no duplicate row created.", "high", True),
    ("TC-011", "Security & RBAC", "Student blocked from officer administrative endpoints", "Authenticated as student", "1. GET /api/students (list all)\n2. POST /api/companies\n3. POST /api/drives\n4. GET /api/analytics/export/csv", "All administrative endpoints return HTTP 403 Forbidden for student role.", "critical", True),
    ("TC-012", "Analytics", "Overview metrics calculated dynamically from database", "Seeded students, drives, applications exist", "1. GET /api/analytics/overview\n2. Compare total_students, placed_students, placement_percentage against DB counts", "Returned KPIs exactly match actual database aggregations.", "high", True),
    ("TC-013", "Analytics", "Officer exports placement report CSV", "Authenticated as officer", "1. GET /api/analytics/export/csv?report_type=students", "HTTP 200 OK with text/csv mimetype and valid header columns.", "medium", True),
    ("TC-014", "AI Resume Analyzer", "NLP resume analyzer extracts skills, education, projects & gaps", "Sample resume text with technical skills", "1. POST /api/ai/resume-analyze with resume_text and required_skills", "Returns extracted_skills, matched_skills, missing_skills, score, and actionable improvements.", "high", True),
    ("TC-015", "AI Recommendations", "TF-IDF & cosine similarity job recommendation engine", "Student profile and open drives exist", "1. GET /api/ai/recommendations", "Returns ranked drives with similarity_score, matching/missing skills, eligibility status, and disclaimer.", "high", True),
    ("TC-016", "AI Skill Gap", "Skill gap report & prioritized learning roadmap", "Student profile exists", "1. POST /api/ai/skill-gap with target_role or drive_id", "Returns readiness_score, matched/missing skills, prioritized roadmap, and persists SkillGapReport.", "high", True),
    ("TC-017", "AI Chatbot", "Placement assistant responds using live DB or configured LLM", "Authenticated as student", "1. POST /api/ai/chat asking about eligibility and applications", "Returns factual DB-grounded reply and honest disclosure of mode (llm_api vs local_fallback).", "medium", True),
    ("TC-018", "AI Interview Prep", "Generate domain and difficulty filtered interview questions", "Authenticated user", "1. POST /api/ai/interview-prep for Python/SQL/QA domains", "Returns structured questions with model answers, tips, and mode disclosure.", "medium", True),
]

FIRST_NAMES = [
    "Aarav", "Ananya", "Rohan", "Priya", "Siddharth", "Neha", "Aditya", "Kavya",
    "Vikram", "Ishita", "Karan", "Sneha", "Rahul", "Pooja", "Arjun", "Meera",
    "Nikhil", "Divya", "Varun", "Riya", "Pranav", "Shreya", "Manish", "Tanvi",
    "Harsh", "Aditi", "Gaurav", "Sakshi", "Kunal", "Nandini", "Deepak", "Aisha",
    "Abhishek", "Kritika", "Tushar", "Simran", "Suresh", "Bhavna", "Yash", "Mansi",
]
LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Patel", "Singh", "Nair", "Kulkarni", "Reddy",
    "Joshi", "Iyer", "Mehta", "Mishra", "Rao", "Das", "Pandey", "Bhat",
]
BRANCHES = ["CSE", "IT", "ECE", "EE", "ME", "DS"]


def seed_demo_data(reset: bool = False) -> dict:
    """Idempotently seed synthetic demo records into the active database."""
    if reset:
        db.drop_all()
        db.create_all()

    rng = random.Random(42)

    officer_password = os.getenv("DEMO_OFFICER_PASSWORD", "Officer@Demo123")
    student_password = os.getenv("DEMO_STUDENT_PASSWORD", "Student@Demo123")

    # 1. Placement Officer demo account
    officer_email = "officer@placementor.demo"
    officer_user = User.query.filter_by(email=officer_email).first()
    if not officer_user:
        officer_user = User(
            email=officer_email,
            full_name="Dr. Rajesh Kumar (Demo Officer)",
            role="officer",
        )
        officer_user.set_password(officer_password)
        db.session.add(officer_user)
        db.session.flush()
        db.session.add(
            PlacementOfficer(
                user_id=officer_user.id,
                employee_id="TPO-001",
                department="Training & Placement Cell",
                designation="Head Placement Officer",
                phone="9876500001",
            )
        )

    # 2. Companies
    company_objs = []
    for name, industry, website, loc, desc, hr_name, hr_email in DEMO_COMPANIES:
        comp = Company.query.filter_by(name=name).first()
        if not comp:
            comp = Company(
                name=name,
                industry=industry,
                website=website,
                location=loc,
                description=f"{desc} [Synthetic Demo Record]",
                hr_contact_name=hr_name,
                hr_contact_email=hr_email,
                created_by=officer_user.id,
            )
            db.session.add(comp)
            db.session.flush()
        company_objs.append(comp)

    # 3. Placement Drives
    today = date.today()
    drive_objs = []
    for idx, spec in enumerate(DEMO_DRIVES):
        (
            c_idx, title, jtype, pkg, loc, acad_yr, min_cgpa, max_bl,
            branches, gyears, skills, desc, days_ahead, openings, status,
        ) = spec
        comp = company_objs[c_idx]
        drv = PlacementDrive.query.filter_by(company_id=comp.id, job_title=title).first()
        if not drv:
            drv = PlacementDrive(
                company_id=comp.id,
                job_title=title,
                job_type=jtype,
                package_lpa=pkg,
                location=loc,
                academic_year=acad_yr,
                min_cgpa=min_cgpa,
                max_backlogs=max_bl,
                eligible_branches=branches,
                eligible_grad_years=gyears,
                required_skills=skills,
                job_description=desc,
                application_deadline=today + timedelta(days=days_ahead),
                drive_date=today + timedelta(days=days_ahead + 7),
                openings=openings,
                status=status,
                created_by=officer_user.id,
            )
            db.session.add(drv)
            db.session.flush()
        drive_objs.append(drv)

    # 4. Primary Demo Student account (for easy login & portfolio demo)
    primary_email = "student@placementor.demo"
    primary_user = User.query.filter_by(email=primary_email).first()
    created_students = []
    if not primary_user:
        primary_user = User(
            email=primary_email,
            full_name="Ayush Sharma (Demo Student)",
            role="student",
        )
        primary_user.set_password(student_password)
        db.session.add(primary_user)
        db.session.flush()
        p_stu = Student(
            user_id=primary_user.id,
            roll_number="PM2026CSE001",
            phone="9876543210",
            college_name="PlaceMentor Institute of Technology (Demo)",
            branch="CSE",
            graduation_year=2026,
            cgpa=8.45,
            active_backlogs=0,
            internship_count=1,
            internship_months=3,
            tenth_percentage=91.5,
            twelfth_percentage=89.0,
            bio="Final-year Computer Science student passionate about Python, Full-Stack APIs, Data Analytics, Applied ML, and Software QA.",
            linkedin_url="https://linkedin.com/in/demo-student",
            github_url="https://github.com/demo-student",
            placement_status="in_process",
        )
        db.session.add(p_stu)
        db.session.flush()
        for sk_name, cat, prof in [
            ("Python", "technical", "advanced"),
            ("SQL", "technical", "intermediate"),
            ("Flask", "technical", "intermediate"),
            ("REST APIs", "technical", "intermediate"),
            ("React", "technical", "intermediate"),
            ("JavaScript", "technical", "intermediate"),
            ("Pandas", "technical", "intermediate"),
            ("NumPy", "technical", "intermediate"),
            ("Git", "tool", "advanced"),
            ("Pytest", "technical", "intermediate"),
            ("Communication", "soft", "advanced"),
            ("Problem Solving", "soft", "advanced"),
        ]:
            db.session.add(StudentSkill(student_id=p_stu.id, skill_name=sk_name, category=cat, proficiency=prof))
        db.session.add(
            Certification(
                student_id=p_stu.id,
                title="Python & SQL for Data Analytics (Demo)",
                issuer="Coursera",
                issue_date=date(2025, 4, 15),
                credential_url="https://example.com/cert/python-sql",
            )
        )
        db.session.add(
            Certification(
                student_id=p_stu.id,
                title="Postman API Testing Fundamentals (Demo)",
                issuer="Postman Academy",
                issue_date=date(2025, 7, 20),
                credential_url="https://example.com/cert/postman",
            )
        )
        db.session.add(
            Project(
                student_id=p_stu.id,
                title="Smart Expense Analytics Platform",
                description="Built a Flask + React + MySQL web app categorizing student expenses with interactive charts and CSV exports.",
                tech_stack="Python, Flask, React, MySQL, Pandas",
                project_url="https://github.com/demo-student/expense-analytics",
            )
        )
        db.session.add(
            Project(
                student_id=p_stu.id,
                title="Automated REST API Test Harness",
                description="Designed 35+ Pytest integration and boundary value tests validating auth, RBAC, and CRUD workflows.",
                tech_stack="Python, Pytest, Postman, REST APIs",
                project_url="https://github.com/demo-student/api-qa-harness",
            )
        )
        created_students.append(p_stu)
    else:
        created_students.append(primary_user.student)

    # 5. Additional 39 synthetic cohort students for analytics & ML training
    for i in range(2, 41):
        email = f"demo.student{i:02d}@placementor.demo"
        if User.query.filter_by(email=email).first():
            created_students.append(User.query.filter_by(email=email).first().student)
            continue
        fname = FIRST_NAMES[(i - 2) % len(FIRST_NAMES)]
        lname = LAST_NAMES[(i * 3) % len(LAST_NAMES)]
        branch = BRANCHES[(i - 2) % len(BRANCHES)]
        # Generate realistic spread for placed vs unplaced (correlated loosely with CGPA/skills/backlogs/internships)
        base_strength = rng.random()
        if base_strength > 0.42:
            cgpa = round(rng.uniform(7.1, 9.5), 2)
            backlogs = 0 if rng.random() < 0.85 else 1
            intern_cnt = rng.randint(1, 2) if rng.random() < 0.68 else 0
            intern_mos = intern_cnt * rng.randint(2, 4)
            is_placed = rng.random() < 0.80
        else:
            cgpa = round(rng.uniform(5.6, 7.6), 2)
            backlogs = rng.choice([0, 1, 2])
            intern_cnt = 0 if rng.random() < 0.78 else 1
            intern_mos = intern_cnt * rng.randint(1, 3)
            is_placed = rng.random() < 0.18

        status = "placed" if is_placed else "unplaced"
        u = User(email=email, full_name=f"{fname} {lname}", role="student")
        u.set_password(student_password)
        db.session.add(u)
        db.session.flush()

        placed_drv = rng.choice(drive_objs[:8]) if is_placed else None
        s = Student(
            user_id=u.id,
            roll_number=f"PM2026{branch}{i:03d}",
            phone=f"98765{i:05d}",
            college_name="PlaceMentor Institute of Technology (Demo)",
            branch=branch,
            graduation_year=2026,
            cgpa=cgpa,
            active_backlogs=backlogs,
            internship_count=intern_cnt,
            internship_months=intern_mos,
            tenth_percentage=round(min(98.0, max(65.0, cgpa * 9.5 + rng.uniform(-5, 5))), 1),
            twelfth_percentage=round(min(97.0, max(62.0, cgpa * 9.3 + rng.uniform(-6, 6))), 1),
            bio=f"{branch} undergraduate focused on applied engineering and campus placements (synthetic demo record).",
            placement_status=status,
            placed_package_lpa=round(placed_drv.package_lpa * rng.uniform(0.95, 1.1), 2) if placed_drv else None,
            placed_company_name=placed_drv.company.name if placed_drv else None,
        )
        db.session.add(s)
        db.session.flush()

        pool_key = "data" if branch == "DS" else ("core" if branch in ("EE", "ME") else rng.choice(["dev", "data", "qa"]))
        skill_count = rng.randint(5, 9) if is_placed else rng.randint(2, 5)
        chosen_skills = rng.sample(SKILL_POOLS[pool_key], k=min(skill_count, len(SKILL_POOLS[pool_key])))
        for sk in chosen_skills:
            db.session.add(
                StudentSkill(
                    student_id=s.id,
                    skill_name=sk,
                    category="technical",
                    proficiency=rng.choice(["intermediate", "advanced"]) if is_placed else rng.choice(["beginner", "intermediate"]),
                )
            )
        db.session.add(
            StudentSkill(student_id=s.id, skill_name=rng.choice(SOFT_SKILLS), category="soft", proficiency="intermediate")
        )

        proj_count = rng.randint(2, 4) if is_placed else rng.randint(0, 2)
        for p_idx in range(proj_count):
            db.session.add(
                Project(
                    student_id=s.id,
                    title=f"{branch} Capstone Project #{p_idx + 1}",
                    description="Synthetic demo project showcasing practical software, analytics, or testing workflows.",
                    tech_stack=", ".join(chosen_skills[:3]),
                )
            )

        cert_count = rng.randint(1, 3) if is_placed else rng.randint(0, 1)
        for c_idx in range(cert_count):
            db.session.add(
                Certification(
                    student_id=s.id,
                    title=f"Technical Certification #{c_idx + 1} (Demo)",
                    issuer=rng.choice(["Coursera", "NPTEL", "Udemy", "AWS Skill Builder"]),
                    issue_date=date(2025, rng.randint(1, 10), rng.randint(1, 25)),
                )
            )
        created_students.append(s)

    # 6. Applications & Recruitment Rounds (spanning last 6 months for trends)
    now = datetime.now()
    if Application.query.count() == 0:
        # Give primary demo student realistic active applications
        primary_stu = created_students[0]
        sample_primary_apps = [
            (drive_objs[0], "shortlisted", 82.5, 45),
            (drive_objs[1], "interviewing", 76.0, 25),
            (drive_objs[2], "applied", 71.0, 8),
        ]
        for drv, st, score, days_ago in sample_primary_apps:
            app_rec = Application(
                student_id=primary_stu.id,
                drive_id=drv.id,
                status=st,
                eligibility_status="eligible",
                match_score=score,
                applied_at=now - timedelta(days=days_ago),
            )
            db.session.add(app_rec)
            db.session.flush()
            db.session.add(
                RecruitmentRound(
                    application_id=app_rec.id,
                    round_number=1,
                    round_name="Online Assessment",
                    scheduled_date=now - timedelta(days=max(1, days_ago - 4)),
                    status="passed" if st in ("shortlisted", "interviewing") else "scheduled",
                    feedback="Cleared coding & SQL section." if st != "applied" else None,
                )
            )
            if st == "interviewing":
                db.session.add(
                    RecruitmentRound(
                        application_id=app_rec.id,
                        round_number=2,
                        round_name="Technical Interview",
                        scheduled_date=now + timedelta(days=4),
                        status="scheduled",
                    )
                )

        # Create applications across cohort students over past 6 months
        for s in created_students[1:]:
            num_apps = rng.randint(1, 3)
            chosen_drives = rng.sample(drive_objs, k=min(num_apps, len(drive_objs)))
            for d in chosen_drives:
                if Application.query.filter_by(student_id=s.id, drive_id=d.id).first():
                    continue
                if s.placement_status == "placed" and d.company.name == s.placed_company_name:
                    st = "selected"
                    offered = s.placed_package_lpa
                else:
                    st = rng.choice(["applied", "shortlisted", "interviewing", "rejected"])
                    offered = None
                days_ago = rng.randint(3, 165)
                a = Application(
                    student_id=s.id,
                    drive_id=d.id,
                    status=st,
                    eligibility_status="eligible",
                    match_score=round(rng.uniform(45.0, 92.0), 1),
                    offered_package_lpa=offered,
                    applied_at=now - timedelta(days=days_ago),
                )
                db.session.add(a)
                db.session.flush()
                if st == "selected":
                    db.session.add(
                        RecruitmentRound(
                            application_id=a.id,
                            round_number=1,
                            round_name="Technical & HR Interview",
                            scheduled_date=now - timedelta(days=max(1, days_ago - 6)),
                            status="passed",
                            feedback="Strong problem-solving and communication.",
                        )
                    )

    # 7. QA Test Cases (all 18 required scenarios; honestly initialized as 'not_run')
    for code, module, scenario, pre, steps, expected, priority, automated in QA_TEST_SCENARIOS:
        if not TestCase.query.filter_by(case_code=code).first():
            db.session.add(
                TestCase(
                    case_code=code,
                    module=module,
                    scenario=scenario,
                    preconditions=pre,
                    test_steps=steps,
                    expected_result=expected,
                    priority=priority,
                    status="not_run",
                    automated=automated,
                    created_by=officer_user.id,
                )
            )

    db.session.commit()

    return {
        "users": User.query.count(),
        "students": Student.query.count(),
        "companies": Company.query.count(),
        "drives": PlacementDrive.query.count(),
        "applications": Application.query.count(),
        "test_cases": TestCase.query.count(),
        "demo_accounts": {
            "officer_email": officer_email,
            "student_email": primary_email,
            "password_note": "Configured via DEMO_OFFICER_PASSWORD / DEMO_STUDENT_PASSWORD environment variables (see README).",
        },
    }
