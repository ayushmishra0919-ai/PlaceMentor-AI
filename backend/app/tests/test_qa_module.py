def test_qa_module_lifecycle(client, officer_headers):
    # Initial seeded test cases must NOT be pre-marked passed
    summary_init = client.get("/api/qa/summary", headers=officer_headers).get_json()["summary"]
    assert summary_init["total_tests"] == 18
    assert summary_init["passed"] == 0
    assert summary_init["not_run"] == 18

    # Create a new test case
    create = client.post(
        "/api/qa/test-cases",
        headers=officer_headers,
        json={
            "module": "Smoke",
            "scenario": "Verify health endpoint returns ok",
            "test_steps": "GET /api/health",
            "expected_result": "HTTP 200 and status ok",
            "priority": "high",
        },
    )
    assert create.status_code == 201
    tc = create.get_json()["test_case"]
    assert tc["status"] == "not_run"

    # Log actual execution
    exec_resp = client.post(
        f"/api/qa/test-cases/{tc['id']}/execute",
        headers=officer_headers,
        json={"status": "pass", "actual_result": "Returned HTTP 200 with status=ok.", "execution_type": "manual"},
    )
    assert exec_resp.status_code == 201

    summary_after = client.get("/api/qa/summary", headers=officer_headers).get_json()["summary"]
    assert summary_after["total_tests"] == 19
    assert summary_after["passed"] == 1
    assert summary_after["pass_percentage_of_executed"] == 100.0

    csv_resp = client.get("/api/qa/export/csv", headers=officer_headers)
    assert csv_resp.status_code == 200
    assert "Test Case ID,Module,Scenario" in csv_resp.get_data(as_text=True)
