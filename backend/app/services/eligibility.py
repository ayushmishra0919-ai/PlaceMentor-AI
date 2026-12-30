"""Automatic Placement Eligibility Engine.

Compares a student's academic profile and skill set against a placement drive's
eligibility criteria without any hardcoded student-level overrides.
"""

from __future__ import annotations

SKILL_ALIASES = {
    "js": "javascript",
    "ts": "typescript",
    "py": "python",
    "postgres": "postgresql",
    "psql": "postgresql",
    "ml": "machine learning",
    "dl": "deep learning",
    "ai": "artificial intelligence",
    "node": "node.js",
    "nodejs": "node.js",
    "react": "react",
    "reactjs": "react",
    "react.js": "react",
    "sklearn": "scikit-learn",
    "powerbi": "power bi",
    "ms excel": "excel",
    "oop": "object-oriented programming",
    "oops": "object-oriented programming",
    "dsa": "data structures & algorithms",
    "data structures": "data structures & algorithms",
    "c++": "c++",
    "cpp": "c++",
    "csharp": "c#",
    "dotnet": ".net",
    "rest api": "rest apis",
    "restful api": "rest apis",
    "rest": "rest apis",
}


def canonical_skill(skill: str) -> str:
    cleaned = (skill or "").strip().lower()
    return SKILL_ALIASES.get(cleaned, cleaned)


def evaluate_eligibility(student_data: dict, drive_data: dict) -> dict:
    """Evaluate student eligibility for a placement drive.

    Returns a structured dict containing:
    - eligible (bool)
    - status ('eligible' | 'not_eligible')
    - reasons (list[str])
    - matched_skills (list[str])
    - missing_skills (list[str])
    - checks (dict of individual rule results)
    - skill_match_percentage (float)
    """
    reasons: list[str] = []

    cgpa = float(student_data.get("cgpa") or 0.0)
    min_cgpa = float(drive_data.get("min_cgpa") or 0.0)
    cgpa_ok = cgpa >= min_cgpa
    if not cgpa_ok:
        reasons.append(f"CGPA {cgpa:.2f} is below minimum required {min_cgpa:.2f}.")

    backlogs = int(student_data.get("active_backlogs") or 0)
    max_backlogs = int(drive_data.get("max_backlogs") or 0)
    backlogs_ok = backlogs <= max_backlogs
    if not backlogs_ok:
        reasons.append(
            f"Active backlogs ({backlogs}) exceed maximum allowed ({max_backlogs})."
        )

    branch = str(student_data.get("branch") or "").strip().upper()
    eligible_branches_raw = drive_data.get("eligible_branches") or []
    if isinstance(eligible_branches_raw, str):
        eligible_branches = [b.strip().upper() for b in eligible_branches_raw.split(",") if b.strip()]
    else:
        eligible_branches = [str(b).strip().upper() for b in eligible_branches_raw if str(b).strip()]
    branch_ok = (not eligible_branches) or ("ALL" in eligible_branches) or (branch in eligible_branches)
    if not branch_ok:
        reasons.append(
            f"Branch '{branch or 'N/A'}' is not in eligible branches: {', '.join(eligible_branches)}."
        )

    grad_year = int(student_data.get("graduation_year") or 0)
    eligible_years_raw = drive_data.get("eligible_grad_years") or []
    if isinstance(eligible_years_raw, str):
        eligible_years = [int(y.strip()) for y in eligible_years_raw.split(",") if y.strip().isdigit()]
    else:
        eligible_years = [int(y) for y in eligible_years_raw if str(y).isdigit()]
    year_ok = (not eligible_years) or (grad_year in eligible_years)
    if not year_ok:
        reasons.append(
            f"Graduation year {grad_year} is not eligible (allowed: {', '.join(map(str, eligible_years))})."
        )

    student_skills_raw = student_data.get("skills") or []
    student_skill_map = {}
    for s in student_skills_raw:
        name = s.get("skill_name") if isinstance(s, dict) else str(s)
        if name and name.strip():
            student_skill_map[canonical_skill(name)] = name.strip()

    req_skills_raw = drive_data.get("required_skills") or []
    if isinstance(req_skills_raw, str):
        required_skills = [s.strip() for s in req_skills_raw.split(",") if s.strip()]
    else:
        required_skills = [str(s).strip() for s in req_skills_raw if str(s).strip()]

    matched_skills: list[str] = []
    missing_skills: list[str] = []
    for req in required_skills:
        if canonical_skill(req) in student_skill_map:
            matched_skills.append(req)
        else:
            missing_skills.append(req)

    skills_ok = len(missing_skills) == 0
    if not skills_ok:
        reasons.append(f"Missing required skills: {', '.join(missing_skills)}.")

    skill_match_pct = (
        round((len(matched_skills) / len(required_skills)) * 100.0, 1)
        if required_skills
        else 100.0
    )

    eligible = cgpa_ok and backlogs_ok and branch_ok and year_ok and skills_ok

    return {
        "eligible": eligible,
        "status": "eligible" if eligible else "not_eligible",
        "reasons": reasons,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "skill_match_percentage": skill_match_pct,
        "checks": {
            "cgpa": {"passed": cgpa_ok, "actual": cgpa, "required": f">= {min_cgpa:.2f}"},
            "backlogs": {"passed": backlogs_ok, "actual": backlogs, "required": f"<= {max_backlogs}"},
            "branch": {"passed": branch_ok, "actual": branch, "required": eligible_branches or ["ALL"]},
            "graduation_year": {"passed": year_ok, "actual": grad_year, "required": eligible_years or ["ALL"]},
            "skills": {
                "passed": skills_ok,
                "actual": matched_skills,
                "required": required_skills,
            },
        },
    }


def evaluate_student_for_drive(student, drive) -> dict:
    """Convenience adapter accepting SQLAlchemy Student and PlacementDrive objects."""
    student_data = {
        "cgpa": student.cgpa,
        "active_backlogs": student.active_backlogs,
        "branch": student.branch,
        "graduation_year": student.graduation_year,
        "skills": student.skill_names(),
    }
    drive_data = {
        "min_cgpa": drive.min_cgpa,
        "max_backlogs": drive.max_backlogs,
        "eligible_branches": drive.branch_list(),
        "eligible_grad_years": drive.grad_year_list(),
        "required_skills": drive.skill_list(),
    }
    return evaluate_eligibility(student_data, drive_data)
