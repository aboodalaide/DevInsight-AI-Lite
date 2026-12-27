# Week 04 — Full-Stack Web Application

The browser UI is served by FastAPI using Jinja2 templates and Bootstrap. It uses the same REST API and SQLAlchemy database.

## Features
- Responsive issue dashboard with total/status summary cards.
- Search title and description; filter by status and priority.
- Issue detail page and create/edit forms.
- Developer assignment control for Developers and Administrators.
- Status-only update action that preserves other issue fields.
- Login/registration pages; new accounts receive Reporter role.
- Browser requests use the signed bearer token returned by login.

## Run
From the repository root:

\`\`\`powershell
python -m pip install -r requirements.txt
python -m ml.prepare_dataset
python -m ml.train_model
$env:JWT_SECRET_KEY = "your-long-random-secret"
uvicorn devinsight_api.main:app --app-dir src --reload
\`\`\`

Create the first Administrator with \`python scripts/create_admin.py\`. Open \`http://127.0.0.1:8000/register\`, create a Reporter account, then sign in at \`/login\`.

## Verification workflow
1. Sign in as Reporter and create an issue.
2. Search by title/description and filter by status/priority.
3. Sign in as Developer and assign the issue to a Developer account.
4. Change its status; verify assignment and issue details are preserved.
5. Open the issue and request a category suggestion and duplicate suggestions.
6. Try a protected update as Reporter and verify the API denies it.
7. Test desktop and narrow mobile widths.

Run \`python -m pytest -q\`. The browser client stores its token in sessionStorage; consult Week 06 security notes for limitations.
