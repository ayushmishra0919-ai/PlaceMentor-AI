"""AI Skill Gap Analysis & Personalized Learning Roadmap Generator."""

from __future__ import annotations

from app.services.eligibility import canonical_skill

LEARNING_GUIDE = {
    "python": ("High", "Practice core Python, data structures, comprehensions, file I/O, and build a Flask/FastAPI mini project."),
    "sql": ("High", "Master JOINs, GROUP BY, subqueries, window functions, indexing, and query optimization on MySQL/PostgreSQL."),
    "pandas": ("High", "Work on real CSV datasets using groupby, merge, pivot tables, missing-value handling, and feature engineering."),
    "numpy": ("Medium", "Practice vectorized array operations, broadcasting, linear algebra basics, and statistical aggregations."),
    "scikit-learn": ("High", "Build end-to-end pipelines with train/test split, cross-validation, preprocessing, classification, and metrics."),
    "machine learning": ("High", "Study supervised vs unsupervised learning, bias-variance tradeoff, overfitting, regularization, and evaluation."),
    "nlp": ("Medium", "Explore tokenization, stopwords, TF-IDF, cosine similarity, named entity recognition, and text classification."),
    "flask": ("Medium", "Build RESTful APIs with blueprints, SQLAlchemy ORM, JWT auth, input validation, and structured error handling."),
    "react": ("High", "Master hooks (useState/useEffect), routing, API integration with Axios, forms, and responsive Tailwind layouts."),
    "javascript": ("High", "Strengthen ES6+, async/await, promises, closures, DOM concepts, and array transformation methods."),
    "java": ("High", "Review core Java, collections framework, exception handling, multithreading basics, and OOP principles."),
    "c++": ("Medium", "Practice STL containers, pointers/references, memory management, and competitive DSA problems."),
    "power bi": ("Medium", "Build interactive dashboards with Power Query cleaning, star-schema modeling, DAX measures, and drill-throughs."),
    "tableau": ("Medium", "Create calculated fields, parameters, dual-axis charts, and storytelling dashboards."),
    "excel": ("Medium", "Master XLOOKUP/VLOOKUP, Pivot Tables, conditional formatting, formulas, and KPI dashboards."),
    "pytest": ("High", "Write fixtures, parametrized tests, mocking, API integration tests, and coverage reports."),
    "selenium": ("Medium", "Learn locators, explicit waits, Page Object Model, assertions, and headless browser automation."),
    "api testing": ("High", "Validate status codes, schemas, auth headers, negative inputs, and edge cases using Postman & Pytest."),
    "manual testing": ("Medium", "Practice test plan creation, boundary value analysis, equivalence partitioning, and bug reporting."),
    "qa testing": ("High", "Combine functional test case design, regression suites, API checks, and defect lifecycle tracking."),
    "docker": ("Medium", "Write Dockerfiles, docker-compose multi-service setups, volume mounts, and environment configs."),
    "aws": ("Medium", "Understand EC2, S3, RDS, IAM least-privilege basics, and cloud deployment fundamentals."),
    "git": ("High", "Practice branching, rebasing, pull requests, conflict resolution, and clean commit history."),
    "object-oriented programming": ("High", "Review encapsulation, inheritance, polymorphism, abstraction, and SOLID design principles."),
    "data structures & algorithms": ("High", "Solve arrays, hash maps, stacks/queues, trees, graphs, sorting, and dynamic programming problems."),
    "rest apis": ("High", "Design clean resource URLs, HTTP methods, idempotency, pagination, and proper status codes."),
    "statistics": ("Medium", "Study distributions, hypothesis testing, p-values, confidence intervals, correlation, and regression."),
}

ROLE_DEFAULT_SKILLS = {
    "software developer": ["Python", "SQL", "Object-Oriented Programming", "Data Structures & Algorithms", "REST APIs", "Git", "React"],
    "python developer": ["Python", "Flask", "SQL", "REST APIs", "Pytest", "Git", "Object-Oriented Programming"],
    "data analyst": ["SQL", "Python", "Pandas", "NumPy", "Excel", "Power BI", "Data Analytics"],
    "ai/ml engineer": ["Python", "Pandas", "NumPy", "Scikit-learn", "Machine Learning", "NLP", "SQL"],
    "qa engineer": ["QA Testing", "Manual Testing", "API Testing", "Pytest", "Selenium", "Postman", "SQL"],
    "full stack developer": ["JavaScript", "React", "Python", "Flask", "SQL", "REST APIs", "Git", "Tailwind CSS"],
}


def generate_skill_gap_analysis(student, target_role: str, required_skills: list[str] | None = None) -> dict:
    """Compare student's current skills & proficiency against a target role/drive."""
    role_key = (target_role or "software developer").strip().lower()
    req_skills = [s.strip() for s in (required_skills or []) if s.strip()]
    if not req_skills:
        req_skills = ROLE_DEFAULT_SKILLS.get(role_key, ROLE_DEFAULT_SKILLS["software developer"])

    # Deduplicate preserving order
    dedup_req = []
    seen_req = set()
    for s in req_skills:
        c = canonical_skill(s)
        if c not in seen_req:
            seen_req.add(c)
            dedup_req.append(s)
    req_skills = dedup_req

    student_skill_lookup = {}
    for sk in student.skills:
        student_skill_lookup[canonical_skill(sk.skill_name)] = sk

    # Also recognize skills extracted from the active resume (marked as unverified/beginner if not in profile)
    resume = student.active_resume()
    resume_skills = set()
    if resume and resume.analysis_json:
        for rs in resume.analysis_json.get("extracted_skills", []):
            resume_skills.add(canonical_skill(rs))

    matched_skills = []
    skills_to_improve = []
    missing_skills = []
    learning_priorities = []

    for skill in req_skills:
        c = canonical_skill(skill)
        if c in student_skill_lookup:
            sk_obj = student_skill_lookup[c]
            matched_skills.append(skill)
            if sk_obj.proficiency == "beginner":
                skills_to_improve.append(skill)
                _, action = LEARNING_GUIDE.get(
                    c, ("Medium", f"Deepen practical proficiency in {skill} through a real project and interview drills.")
                )
                learning_priorities.append(
                    {
                        "skill": skill,
                        "status": "needs_improvement",
                        "priority": "Medium",
                        "recommendation": action,
                    }
                )
        elif c in resume_skills:
            skills_to_improve.append(skill)
            matched_skills.append(skill)
            _, action = LEARNING_GUIDE.get(
                c, ("Medium", f"Found in resume but not listed in your profile skills — add it and strengthen examples.")
            )
            learning_priorities.append(
                {
                    "skill": skill,
                    "status": "needs_improvement",
                    "priority": "Medium",
                    "recommendation": action,
                }
            )
        else:
            missing_skills.append(skill)
            priority, action = LEARNING_GUIDE.get(
                c, ("High", f"Learn fundamentals of {skill} and build a portfolio example demonstrating it.")
            )
            learning_priorities.append(
                {
                    "skill": skill,
                    "status": "missing",
                    "priority": priority,
                    "recommendation": action,
                }
            )

    priority_rank = {"High": 0, "Medium": 1, "Low": 2}
    learning_priorities.sort(key=lambda item: (0 if item["status"] == "missing" else 1, priority_rank.get(item["priority"], 2)))

    total = len(req_skills)
    strong_count = len(matched_skills) - len(skills_to_improve)
    readiness_score = round(((strong_count + 0.5 * len(skills_to_improve)) / total) * 100.0, 1) if total else 100.0

    summary = (
        f"Readiness for '{target_role}' is {readiness_score}%: "
        f"{len(matched_skills)}/{total} skills covered, {len(missing_skills)} missing, "
        f"and {len(skills_to_improve)} requiring deeper proficiency."
    )

    return {
        "target_role": target_role,
        "required_skills": req_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "skills_to_improve": skills_to_improve,
        "learning_priorities": learning_priorities,
        "readiness_score": readiness_score,
        "summary": summary,
    }
