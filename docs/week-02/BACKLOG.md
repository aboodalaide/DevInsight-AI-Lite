# Week 02 — Prioritized Backlog and Traceability

Project: DevInsight AI Lite  
Author: Abdulrhman Younis (@aboodalaide)

Priority meanings: P0 = required core workflow/security; P1 = important supporting behavior; P2 = later enhancement.

## Prioritized backlog

| Priority | Work item | Planned feature | Acceptance evidence |
|---|---|---|---|
| P0 | B-01 Data model and database setup | User, Issue and Category tables; keys and constraints | Create records, inspect foreign keys, restart and retrieve |
| P0 | B-02 Issue CRUD API | Create, list, detail, update and delete endpoints | API tests for success, invalid input and missing IDs |
| P0 | B-03 Authentication and roles | Reporter, Developer and Administrator permissions | Protected route tests; denied action leaves data unchanged |
| P0 | B-04 Issue web workflow | Create, view, edit and status update pages | Browser workflow persists after refresh |
| P1 | B-05 Search and filters | Text search, status and priority filters | Combined filter tests and empty-state check |
| P1 | B-06 Issue category classifier | TF-IDF pipeline and lightweight classifier | Held-out metrics and documented error analysis |
| P1 | B-07 Duplicate suggestions | TF-IDF similarity ranking | Known similar examples return ranked suggestions |
| P1 | B-08 Dashboard summaries | Counts by status, priority and category | Counts match persisted records |
| P1 | B-09 Automated tests and CI | pytest unit/API tests and GitHub Actions | Passing workflow on push and pull request |
| P1 | B-10 Free deployment | Render Free + Neon Free | Public HTTPS, /health and persistence after redeploy |
| P2 | B-11 Final technical documentation | Architecture, API, model, setup and limitations | Fresh-clone setup and final demonstration checklist |

## Requirement-to-feature mapping

| Requirement IDs | Planned feature(s) | Backlog item(s) |
|---|---|---|
| FR-01, FR-02 | Login and role-based access | B-03 |
| FR-03, FR-04 | Issue creation and server validation | B-02, B-04 |
| FR-05 | Issue list and details | B-02, B-04 |
| FR-06 | Search and filters | B-05 |
| FR-07 | Authorized status updates | B-03, B-04 |
| FR-08 | Administrator assignment | B-02, B-03 |
| FR-09 | Persistent relational storage | B-01, B-02 |
| FR-10 | Administrator user management | B-03 |
| FR-11 | ML category prediction | B-06 |
| FR-12 | Issue statistics | B-08 |
| NFR-01 | Response-time measurement | B-09, B-11 |
| NFR-02, NFR-03 | Password hashing and authorization | B-03, B-09 |
| NFR-04, NFR-07 | Responsive UI and clear feedback | B-04, B-09 |
| NFR-05, NFR-06, NFR-08 | Server validation, persistence and automated tests | B-01, B-02, B-09 |

## Delivery sequence
1. Complete the database and CRUD API before building the browser workflow.
2. Add authentication and enforce permissions on the server.
3. Add classification and duplicate suggestions after the issue workflow is stable.
4. Test the integrated application, deploy it and verify persistence.

## GitHub Project board
The backlog above is the source list for the Week 02 planning board. Create or link a GitHub Project board and track each work item through **Todo → In Progress → Done**. Link implementation issues to their acceptance criteria and update status only when evidence exists.

## Scope and evidence
This is a prioritized plan, not a statement that the listed work is complete. Each item must be closed only after its acceptance evidence has been produced.
