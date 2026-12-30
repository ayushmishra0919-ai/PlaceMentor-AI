import io


def test_student_profile_update_and_skills_crud(client, student_headers):
    upd = client.put(
        "/api/students/me",
        headers=student_headers,
        json={"cgpa": 8.85, "bio": "Updated bio for testing.", "github_url": "https://github.com/example"},
    )
    assert upd.status_code == 200
    assert upd.get_json()["student"]["cgpa"] == 8.85

    sk = client.post(
        "/api/students/me/skills",
        headers=student_headers,
        json={"skill_name": "Docker", "category": "tool", "proficiency": "intermediate"},
    )
    assert sk.status_code == 201
    sk_id = sk.get_json()["skill"]["id"]

    rem = client.delete(f"/api/students/me/skills/{sk_id}", headers=student_headers)
    assert rem.status_code == 200


def test_resume_upload_rejects_invalid_extension(client, student_headers):
    data = {"resume": (io.BytesIO(b"not a pdf"), "malware.txt")}
    resp = client.post(
        "/api/students/me/resume",
        headers=student_headers,
        data=data,
        content_type="multipart/form-data",
    )
    assert resp.status_code == 400
    assert "Unsupported file type" in resp.get_json()["error"]


def test_officer_company_and_drive_crud(client, officer_headers):
    comp = client.post(
        "/api/companies",
        headers=officer_headers,
        json={
            "name": "Acme Test Corp",
            "industry": "Software",
            "location": "Pune, India",
            "hr_contact_email": "hr@acme.test",
        },
    )
    assert comp.status_code == 201
    company_id = comp.get_json()["company"]["id"]

    upd = client.put(
        f"/api/companies/{company_id}",
        headers=officer_headers,
        json={"location": "Bengaluru, India"},
    )
    assert upd.status_code == 200
    assert upd.get_json()["company"]["location"] == "Bengaluru, India"

    drv = client.post(
        "/api/drives",
        headers=officer_headers,
        json={
            "company_id": company_id,
            "job_title": "Python QA Intern",
            "package_lpa": 9.0,
            "location": "Bengaluru, India",
            "academic_year": "2025-26",
            "min_cgpa": 7.0,
            "max_backlogs": 0,
            "eligible_branches": ["CSE", "IT"],
            "eligible_grad_years": [2026],
            "required_skills": ["Python", "SQL"],
            "job_description": "Automated testing and API quality engineering.",
            "application_deadline": "2026-12-31",
        },
    )
    assert drv.status_code == 201
    drive_id = drv.get_json()["drive"]["id"]

    elig = client.get(f"/api/drives/{drive_id}/eligibility", headers=officer_headers)
    assert elig.status_code == 200
    summary = elig.get_json()["summary"]
    assert summary["total_students"] == summary["eligible_count"] + summary["ineligible_count"]

    del_drv = client.delete(f"/api/drives/{drive_id}", headers=officer_headers)
    assert del_drv.status_code == 200
    del_comp = client.delete(f"/api/companies/{company_id}", headers=officer_headers)
    assert del_comp.status_code == 200
