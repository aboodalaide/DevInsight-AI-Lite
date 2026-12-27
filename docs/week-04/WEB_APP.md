# Week 04 — Full-Stack Web Application

## What is included

The Week 04 browser application is integrated into the existing Week 03 FastAPI service and SQLAlchemy database. It does not use a separate or disconnected data store.

- Responsive Bootstrap layout with shared Jinja2 base template.
- Issue dashboard with database-backed list, title/description search, status filter and priority filter.
- Issue details page.
- Create and edit forms with browser-side required/minimum/maximum checks and server-side Pydantic validation.
- Status update control on each issue card.
- Success and error feedback based on the HTTP response status.
- Static CSS and JavaScript served by FastAPI.

## Main files

- \`src/devinsight_api/main.py\`: HTML page routes and the REST API.
- \`src/devinsight_api/templates/base.html\`: shared page layout.
- \`src/devinsight_api/templates/issues.html\`: dashboard and search/filter controls.
- \`src/devinsight_api/templates/issue_form.html\`: create/edit form.
- \`src/devinsight_api/templates/issue_detail.html\`: issue detail view.
- \`src/devinsight_api/static/app.css\`: responsive styling.
- \`src/devinsight_api/static/app.js\`: fetch requests and form/status feedback.
- \`tests/test_api.py\`: API and browser page tests.

## Run locally

From the repository root:

\`\`\`powershell
python -m pip install -r requirements.txt
uvicorn devinsight_api.main:app --app-dir src --reload
\`\`\`

Open \`http://127.0.0.1:8000\`. The API documentation remains available at \`http://127.0.0.1:8000/docs\`.

The first application startup creates the SQLite tables. Records are stored in the same database used by the REST API. Restart the application and reload the dashboard to verify persistence.

## Browser workflow to verify

1. Open the dashboard and select **New issue**.
2. Submit a title, description, priority and status. A successful HTTP response redirects to the saved issue detail page.
3. Return to the dashboard and search for a word in the title or description.
4. Apply status and priority filters; reset them to show all records.
5. Open an issue, edit its title or description and save.
6. Change its status from the dashboard and wait for the explicit saved/error message.
7. Refresh the page and verify that the updated data remains.
8. Try a too-short title and an unknown issue URL to check validation and 404 behavior.
9. Repeat the workflow at a narrow mobile viewport.

## Automated verification

Run:

\`\`\`bash
python -m pytest -q
\`\`\`

The API tests use a separate in-memory SQLite database. They also request the dashboard, create form, details/edit pages and static CSS route. Capture screenshots from the running browser for the final submission evidence; no screenshot is claimed by this source file.
