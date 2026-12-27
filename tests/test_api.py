"""API tests use an isolated in-memory SQLite database."""
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from devinsight_api.database import Base, get_db
from devinsight_api.main import app
from devinsight_api.models import User
from devinsight_api.security import create_access_token, hash_password


@pytest.fixture
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _record):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    testing_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = testing_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app)
    test_client.test_session_factory = testing_session
    yield test_client
    test_client.close()
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def reporter_headers(client):
    payload = {"username": "reporter.one", "password": "A-long-test-password-123"}
    registered = client.post("/auth/register", json=payload)
    assert registered.status_code == 201
    login = client.post("/auth/login", json=payload)
    assert login.status_code == 200
    return {"Authorization": "Bearer " + login.json()["access_token"]}


@pytest.fixture
def developer_headers(client):
    db = client.test_session_factory()
    user = User(username="developer.one", password_hash=hash_password("A-long-test-password-456"), role="Developer")
    db.add(user)
    db.commit()
    db.close()
    return {"Authorization": "Bearer " + create_access_token("developer.one", "Developer")}


@pytest.fixture
def admin_headers(client):
    db = client.test_session_factory()
    user = User(username="admin.one", password_hash=hash_password("A-long-test-password-789"), role="Administrator")
    db.add(user)
    db.commit()
    db.close()
    return {"Authorization": "Bearer " + create_access_token("admin.one", "Administrator")}


def sample_issue(**overrides):
    data = {
        "title": "Login page fails",
        "description": "The login page returns an error after submitting valid credentials.",
        "priority": "High",
        "status": "Open",
    }
    data.update(overrides)
    return data


def test_registration_login_and_current_user(client, reporter_headers):
    profile = client.get("/auth/me", headers=reporter_headers)
    assert profile.status_code == 200
    assert profile.json()["role"] == "Reporter"
    assert profile.json()["username"] == "reporter.one"


def test_invalid_login_and_duplicate_registration(client, reporter_headers):
    assert client.post("/auth/login", json={"username": "reporter.one", "password": "wrong"}).status_code == 401
    assert client.post("/auth/register", json={"username": "reporter.one", "password": "A-long-test-password-123"}).status_code == 409


def test_write_requires_authentication_and_role(client):
    assert client.post("/issues", json=sample_issue()).status_code == 401
    assert client.delete("/issues/1").status_code == 401


def test_create_and_read_issue(client, reporter_headers):
    created = client.post("/issues", json=sample_issue(), headers=reporter_headers)
    assert created.status_code == 201
    issue_id = created.json()["id"]
    assert created.json()["reporter_id"] is not None
    assert client.get(f"/issues/{issue_id}").json()["title"] == "Login page fails"


def test_list_filter_and_pagination(client, reporter_headers):
    client.post("/issues", json=sample_issue(), headers=reporter_headers)
    client.post("/issues", json=sample_issue(title="Slow dashboard", status="Resolved", priority="Low"), headers=reporter_headers)
    response = client.get("/issues", params={"status": "Resolved", "limit": 1})
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Slow dashboard"


def test_update_requires_developer_role(client, reporter_headers, developer_headers):
    issue_id = client.post("/issues", json=sample_issue(), headers=reporter_headers).json()["id"]
    payload = sample_issue(status="In Progress")
    assert client.put(f"/issues/{issue_id}", json=payload, headers=reporter_headers).status_code == 403
    updated = client.put(f"/issues/{issue_id}", json=payload, headers=developer_headers)
    assert updated.status_code == 200
    assert updated.json()["status"] == "In Progress"


def test_delete_requires_administrator_role(client, reporter_headers, admin_headers):
    issue_id = client.post("/issues", json=sample_issue(), headers=reporter_headers).json()["id"]
    assert client.delete(f"/issues/{issue_id}", headers=reporter_headers).status_code == 403
    assert client.delete(f"/issues/{issue_id}", headers=admin_headers).status_code == 204
    assert client.get(f"/issues/{issue_id}").status_code == 404


def test_invalid_payload_and_foreign_key_are_rejected(client, developer_headers, reporter_headers):
    invalid = client.post("/issues", json=sample_issue(title="x", priority="Urgent"), headers=reporter_headers)
    assert invalid.status_code == 422
    bad_reference = client.post("/issues", json=sample_issue(assignee_id=98765), headers=developer_headers)
    assert bad_reference.status_code == 400
    assert "does not exist" in bad_reference.json()["detail"]


def test_unknown_id_returns_404(client, developer_headers, admin_headers):
    assert client.get("/issues/9999").status_code == 404
    assert client.put("/issues/9999", json=sample_issue(), headers=developer_headers).status_code == 404
    assert client.delete("/issues/9999", headers=admin_headers).status_code == 404


def test_web_pages_and_static_assets(client):
    assert client.get("/").status_code == 200
    assert "Issue tracker" in client.get("/").text
    assert client.get("/issues/new").status_code == 200
    assert client.get("/login").status_code == 200
    assert client.get("/register").status_code == 200
    assert client.get("/static/app.css").status_code == 200


def test_web_search_and_detail_edit_pages(client, reporter_headers):
    issue_id = client.post("/issues", json=sample_issue(), headers=reporter_headers).json()["id"]
    result = client.get("/", params={"q": "Login page", "status": "Open"})
    assert result.status_code == 200
    assert "Login page fails" in result.text
    assert client.get(f"/issues/{issue_id}/view").status_code == 200
    assert client.get(f"/issues/{issue_id}/edit").status_code == 200


def test_classification_is_advisory(client, reporter_headers, monkeypatch):
    issue_id = client.post("/issues", json=sample_issue(), headers=reporter_headers).json()["id"]
    monkeypatch.setattr("devinsight_api.main.predict_issue_category", lambda text: {"category": "Authentication", "confidence": 0.91})
    response = client.post(f"/issues/{issue_id}/classification", headers=reporter_headers)
    assert response.status_code == 200
    assert response.json()["category"] == "Authentication"
    assert response.json()["advisory"] is True


def test_duplicate_suggestions_are_advisory(client, reporter_headers):
    first = client.post("/issues", json=sample_issue(), headers=reporter_headers).json()
    client.post("/issues", json=sample_issue(
        title="Login page fails after valid sign in",
        description="The login page returns an error after the user submits valid credentials.",
    ), headers=reporter_headers)
    response = client.get(f"/issues/{first['id']}/duplicates", params={"threshold": 0.0}, headers=reporter_headers)
    assert response.status_code == 200
    assert len(response.json()["matches"]) == 1
    assert response.json()["advisory"] is True


def test_health_check_verifies_database_connection(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}



def test_issue_statistics_endpoint(client, reporter_headers):
    client.post("/issues", json=sample_issue(), headers=reporter_headers)
    client.post("/issues", json=sample_issue(title="Resolved report", status="Resolved", priority="Low"), headers=reporter_headers)
    stats = client.get("/stats").json()
    assert stats["total"] == 2
    assert stats["by_status"]["Open"] == 1
    assert stats["by_status"]["Resolved"] == 1
    assert stats["by_priority"]["High"] == 1


def test_developer_assignment_and_status_patch_preserve_assignee(client, reporter_headers, developer_headers):
    issue_id = client.post("/issues", json=sample_issue(), headers=reporter_headers).json()["id"]
    developer_id = client.get("/auth/me", headers=developer_headers).json()["id"]
    update = client.put(
        f"/issues/{issue_id}",
        json=sample_issue(assignee_id=developer_id),
        headers=developer_headers,
    )
    assert update.status_code == 200
    assert update.json()["assignee_id"] == developer_id
    status_update = client.patch(
        f"/issues/{issue_id}/status",
        json={"status": "In Progress"},
        headers=developer_headers,
    )
    assert status_update.status_code == 200
    assert status_update.json()["assignee_id"] == developer_id
    assignable = client.get("/users/assignable", headers=developer_headers)
    assert assignable.status_code == 200
    assert any(user["id"] == developer_id for user in assignable.json())


def test_administrator_can_list_and_change_user_roles(client, reporter_headers, admin_headers):
    reporter_id = client.get("/auth/me", headers=reporter_headers).json()["id"]
    assert client.get("/admin/users", headers=reporter_headers).status_code == 403
    users = client.get("/admin/users", headers=admin_headers)
    assert users.status_code == 200
    changed = client.patch(
        f"/admin/users/{reporter_id}/role",
        json={"role": "Developer"},
        headers=admin_headers,
    )
    assert changed.status_code == 200
    assert changed.json()["role"] == "Developer"
