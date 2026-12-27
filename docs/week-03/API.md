# DevInsight AI Lite — API and Database Reference

## Stack and data model
FastAPI serves the REST API and web pages. Pydantic validates requests. SQLAlchemy 2.x maps \`User\`, \`Category\`, and \`Issue\`. SQLite is the local default; PostgreSQL/Neon is supported through psycopg 3 using \`DATABASE_URL\`.

## Setup
From the repository root:

\`\`\`powershell
py -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python -m ml.prepare_dataset
python -m ml.train_model
$env:JWT_SECRET_KEY = "your-long-random-secret"
uvicorn devinsight_api.main:app --app-dir src --reload
\`\`\`

Create an administrator interactively with \`python scripts/create_admin.py\`. Open \`/docs\` for Swagger and \`/redoc\` for ReDoc.

## Authentication
- \`POST /auth/register\`: create Reporter account.
- \`POST /auth/login\`: receive a one-hour bearer token.
- \`GET /auth/me\`: retrieve current profile.
- Protected requests use \`Authorization: Bearer <token>\`.

## Endpoints

| Method | Path | Access | Purpose |
|---|---|---|---|
| GET | \`/health\` | Public | Database-aware health check |
| GET | \`/stats\` | Public | Issue totals by status and priority |
| POST | \`/issues\` | Authenticated | Create issue; reporter ID set server-side |
| GET | \`/issues\` | Public | List/filter issues |
| GET | \`/issues/{issue_id}\` | Public | Retrieve issue |
| PUT | \`/issues/{issue_id}\` | Developer/Admin | Update details and assignment |
| PATCH | \`/issues/{issue_id}/status\` | Developer/Admin | Update status only |
| DELETE | \`/issues/{issue_id}\` | Administrator | Delete issue |
| GET | \`/users/assignable\` | Developer/Admin | List Developer accounts |
| GET | \`/admin/users\` | Administrator | List user accounts |
| PATCH | \`/admin/users/{user_id}/role\` | Administrator | Update account role |
| POST | \`/ml/classify\` | Authenticated | Suggest category from text |
| POST | \`/issues/{issue_id}/classification\` | Authenticated | Suggest category for an issue |
| GET | \`/issues/{issue_id}/duplicates\` | Authenticated | Find similar issues |

## Create an issue
Example request:

\`\`\`json
{
  "title": "Login page fails",
  "description": "The login page returns an error after submitting valid credentials.",
  "priority": "High",
  "status": "Open"
}
\`\`\`

The server records the authenticated user as \`reporter_id\`; a client cannot choose another reporter. Developers and Administrators can assign a Developer through \`assignee_id\`.

## Validation and error behavior
- Title: 3–200 characters; description: 1–10,000 characters.
- Priority: \`Low\`, \`Medium\`, \`High\`, \`Critical\`.
- Status: \`Open\`, \`In Progress\`, \`Resolved\`, \`Closed\`.
- Invalid request: 422; missing issue/user: 404; unauthenticated: 401; disallowed role: 403; invalid foreign key: 400.
- Database writes roll back on failure. Responses do not expose SQL details.

## Persistence verification
Create an issue, restart the app with the same \`DATABASE_URL\`, and retrieve the same ID. For deployed Neon persistence, follow the Week 07 guide and repeat the retrieval after a Render redeploy.

## Tests
Run \`python -m pytest -q\`. Tests use isolated in-memory SQLite databases.
