# Week 07 — Automated Testing and Free Deployment

## What is prepared

- pytest API/security/ML tests run in GitHub Actions on pushes and pull requests.
- The CI job regenerates the synthetic dataset, trains the model, runs the test suite and uploads the model/evaluation artifact.
- \`render.yaml\` defines a Render Free web service.
- SQLAlchemy accepts Neon PostgreSQL connection URLs using psycopg 3 and enables connection pre-ping.
- \`/health\` executes \`SELECT 1\` and returns a non-success response if the database is unavailable.
- Application startup and database failures are logged without returning internal connection details to users.

## Services required

The task specifies Render Free for the web service and Neon Free for persistent PostgreSQL. Create the services using your own accounts; this repository does not contain or require account credentials.

### 1. Create the Neon database

1. Create a project in Neon using the free option.
2. Create or select a database and open its connection details.
3. Copy the pooled or direct connection string with SSL enabled (Neon commonly supplies \`sslmode=require\`).
4. Keep the connection string private. Do not paste it into source files, README or chat.

The database URL may begin with \`postgresql://\`; the application normalizes it to the psycopg 3 SQLAlchemy driver automatically.

### 2. Create the Render service

1. Sign in to Render and connect the GitHub repository \`aboodalaide/DevInsight-AI-Lite\`.
2. Choose **New → Blueprint** and select this repository, or create a Python Web Service using the commands below.
3. Select the Free instance type.
4. Use the \`render.yaml\` blueprint settings:
   - Build: \`python -m pip install -r requirements.txt && python -m ml.prepare_dataset && python -m ml.train_model\`
   - Start: \`uvicorn devinsight_api.main:app --app-dir src --host 0.0.0.0 --port $PORT\`
   - Health check path: \`/health\`
5. In the Render environment settings, set \`DATABASE_URL\` to the Neon connection string.
6. Set \`JWT_SECRET_KEY\` to a long random value. The blueprint can generate a value automatically; keep it stable across deployments so existing tokens remain valid until expiry.
7. Keep \`LOG_LEVEL=INFO\`. Never commit secrets or expose them in build logs.

The model is trained during the Render build, so the ignored \`models/*.joblib\` file is recreated on each deployment. Issue records remain in Neon, not the temporary Render filesystem.

## Local production-like check

Use a Neon connection string only in your local environment (not in source control):

\`\`\`powershell
$env:DATABASE_URL = "postgresql://USER:PASSWORD@HOST/DB?sslmode=require"
$env:JWT_SECRET_KEY = "your-long-random-secret"
python -m pip install -r requirements.txt
python -m ml.prepare_dataset
python -m ml.train_model
uvicorn devinsight_api.main:app --app-dir src --host 127.0.0.1 --port 8000
\`\`\`

## Verify the deployed workflow

After Render finishes deploying, use the public HTTPS URL. The repository includes a standard-library smoke test that checks the health endpoint, registers a temporary Reporter account, creates an issue and retrieves it:

```powershell
$env:BASE_URL = "https://YOUR-RENDER-SERVICE.onrender.com"
$env:SMOKE_TEST_PASSWORD = "a-temporary-password-of-12-or-more-characters"
python scripts/smoke_test.py
```

The script creates a test user and issue in the persistent database; keep the generated issue ID for the post-redeployment check. Do not reuse a real account password.

After the smoke test, use the public HTTPS URL:

1. Open \`https://YOUR-RENDER-SERVICE.onrender.com/health\`. Expected JSON: \`{"status":"ok","database":"connected"}\`.
2. Open \`/register\`, create a Reporter account with a strong password, then sign in at \`/login\`.
3. Create a new issue. Confirm the API returns a record ID.
4. Open the issue detail page, request a category suggestion and similar-issue suggestions.
5. Retrieve the issue through \`GET /issues/{id}\` in \`/docs\`.
6. Save the issue ID. Trigger a new deployment or wait for a redeploy, then retrieve the same ID again. The record must still exist.
7. Check Render logs for startup, database and application errors. Do not share logs containing credentials or tokens.
8. Repeat the health check and persistence check from another device or network if possible.

## Evidence to save for submission

- Link to the successful GitHub Actions run.
- Screenshot of Render service showing the deployed HTTPS URL and successful deploy.
- Screenshot or response capture of \`/health\`.
- Screenshot of a created issue and its retrieval after redeployment (show the same issue ID).
- Relevant Render logs with secrets and personal data removed.
- Repository URL and commit SHA for the Week 07 delivery.

## Free-tier behavior and limitations

Render Free services may sleep when idle and can have a cold start on the next request. The application data is kept in Neon because the Render service filesystem is not persistent across deploys. Free-tier quotas and availability are controlled by the providers and can change; check the current Render and Neon account dashboards before deployment.

## What is not claimed yet

The Render/Neon service has not been created or deployed from this repository, because it requires your account access and private Neon connection string. Therefore there is no live HTTPS URL or post-redeployment persistence evidence yet. The repository contains deployment configuration and a reproducible verification procedure; those live evidence items must be captured after you connect the services.
