from app.services.eligibility import evaluate_eligibility


def _base_drive():
    return {
        "min_cgpa": 7.0,
        "max_backlogs": 0,
        "eligible_branches": ["CSE", "IT", "ECE"],
        "eligible_grad_years": [2026],
        "required_skills": ["Python", "SQL"],
    }


def test_eligible_student_passes():
    student = {
        "cgpa": 7.0,  # Exact boundary value
        "active_backlogs": 0,
        "branch": "CSE",
        "graduation_year": 2026,
        "skills": ["Python", "SQL", "Git"],
    }
    res = evaluate_eligibility(student, _base_drive())
    assert res["eligible"] is True
    assert res["status"] == "eligible"
    assert res["reasons"] == []
    assert res["missing_skills"] == []
    assert res["skill_match_percentage"] == 100.0


def test_cgpa_boundary_below_fails():
    student = {
        "cgpa": 6.99,
        "active_backlogs": 0,
        "branch": "CSE",
        "graduation_year": 2026,
        "skills": ["Python", "SQL"],
    }
    res = evaluate_eligibility(student, _base_drive())
    assert res["eligible"] is False
    assert any("CGPA" in r for r in res["reasons"])


def test_excess_backlogs_fails():
    student = {
        "cgpa": 8.5,
        "active_backlogs": 1,
        "branch": "IT",
        "graduation_year": 2026,
        "skills": ["Python", "SQL"],
    }
    res = evaluate_eligibility(student, _base_drive())
    assert res["eligible"] is False
    assert any("backlog" in r.lower() for r in res["reasons"])


def test_ineligible_branch_and_year_fail():
    student = {
        "cgpa": 8.2,
        "active_backlogs": 0,
        "branch": "ME",
        "graduation_year": 2025,
        "skills": ["Python", "SQL"],
    }
    res = evaluate_eligibility(student, _base_drive())
    assert res["eligible"] is False
    assert any("Branch" in r for r in res["reasons"])
    assert any("Graduation year" in r for r in res["reasons"])


def test_missing_skills_reported():
    student = {
        "cgpa": 8.0,
        "active_backlogs": 0,
        "branch": "ECE",
        "graduation_year": 2026,
        "skills": ["Python"],
    }
    res = evaluate_eligibility(student, _base_drive())
    assert res["eligible"] is False
    assert res["missing_skills"] == ["SQL"]
    assert res["matched_skills"] == ["Python"]
    assert res["skill_match_percentage"] == 50.0


def test_skill_alias_matching():
    drive = _base_drive()
    drive["required_skills"] = ["JavaScript", "Object-Oriented Programming"]
    student = {
        "cgpa": 8.0,
        "active_backlogs": 0,
        "branch": "CSE",
        "graduation_year": 2026,
        "skills": ["JS", "OOP"],
    }
    res = evaluate_eligibility(student, drive)
    assert res["eligible"] is True
    assert len(res["matched_skills"]) == 2
