import os
import pytest
from app import create_app
from app.config import TestConfig
from app.extensions import REVOKED_JTIS, db
from app.services.seed_service import seed_demo_data


@pytest.fixture()
def app():
    REVOKED_JTIS.clear()
    application = create_app(TestConfig)
    with application.app_context():
        db.create_all()
        seed_demo_data(reset=False)
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def _login(client, email: str, password: str) -> str:
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.get_json()
    return resp.get_json()["access_token"]


@pytest.fixture()
def officer_headers(client):
    pw = os.getenv("DEMO_OFFICER_PASSWORD", "Officer@Demo123")
    token = _login(client, "officer@placementor.demo", pw)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def student_headers(client):
    pw = os.getenv("DEMO_STUDENT_PASSWORD", "Student@Demo123")
    token = _login(client, "student@placementor.demo", pw)
    return {"Authorization": f"Bearer {token}"}
