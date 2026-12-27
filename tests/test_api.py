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
from devinsight_api import models  # noqa: F401


@pytest.fixture
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _record):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app)
    yield test_client
    test_client.close()
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def sample_issue(**overrides):
    data = {
        "title": "Login page fails",
        "description": "The login page returns an error after submitting valid credentials.",
        "priority": "High",
        "status": "Open",
    }
    data.update(overrides)
    return data


def test_create_and_read_issue(client):
    created = client.post("/issues", json=sample_issue())
    assert created.status_code == 201
    issue_id = created.json()["id"]
    assert client.get(f"/issues/{issue_id}").json()["title"] == "Login page fails"


def test_list_filter_and_pagination(client):
    client.post("/issues", json=sample_issue())
    client.post("/issues", json=sample_issue(title="Slow dashboard", status="Resolved", priority="Low"))
    response = client.get("/issues", params={"status": "Resolved", "limit": 1})
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Slow dashboard"


def test_update_issue(client):
    issue_id = client.post("/issues", json=sample_issue()).json()["id"]
    updated = client.put(f"/issues/{issue_id}", json=sample_issue(status="In Progress"))
    assert updated.status_code == 200
    assert updated.json()["status"] == "In Progress"


def test_delete_issue(client):
    issue_id = client.post("/issues", json=sample_issue()).json()["id"]
    assert client.delete(f"/issues/{issue_id}").status_code == 204
    assert client.get(f"/issues/{issue_id}").status_code == 404


def test_invalid_payload_is_rejected(client):
    response = client.post("/issues", json=sample_issue(title="x", priority="Urgent"))
    assert response.status_code == 422


def test_unknown_id_returns_404(client):
    assert client.get("/issues/9999").status_code == 404
    assert client.put("/issues/9999", json=sample_issue()).status_code == 404
    assert client.delete("/issues/9999").status_code == 404


def test_invalid_foreign_key_returns_safe_error(client):
    response = client.post("/issues", json=sample_issue(reporter_id=98765))
    assert response.status_code == 400
    assert "does not exist" in response.json()["detail"]


def test_web_pages_and_static_assets(client):
    assert client.get("/").status_code == 200
    assert "Issue tracker" in client.get("/").text
    assert client.get("/issues/new").status_code == 200
    assert client.get("/static/app.css").status_code == 200


def test_web_search_and_detail_edit_pages(client):
    issue_id = client.post("/issues", json=sample_issue()).json()["id"]
    result = client.get("/", params={"q": "Login page", "status": "Open"})
    assert result.status_code == 200
    assert "Login page fails" in result.text
    assert client.get(f"/issues/{issue_id}/view").status_code == 200
    assert client.get(f"/issues/{issue_id}/edit").status_code == 200
    assert client.get("/issues/9876/view").status_code == 404
