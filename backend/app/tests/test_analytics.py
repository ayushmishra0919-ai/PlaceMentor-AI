from app.models import Company, Student


def test_analytics_overview_matches_db_counts(client, officer_headers, app):
    with app.app_context():
        expected_students = Student.query.count()
        expected_placed = Student.query.filter_by(placement_status="placed").count()
        expected_companies = Company.query.count()

    resp = client.get("/api/analytics/overview", headers=officer_headers)
    assert resp.status_code == 200
    data = resp.get_json()
    ov = data["overview"]
    assert ov["total_students"] == expected_students
    assert ov["placed_students"] == expected_placed
    assert ov["total_companies"] == expected_companies
    assert len(data["branch_analytics"]) > 0
    assert len(data["conversion_funnel"]) == 4


def test_analytics_csv_export(client, officer_headers):
    resp = client.get("/api/analytics/export/csv?report_type=students", headers=officer_headers)
    assert resp.status_code == 200
    assert "text/csv" in resp.mimetype
    csv_text = resp.get_data(as_text=True)
    assert "Roll Number,Student Name,Branch" in csv_text


def test_analytics_branch_filter(client, officer_headers):
    resp = client.get("/api/analytics/overview?branch=CSE", headers=officer_headers)
    assert resp.status_code == 200
    branches = resp.get_json()["branch_analytics"]
    assert all(b["branch"] == "CSE" for b in branches)
