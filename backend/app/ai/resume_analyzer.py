"""AI Resume Analyzer: PDF/DOCX text extraction + NLP skill & section parsing."""

from __future__ import annotations

import re
from pathlib import Path
from docx import Document
from pypdf import PdfReader
from app.services.eligibility import canonical_skill

PROGRAMMING_LANGUAGES = [
    "Python", "Java", "C", "C++", "C#", "JavaScript", "TypeScript", "SQL",
    "Go", "Rust", "Kotlin", "Swift", "PHP", "Ruby", "R", "MATLAB", "Scala", "Bash",
]

TECH_SKILL_CATALOG = [
    "Python", "Java", "C", "C++", "C#", "JavaScript", "TypeScript", "SQL",
    "HTML", "CSS", "React", "Angular", "Vue", "Next.js", "Node.js", "Express",
    "Flask", "Django", "FastAPI", "Spring Boot", "REST APIs", "GraphQL",
    "MySQL", "PostgreSQL", "MongoDB", "Redis", "SQLite", "Oracle",
    "Pandas", "NumPy", "Scikit-learn", "TensorFlow", "PyTorch", "Keras",
    "NLP", "TF-IDF", "Machine Learning", "Deep Learning", "Computer Vision",
    "Data Analytics", "Power BI", "Tableau", "Excel", "Matplotlib", "Seaborn",
    "Docker", "Kubernetes", "AWS", "Azure", "GCP", "Linux", "Git", "GitHub",
    "CI/CD", "Jenkins", "Terraform", "Pytest", "Selenium", "Cypress", "Postman",
    "Manual Testing", "API Testing", "QA Testing", "Unit Testing", "JIRA",
    "Object-Oriented Programming", "Data Structures & Algorithms", "DBMS",
    "Operating Systems", "Computer Networks", "System Design", "Agile",
    "Microservices", "Spark", "Airflow", "ETL", "Tailwind CSS", "Bootstrap",
    "Communication", "Problem Solving", "Teamwork", "Leadership",
]

SYNONYM_PATTERNS = {
    "REST APIs": [r"\brest\s*apis?\b", r"\brestful\b"],
    "Object-Oriented Programming": [r"\boops?\b", r"\bobject[\s-]oriented\b"],
    "Data Structures & Algorithms": [r"\bdsa\b", r"\bdata structures\b", r"\balgorithms\b"],
    "Machine Learning": [r"\bmachine learning\b", r"\bml\b"],
    "Deep Learning": [r"\bdeep learning\b"],
    "Natural Language Processing": [r"\bnlp\b", r"\bnatural language\b"],
    "Scikit-learn": [r"\bscikit[\s-]learn\b", r"\bsklearn\b"],
    "Power BI": [r"\bpower\s*bi\b"],
    "Tailwind CSS": [r"\btailwind\b"],
    "QA Testing": [r"\bqa\b", r"\bquality assurance\b", r"\bsoftware testing\b"],
    "Manual Testing": [r"\bmanual testing\b"],
    "API Testing": [r"\bapi testing\b"],
    "Unit Testing": [r"\bunit testing\b"],
    "Node.js": [r"\bnode\.?js\b"],
    "Next.js": [r"\bnext\.?js\b"],
    "React": [r"\breact\.?js\b", r"\breact\b"],
    "CI/CD": [r"\bci\s*/\s*cd\b", r"\bcontinuous integration\b"],
    "C++": [r"\bc\+\+\b", r"\bcpp\b"],
    "C#": [r"\bc#\b", r"\bcsharp\b"],
}


def extract_text_from_file(file_path: str, file_type: str) -> str:
    path = Path(file_path)
    ext = file_type.lower().lstrip(".")
    if ext == "pdf":
        reader = PdfReader(str(path))
        chunks = []
        for page in reader.pages:
            chunks.append(page.extract_text() or "")
        return "\n".join(chunks).strip()
    if ext == "docx":
        doc = Document(str(path))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    paragraphs.append(row_text)
        return "\n".join(paragraphs).strip()
    raise ValueError(f"Unsupported file format: {file_type}")


def _extract_skills(text: str) -> tuple[list[str], list[str]]:
    lowered = text.lower()
    found: list[str] = []
    seen = set()

    for skill in TECH_SKILL_CATALOG:
        matched = False
        if skill in SYNONYM_PATTERNS:
            matched = any(re.search(pat, lowered) for pat in SYNONYM_PATTERNS[skill])
        else:
            escaped = re.escape(skill.lower())
            if skill in ("C", "R"):
                # Strict boundary to avoid false positives inside words
                matched = bool(re.search(rf"(?<![A-Za-z0-9#+]){escaped}(?![A-Za-z0-9#+])", text))
            else:
                matched = bool(re.search(rf"(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9])", lowered))
        if matched and canonical_skill(skill) not in seen:
            seen.add(canonical_skill(skill))
            found.append(skill)

    langs_set = {l.lower() for l in PROGRAMMING_LANGUAGES}
    languages = [s for s in found if s.lower() in langs_set]
    return found, languages


def _extract_section_lines(text: str, headers: list[str], stop_headers: list[str]) -> list[str]:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    capture = False
    collected = []
    header_re = re.compile(r"^(" + "|".join(headers) + r")[\s:|-]*$", re.IGNORECASE)
    stop_re = re.compile(r"^(" + "|".join(stop_headers) + r")[\s:|-]*$", re.IGNORECASE)
    for ln in lines:
        if header_re.match(ln):
            capture = True
            continue
        if capture and stop_re.match(ln):
            break
        if capture:
            collected.append(ln)
    return collected[:10]


def _extract_education(text: str) -> list[str]:
    lines = _extract_section_lines(
        text,
        headers=[r"education", r"academic(?:s| background| qualification)?"],
        stop_headers=[r"skills?", r"technical skills?", r"projects?", r"experience", r"work experience", r"internships?", r"certifications?", r"achievements?"],
    )
    if lines:
        return lines
    matches = []
    for ln in text.splitlines():
        if re.search(r"\b(b\.?tech|b\.?e\.?|m\.?tech|bca|mca|b\.?sc|m\.?sc|bachelor|master|cgpa|gpa|university|institute|college)\b", ln, re.IGNORECASE):
            cleaned = ln.strip()
            if cleaned and cleaned not in matches:
                matches.append(cleaned)
    return matches[:6]


def _extract_projects(text: str) -> list[str]:
    return _extract_section_lines(
        text,
        headers=[r"projects?", r"academic projects?", r"key projects?", r"personal projects?"],
        stop_headers=[r"education", r"skills?", r"technical skills?", r"experience", r"work experience", r"certifications?", r"achievements?", r"languages?", r"publications?"],
    )


def _extract_certifications(text: str) -> list[str]:
    return _extract_section_lines(
        text,
        headers=[r"certifications?", r"certificates?", r"courses? & certifications?", r"licenses?"],
        stop_headers=[r"education", r"skills?", r"projects?", r"experience", r"achievements?", r"declaration", r"hobbies"],
    )


def _extract_experience(text: str) -> list[str]:
    return _extract_section_lines(
        text,
        headers=[r"experience", r"work experience", r"internships?", r"employment", r"professional experience"],
        stop_headers=[r"education", r"skills?", r"technical skills?", r"projects?", r"certifications?", r"achievements?", r"declaration"],
    )


def _extract_contact_signals(text: str) -> dict:
    email_match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    phone_match = re.search(r"(?:\+?\d{1,3}[\s-]?)?[6-9]\d{9}", text)
    has_github = bool(re.search(r"github\.com", text, re.IGNORECASE))
    has_linkedin = bool(re.search(r"linkedin\.com", text, re.IGNORECASE))
    cgpa_match = re.search(r"\b(?:cgpa|gpa)\s*[:=-]?\s*(\d(?:\.\d{1,2})?)\b", text, re.IGNORECASE)
    return {
        "email_detected": email_match.group(0) if email_match else None,
        "phone_detected": phone_match.group(0) if phone_match else None,
        "has_github": has_github,
        "has_linkedin": has_linkedin,
        "cgpa_detected": float(cgpa_match.group(1)) if cgpa_match else None,
    }


def analyze_resume_text(text: str, required_skills: list[str] | None = None, target_role: str | None = None) -> dict:
    """Perform NLP extraction, job-skill matching, and actionable feedback generation."""
    cleaned_text = (text or "").strip()
    if not cleaned_text:
        return {
            "word_count": 0,
            "extracted_skills": [],
            "programming_languages": [],
            "education": [],
            "projects": [],
            "certifications": [],
            "experience": [],
            "contact_signals": {},
            "matched_skills": [],
            "missing_skills": list(required_skills or []),
            "job_skill_match_percentage": 0.0,
            "resume_quality_score": 0,
            "feedback": ["No readable text was found in the resume. Avoid scanned image-only PDFs; upload a text-based PDF or DOCX."],
            "suggested_improvements": ["Export your resume directly from Word, Google Docs, or LaTeX so text can be parsed."],
        }

    words = re.findall(r"\b\w+\b", cleaned_text)
    extracted_skills, programming_languages = _extract_skills(cleaned_text)
    education = _extract_education(cleaned_text)
    projects = _extract_projects(cleaned_text)
    certifications = _extract_certifications(cleaned_text)
    experience = _extract_experience(cleaned_text)
    contact = _extract_contact_signals(cleaned_text)

    extracted_canon = {canonical_skill(s) for s in extracted_skills}
    req_list = [s.strip() for s in (required_skills or []) if s.strip()]
    matched_skills = [r for r in req_list if canonical_skill(r) in extracted_canon]
    missing_skills = [r for r in req_list if canonical_skill(r) not in extracted_canon]
    match_pct = round((len(matched_skills) / len(req_list)) * 100.0, 1) if req_list else None

    # Compute transparent heuristic quality score (0-100)
    score = 0
    if contact.get("email_detected"):
        score += 10
    if contact.get("phone_detected"):
        score += 5
    if contact.get("has_github") or contact.get("has_linkedin"):
        score += 10
    if education:
        score += 15
    if len(extracted_skills) >= 5:
        score += 20
    elif extracted_skills:
        score += 10
    if projects:
        score += 20
    if certifications:
        score += 10
    if experience:
        score += 10
    score = min(100, score)

    feedback = []
    improvements = []

    if len(words) < 150:
        feedback.append("Your resume is quite brief (< 150 words); recruiters may lack enough context on your work.")
        improvements.append("Expand project descriptions with measurable outcomes (e.g., latency reduced, accuracy achieved, users served).")
    elif len(words) > 900:
        feedback.append("Your resume is lengthy (> 900 words). Freshers typically perform best with a crisp 1-page resume.")
        improvements.append("Trim redundant bullet points and keep the most relevant technical projects and skills.")
    else:
        feedback.append(f"Good resume length ({len(words)} words) suitable for a concise fresher profile.")

    if not education:
        improvements.append("Add a clearly titled 'Education' section with degree, college, graduation year, and CGPA.")
    if not projects:
        improvements.append("Include a 'Projects' section highlighting 2-3 technical projects with tech stacks and GitHub links.")
    if not certifications:
        improvements.append("Add relevant certifications (e.g., SQL, Python, AWS, Data Analytics, or QA) to strengthen credibility.")
    if not experience:
        improvements.append("Include internships, open-source contributions, or virtual job simulations under 'Experience' if available.")
    if not contact.get("has_github"):
        improvements.append("Add your GitHub profile URL so technical interviewers can inspect your code.")
    if not contact.get("has_linkedin"):
        improvements.append("Include your LinkedIn profile URL in the resume header.")

    if missing_skills:
        role_label = f" for {target_role}" if target_role else ""
        feedback.append(
            f"Compared against target requirements{role_label}, {len(matched_skills)} of {len(req_list)} skills matched."
        )
        improvements.append(
            f"Prioritize building hands-on evidence for missing skills: {', '.join(missing_skills)}."
        )
    elif req_list:
        feedback.append("Excellent alignment — all listed target job skills appear in your resume.")

    if not re.search(r"\b\d+\s*(%|x|ms|s|users|records|rows|queries|tests|apis|endpoints)\b", cleaned_text, re.IGNORECASE):
        improvements.append("Quantify your achievements with concrete metrics (percentages, dataset sizes, test counts, response times).")

    return {
        "word_count": len(words),
        "target_role": target_role,
        "extracted_skills": extracted_skills,
        "programming_languages": programming_languages,
        "education": education,
        "projects": projects,
        "certifications": certifications,
        "experience": experience,
        "contact_signals": contact,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "job_skill_match_percentage": match_pct,
        "resume_quality_score": score,
        "feedback": feedback,
        "suggested_improvements": improvements,
    }
