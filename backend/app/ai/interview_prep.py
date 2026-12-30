"""AI Interview Preparation Module.

Provides structured domain/difficulty question banks covering Python, SQL, OOP,
Data Analytics, QA Testing, Software Development, and HR. Uses an external LLM
when configured, otherwise serves the verified local question bank honestly.
"""

from __future__ import annotations

import json
import requests
from flask import current_app
from app.config import get_llm_status

QUESTION_BANK = [
    # Python
    {"domain": "Python", "difficulty": "easy", "question": "What is the difference between a list and a tuple in Python?", "answer": "Lists are mutable (can be modified in place using append/remove) and use square brackets [], while tuples are immutable and use parentheses (). Tuples are slightly faster and can be used as dictionary keys if their contents are hashable.", "tip": "Mention immutability and hashability as key practical differences."},
    {"domain": "Python", "difficulty": "easy", "question": "Explain list comprehension with an example.", "answer": "List comprehension is a concise syntax for creating lists from iterables: squares = [x*x for x in range(10) if x % 2 == 0]. It is readable and often faster than appending inside an explicit for-loop.", "tip": "Show filtering inside comprehension and avoid deeply nested ones."},
    {"domain": "Python", "difficulty": "medium", "question": "What are Python decorators and where are they used?", "answer": "A decorator is a higher-order function that wraps another function to extend or modify its behavior without altering its source code. In Flask, @app.route and custom @role_required decorators handle routing and authorization.", "tip": "Use a real Flask example such as authentication middleware."},
    {"domain": "Python", "difficulty": "medium", "question": "How does garbage collection and memory management work in Python?", "answer": "CPython primarily uses reference counting to free objects immediately when their reference count drops to zero, supplemented by a generational cyclic garbage collector to detect and clean reference cycles.", "tip": "Mention both reference counting and cyclic GC."},
    {"domain": "Python", "difficulty": "hard", "question": "Explain the GIL (Global Interpreter Lock) and its impact on multithreading.", "answer": "In standard CPython, the GIL is a mutex allowing only one thread to execute Python bytecode at a time. It does not hinder I/O-bound tasks (network/file calls release the GIL), but limits CPU-bound multithreading. Use multiprocessing or native extensions for CPU-bound parallelism.", "tip": "Contrast threading vs multiprocessing vs asyncio."},

    # SQL
    {"domain": "SQL", "difficulty": "easy", "question": "What is the difference between WHERE and HAVING clauses?", "answer": "WHERE filters individual rows before grouping/aggregation occurs. HAVING filters grouped rows after GROUP BY and aggregate functions (COUNT, AVG, SUM) are computed.", "tip": "Give a quick query counting students per branch with HAVING COUNT(*) > 5."},
    {"domain": "SQL", "difficulty": "easy", "question": "Explain INNER JOIN vs LEFT JOIN.", "answer": "INNER JOIN returns only rows with matching keys in both tables. LEFT JOIN returns all rows from the left table and matching rows from the right table, filling unmatched right columns with NULL.", "tip": "Use students and applications tables as a relatable example."},
    {"domain": "SQL", "difficulty": "medium", "question": "How do database indexes improve performance, and what is the trade-off?", "answer": "Indexes (typically B-Trees) allow the engine to locate matching rows in O(log n) instead of a full table scan. The trade-off is extra disk space and slightly slower INSERT/UPDATE/DELETE operations since indexes must also be updated.", "tip": "Mention indexing foreign keys and frequently filtered columns."},
    {"domain": "SQL", "difficulty": "medium", "question": "Write a SQL query to find the second-highest package offered in applications.", "answer": "SELECT MAX(offered_package_lpa) FROM applications WHERE offered_package_lpa < (SELECT MAX(offered_package_lpa) FROM applications); Alternatively, use DENSE_RANK() OVER (ORDER BY offered_package_lpa DESC) and filter rank = 2.", "tip": "Clarify handling of duplicate highest salaries (RANK vs DENSE_RANK)."},
    {"domain": "SQL", "difficulty": "hard", "question": "Explain ACID properties and transaction isolation levels.", "answer": "ACID stands for Atomicity (all-or-nothing), Consistency (valid state transitions), Isolation (concurrent transactions don't corrupt each other), and Durability (committed writes survive crashes). Common isolation levels are Read Uncommitted, Read Committed, Repeatable Read (MySQL InnoDB default), and Serializable.", "tip": "Connect isolation levels to dirty reads and phantom reads."},

    # OOP
    {"domain": "OOP", "difficulty": "easy", "question": "What are the four pillars of Object-Oriented Programming?", "answer": "Encapsulation (bundling data and methods, controlling access), Inheritance (reusing/extending parent behavior), Polymorphism (uniform interface with different implementations), and Abstraction (hiding internal complexity behind clear contracts).", "tip": "Provide one concrete example from a project you built."},
    {"domain": "OOP", "difficulty": "medium", "question": "Explain method overloading vs method overriding.", "answer": "Overriding occurs in inheritance when a subclass provides its own implementation of a parent method with the same signature (runtime polymorphism). Overloading defines multiple methods with the same name but different parameter lists (supported via default args/*args in Python).", "tip": "Note how Python handles polymorphism dynamically."},
    {"domain": "OOP", "difficulty": "hard", "question": "What are the SOLID principles? Briefly explain two.", "answer": "Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, and Dependency Inversion. For example, SRP ensures a class has one reason to change (e.g., separating eligibility rules from Flask routes), and DIP decouples high-level logic from concrete database/LLM adapters.", "tip": "Explain how SOLID improved modularity in PlaceMentor AI."},

    # Data Analytics
    {"domain": "Data Analytics", "difficulty": "easy", "question": "What is the difference between mean, median, and mode, and when is median preferred?", "answer": "Mean is the arithmetic average, median is the middle value when sorted, and mode is the most frequent value. Median is preferred when data is skewed or contains outliers (such as salary packages) because extreme values distort the mean.", "tip": "Always connect median vs mean to placement package distributions."},
    {"domain": "Data Analytics", "difficulty": "medium", "question": "How do you handle missing values in a Pandas DataFrame?", "answer": "First inspect missingness with df.isna().sum() and understand why data is missing. Options include dropping rows/columns when sparsity is extreme, imputing with median/mode for numeric/categorical data, forward-filling time series, or adding missingness indicator flags.", "tip": "Always fit imputers only on training data to avoid leakage."},
    {"domain": "Data Analytics", "difficulty": "hard", "question": "What is data leakage in analytics/ML pipelines and how do you prevent it?", "answer": "Data leakage occurs when information from the test set or future outcomes accidentally influences model training (e.g., scaling/imputing before splitting, or including post-placement salary as an input feature to predict placement). Prevent it with strict train/test splits and scikit-learn Pipelines.", "tip": "Give a real example: excluding placed_package_lpa when predicting placement."},

    # QA Testing
    {"domain": "QA Testing", "difficulty": "easy", "question": "What is the difference between verification and validation?", "answer": "Verification checks whether we are building the product right (reviews, specs, static checks). Validation checks whether we are building the right product (dynamic testing against user expectations).", "tip": "Remember: static vs dynamic checking."},
    {"domain": "QA Testing", "difficulty": "easy", "question": "Explain severity vs priority in bug reporting.", "answer": "Severity measures the technical impact of a defect on the system (e.g., crash = Critical). Priority measures how urgently the business wants it fixed (e.g., wrong company logo on landing page may be Low severity but High priority before a launch).", "tip": "Always include a contrasting example."},
    {"domain": "QA Testing", "difficulty": "medium", "question": "What is the difference between smoke testing, sanity testing, and regression testing?", "answer": "Smoke testing verifies critical core paths after a new build (build stability). Sanity testing checks a specific fix or small area quickly. Regression testing re-runs broader test suites to confirm recent changes did not break existing features.", "tip": "Mention running Pytest automatically for regression checks."},
    {"domain": "QA Testing", "difficulty": "medium", "question": "How do you perform API testing effectively?", "answer": "Validate HTTP status codes (200, 201, 400, 401, 403, 404, 409), JSON schema and data types, boundary/invalid inputs, authentication & RBAC enforcement, duplicate-record handling, and database persistence.", "tip": "Reference testing duplicate registration and unauthorized role access."},
    {"domain": "QA Testing", "difficulty": "hard", "question": "Explain Boundary Value Analysis (BVA) and Equivalence Partitioning using an eligibility engine.", "answer": "Equivalence Partitioning divides inputs into valid/invalid classes (e.g., CGPA < 7.0 vs >= 7.0). BVA specifically tests edge values where defects cluster: 6.99, 7.00, 7.01 for minimum CGPA, and 0 vs 1 for maximum active backlogs.", "tip": "Directly tie QA techniques to the eligibility engine rules."},

    # Software Development
    {"domain": "Software Development", "difficulty": "easy", "question": "What is the difference between HTTP GET, POST, PUT, PATCH, and DELETE?", "answer": "GET retrieves data (safe, idempotent). POST creates resources. PUT replaces a resource (idempotent). PATCH applies partial updates. DELETE removes a resource.", "tip": "Mention idempotency and appropriate response codes."},
    {"domain": "Software Development", "difficulty": "medium", "question": "How does JWT authentication work and how do you secure it?", "answer": "After credential verification, the server signs a header.payload.signature token containing claims like sub and role. The client sends it in Authorization: Bearer <token>. Secure it with strong secrets, short expiration, HTTPS, proper password hashing, and server-side RBAC checks.", "tip": "Note that JWT payload is Base64-encoded, NOT encrypted."},
    {"domain": "Software Development", "difficulty": "hard", "question": "How do you prevent SQL injection and broken access control in a Flask REST API?", "answer": "Use parameterized queries via SQLAlchemy ORM (never concatenate user input into SQL strings), validate request payloads strictly, verify JWT identity & role decorators on every protected route, and enforce record ownership checks so students can only mutate their own data.", "tip": "Give an example of ownership checks on profile updates."},

    # HR
    {"domain": "HR", "difficulty": "easy", "question": "Tell me about yourself.", "answer": "Structure using Present–Past–Future: summarize your degree/branch and core technical strengths, highlight 1-2 impactful projects or internships with measurable results, and explain why you are excited to contribute to this role.", "tip": "Keep it focused and under 90 seconds."},
    {"domain": "HR", "difficulty": "medium", "question": "Describe a challenging bug or project obstacle you faced and how you solved it.", "answer": "Use the STAR framework (Situation, Task, Action, Result): explain the context, the specific technical root cause you diagnosed, how you fixed and verified it (e.g., adding a test case), and the measurable outcome.", "tip": "Own your contribution clearly without blaming teammates."},
    {"domain": "HR", "difficulty": "medium", "question": "Why should we hire you as a fresher?", "answer": "Highlight your strong fundamentals (coding, SQL, analytics, testing), proven ability to ship an end-to-end project independently, adaptability to learn quickly, and genuine alignment with the company's domain.", "tip": "Back every strength with a concrete example."},
]

AVAILABLE_DOMAINS = sorted({q["domain"] for q in QUESTION_BANK})


def _call_llm_questions(role: str, domain: str, difficulty: str, count: int) -> list[dict] | None:
    cfg = get_llm_status(current_app.config)
    if not cfg["configured"]:
        return None
    prompt = (
        f"Generate {count} interview questions for a fresher applying for '{role}' "
        f"focusing on domain '{domain}' at '{difficulty}' difficulty. "
        "Return STRICT JSON array of objects with keys: domain, difficulty, question, answer, tip."
    )
    try:
        if cfg["provider"] == "openai":
            resp = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {current_app.config['OPENAI_API_KEY']}", "Content-Type": "application/json"},
                json={
                    "model": cfg["model"],
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.5,
                },
                timeout=15,
            )
            if resp.status_code == 200:
                raw = resp.json()["choices"][0]["message"]["content"].strip()
                raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                data = json.loads(raw)
                if isinstance(data, list) and data:
                    return data[:count]
        elif cfg["provider"] == "gemini":
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{cfg['model']}:generateContent?key={current_app.config['GEMINI_API_KEY']}"
            resp = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=15)
            if resp.status_code == 200:
                raw = resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                data = json.loads(raw)
                if isinstance(data, list) and data:
                    return data[:count]
    except Exception:
        return None
    return None


def generate_interview_questions(
    job_role: str = "Software Developer",
    domain: str = "All",
    difficulty: str = "all",
    count: int = 6,
) -> dict:
    count = max(1, min(15, int(count or 6)))
    diff_norm = (difficulty or "all").strip().lower()
    dom_norm = (domain or "all").strip().lower()

    llm_questions = _call_llm_questions(job_role, domain, difficulty, count)
    if llm_questions:
        return {
            "job_role": job_role,
            "domain": domain,
            "difficulty": difficulty,
            "mode": "llm_api",
            "disclosure": f"Generated dynamically via configured LLM API ({get_llm_status(current_app.config)['provider']}).",
            "available_domains": AVAILABLE_DOMAINS,
            "questions": llm_questions,
        }

    filtered = []
    for q in QUESTION_BANK:
        dom_ok = dom_norm in ("all", "") or q["domain"].lower() == dom_norm
        diff_ok = diff_norm in ("all", "") or q["difficulty"].lower() == diff_norm
        if dom_ok and diff_ok:
            filtered.append(q)

    # Relax difficulty filter if exact combination yields empty list
    if not filtered and dom_norm not in ("all", ""):
        filtered = [q for q in QUESTION_BANK if q["domain"].lower() == dom_norm]

    return {
        "job_role": job_role,
        "domain": domain,
        "difficulty": difficulty,
        "mode": "local_question_bank",
        "disclosure": "No external LLM API key configured. Serving curated structured local question bank.",
        "available_domains": AVAILABLE_DOMAINS,
        "questions": filtered[:count],
    }
