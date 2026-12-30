from app.models import User


def test_student_registration_and_hashed_password(client, app):
    resp = client.post(
        "/api/auth/register",
        json={
            "full_name": "QA Test Student",
            "email": "qastudent@test.edu",
            "password": "Password123",
            "roll_number": "QA2026001",
            "branch": "CSE",
            "graduation_year": 2026,
            "cgpa": 8.2,
            "active_backlogs": 0,
        },
    )
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["access_token"]
    assert data["user"]["role"] == "student"

    with app.app_context():
        u = User.query.filter_by(email="qastudent@test.edu").first()
        assert u is not None
        assert u.password_hash != "Password123"
        assert u.check_password("Password123")


def test_duplicate_registration_prevented(client):
    resp = client.post(
        "/api/auth/register",
        json={
            "full_name": "Dup Email",
            "email": "student@placementor.demo",
            "password": "Password123",
            "roll_number": "UNIQUE999",
            "branch": "IT",
            "graduation_year": 2026,
            "cgpa": 7.5,
        },
    )
    assert resp.status_code == 409

    resp2 = client.post(
        "/api/auth/register",
        json={
            "full_name": "Dup Roll",
            "email": "brandnew@test.edu",
            "password": "Password123",
            "roll_number": "PM2026CSE001",
            "branch": "CSE",
            "graduation_year": 2026,
            "cgpa": 7.5,
        },
    )
    assert resp2.status_code == 409


def test_invalid_login_rejected(client):
    resp = client.post(
        "/api/auth/login",
        json={"email": "student@placementor.demo", "password": "WrongPassword1"},
    )
    assert resp.status_code == 401


def test_logout_revokes_token(client, student_headers):
    assert client.get("/api/auth/me", headers=student_headers).status_code == 200
    assert client.post("/api/auth/logout", headers=student_headers).status_code == 200
    assert client.get("/api/auth/me", headers=student_headers).status_code == 401


def test_password_reset_workflow(client):
    req = client.post("/api/auth/forgot-password", json={"email": "student@placementor.demo"})
    assert req.status_code == 200
    token = req.get_json()["dev_reset_token"]
    assert token

    rst = client.post(
        "/api/auth/reset-password",
        json={"token": token, "new_password": "NewPassword99"},
    )
    assert rst.status_code == 200

    # Token cannot be reused
    reuse = client.post(
        "/api/auth/reset-password",
        json={"token": token, "new_password": "AnotherPassword99"},
    )
    assert reuse.status_code == 400

    login = client.post(
        "/api/auth/login",
        json={"email": "student@placementor.demo", "password": "NewPassword99"},
    )
    assert login.status_code == 200


def test_register_validation_rejects_bad_inputs(client):
    bad_pw = client.post(
        "/api/auth/register",
        json={
            "full_name": "Weak PW",
            "email": "weakpw@test.edu",
            "password": "short",
            "roll_number": "WK001",
            "cgpa": 8.0,
        },
    )
    assert bad_pw.status_code == 400

    bad_cgpa = client.post(
        "/api/auth/register",
        json={
            "full_name": "Bad CGPA",
            "email": "badcgpa@test.edu",
            "password": "Password123",
            "roll_number": "BC001",
            "cgpa": 11.5,
        },
    )
    assert bad_cgpa.status_code == 400
