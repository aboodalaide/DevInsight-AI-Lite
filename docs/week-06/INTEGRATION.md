# Week 06 — Intelligent Systems Integration and Secure Development

A separate Week 06 task PDF was not included in the supplied task files. This implementation follows the Week 06 section of the official project roadmap: model persistence/inference through FastAPI, TF-IDF cosine similarity for duplicate detection, model predictions connected to application workflows, validation, authentication fundamentals, access control, safe errors, environment variables and privacy.

## AI integration

### Category inference
- `ml/inference.py` loads the fitted Week 05 joblib pipeline and returns a category plus confidence.
- `POST /ml/classify` predicts from supplied issue text.
- `POST /issues/{issue_id}/classification` predicts from an existing issue.
- Predictions are returned as advisory suggestions; the API does not silently overwrite a category or modify the issue record.
- If the model artifact is missing, the API returns a safe `503` response rather than exposing a filesystem path.

Generate the model before running the application:

```powershell
python -m ml.prepare_dataset
python -m ml.train_model
```

The generated model is stored at `models/issue_category_pipeline.joblib` and is excluded from Git. The Week 05 GitHub Actions workflow also creates it and uploads it as a build artifact.

### Duplicate suggestions
- `ml/similarity.py` builds a TF-IDF representation of issue title + description text.
- Cosine similarity ranks existing issue records against the selected issue.
- `GET /issues/{issue_id}/duplicates` returns the highest-scoring matches.
- The threshold and result count are bounded query parameters.
- Similarity results are advisory only. No issue is merged, deleted or modified.

## Authentication and authorization

- `POST /auth/register` creates a Reporter account only. Users cannot self-assign Developer or Administrator roles.
- `POST /auth/login` returns a short-lived signed bearer token.
- Passwords are stored using salted scrypt hashes; plaintext passwords are never stored.
- Tokens are HMAC-SHA256 signed and expire after one hour.
- `GET /auth/me` returns the authenticated account profile.
- `scripts/create_admin.py` interactively creates or promotes an administrator account.

### Role policy

| Action | Reporter | Developer | Administrator |
|---|---:|---:|---:|
| View issue list/details | Yes | Yes | Yes |
| Create an issue | Yes | Yes | Yes |
| Update issue details/status | No | Yes | Yes |
| Delete an issue | No | No | Yes |
| Request category/duplicate suggestions | Yes | Yes | Yes |

Issue creation records the authenticated account as the reporter. A Reporter cannot set an assignee or category directly.

## Setup and secure configuration

Install dependencies and create the ML artifact as shown above. Create the first administrator:

```powershell
python scripts/create_admin.py
```

Set a persistent signing secret before starting the application. Generate one with Python:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
$env:JWT_SECRET_KEY = "paste-the-generated-value-here"
uvicorn devinsight_api.main:app --app-dir src --reload
```

Use the same secret in the deployment platform's environment settings. Do not commit the secret, passwords, tokens, database URLs or local database files. If `JWT_SECRET_KEY` is not set, a process-local random secret is generated; tokens will become invalid after an application restart.

Open `http://127.0.0.1:8000/login` to sign in or `/register` to create a Reporter account. Browser requests send the bearer token in the Authorization header. The current lightweight browser client stores the token in sessionStorage; this is not a substitute for a hardened production session design and requires strong XSS protections and HTTPS. Administrator endpoints can list accounts and change roles; developer assignment is available through the issue form. The dashboard also provides aggregate issue counts.

## Security controls and limitations

Implemented:
- Server-side Pydantic validation and bounded query parameters.
- Salted password hashing and constant-time password/token comparisons.
- Signed, expiring bearer tokens.
- Role-based authorization for create/update/delete operations.
- Server-assigned reporter identity; no client-supplied reporter impersonation.
- Generic authentication errors and safe database error messages.
- Secrets read from environment variables; no secrets are committed.
- Advisory ML responses; no automatic classification write or duplicate merge.

Not yet implemented:
- Login rate limiting, account lockout, password reset, MFA and audit logging.
- Full production session hardening/CSP and a formal security review.
- Fine-grained ownership rules for reporters.
- Database migration tooling; Week 03 currently creates tables from SQLAlchemy metadata.

These limitations should be addressed before production use. The current app is a training prototype.

## Tests

The Week 06 test suite covers registration/login, password hashing, token integrity, unauthorized requests, role-denied operations, API CRUD, classification suggestions and duplicate suggestions. Run:

```powershell
python -m pytest -q
```

GitHub Actions rebuilds the Week 05 model before running the full suite.
