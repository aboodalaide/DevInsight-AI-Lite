# Week 08 — Technical Demonstration Script

Target duration: 6–8 minutes. Use the same commit and live deployment for the demo, screenshots and test evidence.

## 1. Project overview (45 seconds)
- Explain that DevInsight AI Lite is an issue tracking and analysis system.
- Show the repository README and architecture diagram.
- Explain the stack: FastAPI, SQLAlchemy, Neon/PostgreSQL deployment target, Jinja2/Bootstrap and scikit-learn.

## 2. Authentication and access control (60 seconds)
- Register/sign in as a Reporter.
- Show the user profile and explain that the reporter ID is set by the server.
- Demonstrate a denied write/update as Reporter (HTTP 403).
- Explain Developer and Administrator roles; show the admin role-management API if asked.

## 3. Issue workflow (90 seconds)
- Create a new issue.
- Search by a title/description keyword.
- Filter by status and priority.
- Open the issue details.
- Sign in as Developer, assign the issue to a Developer and update status.
- Show the dashboard summary counts.

## 4. Machine learning (60 seconds)
- Request a category suggestion for an issue.
- Explain TF-IDF features and Logistic Regression.
- Show that the prediction is advisory and does not silently change the issue.

## 5. Duplicate suggestions (45 seconds)
- Create a second similar issue.
- Open the first issue and request similar-issue suggestions.
- Explain cosine similarity and why the system does not automatically merge records.

## 6. Testing, database and deployment (60 seconds)
- Show the latest passing GitHub Actions run.
- Show the test suite and ML evaluation report.
- Show \`/health\` returning database connected.
- Retrieve an issue after a Render redeploy and prove the same ID still exists.

## 7. Individual contribution and limitations (45 seconds)
- Explain the Week 01–08 work and point to the corresponding source folders/PRs.
- State the ML dataset is synthetic and the test set is small.
- Explain the free-tier cold start and remaining security hardening items.
