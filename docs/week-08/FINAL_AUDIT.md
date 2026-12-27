# Week 08 — Final Capstone Audit

## Delivery status

The codebase contains the Week 01–07 implementation and Week 08 audit/demo materials. The GitHub Actions workflow rebuilds the dataset and model, compiles the deployment smoke-test script, runs pytest and uploads the generated model/report artifact.

**Important:** the application has not yet been deployed to Render/Neon. A public HTTPS URL and proof that a record survives a real Render redeploy cannot be claimed until the owner connects the accounts and supplies the private Neon URL in Render environment settings.

## Functional requirement audit

| Requirement | Current implementation | Status | Verification/evidence |
|---|---|---|---|
| FR-01 Secure login | Registration, salted scrypt password hashes, signed expiring bearer tokens | Implemented for prototype | \`tests/test_api.py\`, \`tests/test_security.py\` |
| FR-02 User roles | Reporter, Developer, Administrator; role dependencies | Implemented | Role-denial tests |
| FR-03 Create issues | Authenticated POST /issues; reporter ID set server-side | Implemented | API create tests |
| FR-04 Validate issue data | Pydantic request schemas and DB constraints | Implemented | Invalid payload and FK tests |
| FR-05 List issues | GET /issues and dashboard | Implemented | API and web tests |
| FR-06 Search/filter | Search title/description; status/priority filters | Implemented | Dashboard route tests |
| FR-07 Update status | PATCH status endpoint and dashboard control | Implemented | API status update test |
| FR-08 Assign issues | Developer/Admin assignment field and assignable-user endpoint | Implemented | Assignment test |
| FR-09 Persistent records | SQLAlchemy SQLite locally; Neon PostgreSQL configuration | Partially verified | Local/isolated tests pass; live Neon persistence awaits deployment |
| FR-10 Manage users | Admin list and role-update endpoints; CLI bootstrap | Partially implemented | Admin list/role tests; no delete/deactivate/password-reset UI |
| FR-11 Classify issues | Saved TF-IDF + Logistic Regression model and inference endpoints | Implemented as advisory | ML inference and API tests |
| FR-12 Issue statistics | Dashboard summary cards and GET /stats | Implemented | Statistics endpoint test |
| FR-13 Duplicate suggestions | TF-IDF cosine similarity endpoint and detail-page control | Implemented as advisory | Similarity and API tests |

## Non-functional requirement audit

| Requirement | Status | Notes |
|---|---|---|
| NFR-01 95% of requests under 2 seconds at 20 concurrent users | Not verified | No formal load test has been run. |
| NFR-02 Password hashes, not plaintext | Implemented | Salted scrypt hashes. |
| NFR-03 Role-based access | Implemented for protected writes/admin actions | Issue list/detail reads are public in this training prototype. |
| NFR-04 Desktop/mobile interface | Implemented, visual verification pending | Responsive Bootstrap layout; capture final screenshots from a real browser. |
| NFR-05 Server-side validation | Implemented | Pydantic and database constraints. |
| NFR-06 Persistence after restart | Partially verified | Local SQLite behavior covered; Neon/Render redeploy verification pending. |
| NFR-07 Understandable errors | Implemented | Generic safe database errors and explicit 401/403/404/422 responses. |
| NFR-08 Automated tests | Implemented | GitHub Actions passes the current suite. |
| NFR-09 Core app works if ML is unavailable | Implemented | AI suggestion endpoints return 503; issue CRUD remains separate. |

## ML evaluation

- Dataset: 240 synthetic labeled issue reports; 4 balanced categories.
- Split: 144 train / 48 validation / 48 test; group IDs prevent variants from crossing splits.
- Model: TF-IDF word unigrams/bigrams + Logistic Regression.
- Test accuracy: 0.7708.
- Test macro-F1: 0.7697.
- Majority baseline accuracy: 0.2500.
- Evaluation, confusion matrix and error analysis: \`reports/\`.
- Limitations: small synthetic dataset; model predictions are advisory and not production-grade.

## Test evidence

The current source contains 32 pytest test functions across API, ML, Week 01 processor and security tests. Week 08 GitHub Actions run #37 completed successfully on commit `6b82bea36742c187809dfb9e70781fc57264508c`: dataset/model rebuild, deployment-script compilation, all pytest tests and artifact upload passed. The final release tag is still deferred until live deployment and post-redeployment persistence evidence are available.

## Known limitations and remaining release blockers

1. Create the Neon Free database and Render Free service using \`render.yaml\`.
2. Configure \`DATABASE_URL\` and a persistent \`JWT_SECRET_KEY\` in Render; never commit secrets.
3. Run \`scripts/smoke_test.py\`, save its issue ID, redeploy Render and retrieve the same issue ID.
4. Capture screenshots of the live HTTPS app, \`/health\`, issue creation/retrieval, classification, duplicate suggestions and a denied action.
5. Run a basic response-time/load check if the evaluator expects NFR-01 evidence.
6. Perform a security review before production use. Rate limiting, MFA, password reset, audit logs, CSP/session hardening and fine-grained reporter ownership are not implemented.
7. Invite \`GhostReaperXX\` only when the user asks to proceed; invitation is intentionally deferred.

## Final release decision

Do not create the final release tag or claim the capstone is fully deployed until the Render/Neon workflow has been verified after redeployment. The code and documentation can be merged separately; the final release identifier should point to the exact commit used for screenshots and the live demo.
