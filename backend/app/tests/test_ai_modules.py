from app.models import Student


def test_ai_resume_analyzer_text(client, student_headers):
    sample_resume = """
    Ayush Demo
    Email: ayush@example.com | Phone: 9876543210
    GitHub: https://github.com/demo | LinkedIn: https://linkedin.com/in/demo
    Education
    B.Tech Computer Science, CGPA: 8.5, 2026
    Skills
    Python, SQL, Flask, React, Pandas, Git, Pytest, REST APIs
    Projects
    Built an automated placement platform increasing throughput by 40% with 25 tests.
    Certifications
    AWS Cloud Practitioner
    """
    resp = client.post(
        "/api/ai/resume-analyze",
        headers=student_headers,
        json={
            "resume_text": sample_resume,
            "required_skills": ["Python", "SQL", "Docker"],
            "target_role": "Backend Engineer",
        },
    )
    assert resp.status_code == 200
    analysis = resp.get_json()["analysis"]
    assert "Python" in analysis["extracted_skills"]
    assert "SQL" in analysis["matched_skills"]
    assert "Docker" in analysis["missing_skills"]
    assert analysis["resume_quality_score"] >= 70
    assert len(analysis["suggested_improvements"]) >= 1


def test_ai_job_recommendations(client, student_headers):
    resp = client.get("/api/ai/recommendations", headers=student_headers)
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data["recommendations"]) > 0
    assert "similarity_score" in data["recommendations"][0]
    assert "NOT actual selection probability" in data["disclaimer"]


def test_ai_skill_gap_analysis(client, student_headers):
    resp = client.post(
        "/api/ai/skill-gap",
        headers=student_headers,
        json={"target_role": "AI/ML Engineer"},
    )
    assert resp.status_code == 200
    analysis = resp.get_json()["analysis"]
    assert "readiness_score" in analysis
    assert isinstance(analysis["learning_priorities"], list)


def test_ai_chatbot_honest_fallback(client, student_headers):
    resp = client.post(
        "/api/ai/chat",
        headers=student_headers,
        json={"message": "Which drives am I eligible for?"},
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["mode"] == "local_fallback"
    assert "No external LLM API key" in data["disclosure"]
    assert data["reply"]


def test_ai_interview_prep(client, student_headers):
    resp = client.post(
        "/api/ai/interview-prep",
        headers=student_headers,
        json={"job_role": "QA Engineer", "domain": "QA Testing", "difficulty": "medium", "count": 3},
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["mode"] == "local_question_bank"
    assert len(data["questions"]) >= 1
    assert "answer" in data["questions"][0]


def test_ml_placement_predictor_metrics_and_prediction(client, student_headers):
    resp = client.post(
        "/api/ai/predict",
        headers=student_headers,
        json={
            "cgpa": 8.4,
            "active_backlogs": 0,
            "skills_count": 8,
            "projects_count": 3,
            "certifications_count": 2,
            "internship_count": 1,
            "internship_months": 3,
            "branch": "CSE",
        },
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["model_ready"] is True
    assert "accuracy" in data["metrics"]
    assert "f1_score" in data["metrics"]
    assert 0 <= data["prediction"]["estimated_probability_pct"] <= 100
    assert "NOT a guarantee" in data["disclaimer"]


def test_ml_predictor_handles_insufficient_data_safely(client, officer_headers, app):
    with app.app_context():
        Student.query.delete()
        from app.extensions import db
        db.session.commit()
    resp = client.get("/api/ai/predict/metrics", headers=officer_headers)
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["model_ready"] is False
    assert "Insufficient" in data["reason"]
