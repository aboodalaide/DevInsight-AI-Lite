# DevInsight AI Lite

**Issue Tracking and Analysis — Field Training Project 2026/2027**

DevInsight AI Lite is a small issue-management application that grew from a Python command-line utility into a FastAPI web application with relational persistence, role-based access, issue-category suggestions and duplicate detection.

## Features

- Create, list, search, filter, update and delete issue records.
- Responsive browser dashboard with issue statistics.
- Reporter, Developer and Administrator roles.
- Password hashing and short-lived signed bearer tokens.
- SQLAlchemy persistence with SQLite locally and PostgreSQL/Neon support.
- TF-IDF + Logistic Regression issue-category suggestions.
- TF-IDF cosine-similarity duplicate suggestions.
- API validation, safe error responses, database health check and automated tests.

AI predictions and duplicate matches are advisory. The application does not automatically overwrite categories or merge/delete similar issues.

## Quick start — Windows PowerShell

Run from the repository root:

\`\`\`powershell
py -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python -m ml.prepare_dataset
python -m ml.train_model
$env:JWT_SECRET_KEY = "replace-with-a-long-random-secret"
uvicorn devinsight_api.main:app --app-dir src --reload
\`\`\`

Create the first Administrator account in a second terminal:

\`\`\`powershell
python scripts/create_admin.py
\`\`\`

Then open:

- Web application: \`http://127.0.0.1:8000\`
- Register Reporter: \`http://127.0.0.1:8000/register\`
- Sign in: \`http://127.0.0.1:8000/login\`
- Swagger API docs: \`http://127.0.0.1:8000/docs\`
- Health check: \`http://127.0.0.1:8000/health\`

The default database is SQLite at \`./devinsight.db\`. Set \`DATABASE_URL\` before startup to use PostgreSQL. The app normalizes standard Neon \`postgresql://\` URLs to psycopg 3.

## Run tests

\`\`\`powershell
python -m pytest -q
\`\`\`

GitHub Actions regenerates the synthetic dataset, trains the model, compiles the deployment smoke-test script, runs pytest and uploads the generated model/evaluation artifacts.

## Machine-learning workflow

- Dataset: \`data/issues_labeled.csv\` (240 synthetic records, four balanced classes).
- Rebuild data: \`python -m ml.prepare_dataset\`.
- Train/tune/evaluate: \`python -m ml.train_model\`.
- Predict from command line: \`python -m ml.predict "The database connection times out while saving a record"\`.
- Evaluation: \`reports/evaluation.json\`, \`reports/confusion_matrix.csv\`, \`reports/error_analysis.csv\`.

Held-out test accuracy is 0.7708 and macro-F1 is 0.7697, compared with 0.2500 accuracy for the majority-class baseline. This is a small synthetic training dataset, not a production benchmark.

## Project structure

\`\`\`text
DevInsight-AI-Lite/
├── src/
│   ├── devinsight_api/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   ├── templates/
│   │   └── static/
│   ├── main.py
│   ├── issue.py
│   ├── processor.py
│   ├── storage.py
│   └── validator.py
├── ml/
│   ├── prepare_dataset.py
│   ├── train_model.py
│   ├── inference.py
│   ├── predict.py
│   └── similarity.py
├── data/
├── sample-data/
├── reports/
├── tests/
├── docs/
├── scripts/
├── render.yaml
├── requirements.txt
└── README.md
\`\`\`

## Weekly deliverables

| Week | Deliverable | Evidence |
|---|---|---|
| 01 | Python Foundations | CLI utility, JSON data, validation, search/sort/summary and tests |
| 02 | Requirements and Design | [SRS](docs/week-02/SRS.md), [User Stories](docs/week-02/USER_STORIES.md), [Diagrams](docs/week-02/DIAGRAMS.md), [Backlog](docs/week-02/BACKLOG.md) |
| 03 | Backend and Database | [API and database guide](docs/week-03/API.md), SQLAlchemy models and CRUD API |
| 04 | Full-Stack Web Application | [Web application guide](docs/week-04/WEB_APP.md), responsive pages and forms |
| 05 | Applied Machine Learning | [ML documentation](docs/week-05/ML.md), dataset, model, metrics and error analysis |
| 06 | Integration and Secure Development | [Integration/security guide](docs/week-06/INTEGRATION.md), inference, similarity and roles |
| 07 | Testing and Free Deployment | [Render/Neon guide](docs/week-07/DEPLOYMENT.md), CI, health check and smoke test |
| 08 | Final Capstone | [Final audit](docs/week-08/FINAL_AUDIT.md), [Demo script](docs/week-08/DEMO_SCRIPT.md), [Contribution record](docs/week-08/CONTRIBUTIONS.md) |

## Deployment status

The repository includes a Render Free blueprint and Neon PostgreSQL setup instructions. A live Render/Neon deployment has **not** yet been created, so no public HTTPS URL or post-redeployment persistence evidence is claimed. Follow [docs/week-07/DEPLOYMENT.md](docs/week-07/DEPLOYMENT.md) to connect your own accounts and verify persistence.

## Known limitations

- The ML dataset is synthetic and small; predictions require human review.
- Login rate limiting, MFA, password reset, audit logging, CSP/session hardening and fine-grained reporter ownership are not implemented.
- The browser prototype stores bearer tokens in sessionStorage; protect against XSS and use HTTPS.
- Formal load testing for the two-second/20-user SRS target has not been performed.
- User deletion/deactivation and advanced account administration are not included.
- Final live deployment screenshots and redeployment evidence are pending.

## Student information

- Student: Abdulrhman Younis
- GitHub: [@aboodalaide](https://github.com/aboodalaide)
- Repository: [aboodalaide/DevInsight-AI-Lite](https://github.com/aboodalaide/DevInsight-AI-Lite)

Instructor collaborator invitation for \`GhostReaperXX\` is intentionally deferred and has not been sent.
