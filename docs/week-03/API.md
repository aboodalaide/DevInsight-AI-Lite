# Week 03 — Backend and Database

This delivery adds a FastAPI issue-management API and SQLAlchemy persistence while keeping the Week 01 CLI utility intact.

## Stack and data model

- FastAPI provides HTTP endpoints and interactive OpenAPI documentation.
- Pydantic validates request bodies and query parameters.
- SQLAlchemy 2.x maps `User`, `Category`, and `Issue` to relational tables.
- SQLite is the default local database (`./devinsight.db`). Set `DATABASE_URL` to use another SQLAlchemy-supported relational database.
- SQLite foreign-key enforcement is enabled on each connection.

The schema follows the Week 02 ERD: users can report and be assigned issues; categories can be associated with multiple issues. User/category IDs on an issue are optional, but supplied IDs must exist.

## Setup and run

From the repository root:

Windows PowerShell:

```powershell
py -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
uvicorn devinsight_api.main:app --app-dir src --reload
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn devinsight_api.main:app --app-dir src --reload
```

Tables are created automatically when the API starts. The SQLite file is stored at the project root by default. To select another database, set `DATABASE_URL` before starting the application, for example:

```powershell
$env:DATABASE_URL = "sqlite:///./devinsight-local.db"
```

## Endpoints

| Method | Path | Purpose | Success |
|---|---|---|---|
| GET | `/health` | Health check | 200 |
| POST | `/issues` | Create an issue | 201 |
| GET | `/issues` | List issues; supports `status`, `priority`, `skip`, `limit` | 200 |
| GET | `/issues/{issue_id}` | Retrieve one issue | 200 |
| PUT | `/issues/{issue_id}` | Replace editable issue fields | 200 |
| DELETE | `/issues/{issue_id}` | Delete an issue | 204 |

Open `http://127.0.0.1:8000/docs` for interactive Swagger documentation and `http://127.0.0.1:8000/redoc` for ReDoc.

## Example request

```json
{
  "title": "Login page fails",
  "description": "The login page returns an error after submitting valid credentials.",
  "priority": "High",
  "status": "Open"
}
```

A successful create response includes the generated `id`, submitted fields, optional relationship IDs, and server-generated timestamps. This is an actual response captured from the local API test run (the ID and timestamps will differ on another database):

```json
{
  "id": 1,
  "title": "Login page fails",
  "description": "The login page returns an error after submitting valid credentials.",
  "priority": "High",
  "status": "Open",
  "reporter_id": null,
  "assignee_id": null,
  "category_id": null,
  "created_at": "2026-12-27T18:13:13",
  "updated_at": "2026-12-27T18:13:13"
}
```

An invalid request such as `{"title":"x","description":"bad","priority":"Urgent","status":"Open"}` returns HTTP `422` with a structured validation detail. A request for an unknown ID returns HTTP `404` and `{"detail":"Issue not found."}`.

## Validation and error behavior

- Titles must contain 3–200 characters; descriptions must contain 1–10,000 characters.
- Priority must be `Low`, `Medium`, `High`, or `Critical`.
- Status must be `Open`, `In Progress`, `Resolved`, or `Closed`.
- Invalid request data returns FastAPI/Pydantic `422` responses.
- Missing issue IDs return `404` with `Issue not found.`.
- Invalid foreign-key references return `400`; unexpected database failures return a generic `500` message without exposing SQL details.
- Database transactions are rolled back after failed commits.

## Verify persistence manually

1. Start the API and create an issue using `/docs`.
2. Stop the API process.
3. Start it again using the same `DATABASE_URL`.
4. Retrieve the created ID using `GET /issues/{issue_id}`. The record should still exist.
5. Try an invalid priority, an unknown issue ID, and a non-existent `reporter_id` to verify validation and error responses.

## Run automated tests

```bash
python -m pytest -q
```

Tests use an isolated in-memory SQLite database so they do not modify the local development database.
