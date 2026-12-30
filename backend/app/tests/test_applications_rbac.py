def test_student_rbac_blocks_admin_endpoints(client, student_headers):
    assert client.get("/api/students", headers=student_headers).status_code == 403
    assert client.post("/api/companies", headers=student_headers, json={"name": "HackCorp", "industry": "IT"}).status_code == 403
    assert client.post("/api/drives", headers=student_headers, json={"job_title": "Fake"}).status_code == 403
    assert client.get("/api/analytics/export/csv", headers=student_headers).status_code == 403
    assert client.post("/api/qa/test-cases", headers=student_headers, json={}).status_code == 403


def test_apply_and_prevent_duplicate_application(client, student_headers, officer_headers):
    drives = client.get("/api/drives?eligible_only=true", headers=student_headers).get_json()["drives"]
    unapplied = [d for d in drives if not d["has_applied"] and d["status"] == "open"]
    assert len(unapplied) >= 1
    target_drive_id = unapplied[0]["id"]

    app_resp = client.post("/api/applications", headers=student_headers, json={"drive_id": target_drive_id})
    assert app_resp.status_code == 201
    app_id = app_resp.get_json()["application"]["id"]

    # Duplicate application must be rejected
    dup_resp = client.post("/api/applications", headers=student_headers, json={"drive_id": target_drive_id})
    assert dup_resp.status_code == 409

    # Officer updates status & adds interview round
    round_resp = client.post(
        f"/api/applications/{app_id}/rounds",
        headers=officer_headers,
        json={"round_name": "Technical Round", "status": "scheduled"},
    )
    assert round_resp.status_code == 201

    st_resp = client.put(
        f"/api/applications/{app_id}/status",
        headers=officer_headers,
        json={"status": "selected", "offered_package_lpa": 12.5},
    )
    assert st_resp.status_code == 200
    assert st_resp.get_json()["application"]["status"] == "selected"
