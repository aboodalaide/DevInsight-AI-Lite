# Week 02 — User Stories and Acceptance Criteria

Project: DevInsight AI Lite  
Author: Abdulrhman Younis (@aboodalaide)

These stories translate the requirements in [SRS.md](SRS.md) into observable outcomes. They are design artifacts; acceptance criteria are not claims that the features are already implemented.

## US-01 — Submit an issue
**As a** Reporter, **I want** to submit a software issue, **so that** the team can review it.

Acceptance criteria:
- Given a signed-in Reporter with valid title and description, when the issue is submitted, then it is stored and appears in the issue list.
- Given a missing or invalid required field, when the form is submitted, then the system shows a field-level or clear validation error and stores nothing.
- A newly created issue receives a unique ID and an initial status of Open.

Mapped requirements: FR-01, FR-02, FR-03, FR-04, FR-09, NFR-05, NFR-06, NFR-07.

## US-02 — View, search and filter issues
**As a** Developer, **I want** to find issues by text and status, **so that** I can locate work quickly.

Acceptance criteria:
- The issue list displays issue ID, title, priority, status and category when available.
- Search matches issue titles or descriptions without case sensitivity.
- Status and priority filters can be combined.
- A query with no matches displays a clear empty state.

Mapped requirements: FR-05, FR-06, NFR-04, NFR-07.

## US-03 — Update issue status
**As a** Developer, **I want** to update an assigned issue's status, **so that** progress is visible.

Acceptance criteria:
- An authorized Developer can move an issue between the supported statuses.
- The saved status remains correct after refresh and application restart.
- An unauthorized user receives a denied response and the stored status remains unchanged.

Mapped requirements: FR-01, FR-02, FR-07, FR-09, NFR-03, NFR-06.

## US-04 — Assign an issue
**As an** Administrator, **I want** to assign an issue to a Developer, **so that** ownership is clear.

Acceptance criteria:
- An Administrator can assign an existing issue to an existing Developer account.
- The system rejects assignment to a missing account or a user with a non-Developer role.
- The assignment is visible in the issue details.

Mapped requirements: FR-02, FR-08, FR-09, NFR-03.

## US-05 — Classify an issue
**As a** Developer, **I want** the system to suggest an issue category from its text, **so that** reports can be triaged consistently.

Acceptance criteria:
- The system returns a predicted category for non-empty issue text when a trained model is available.
- The response identifies the prediction as a suggestion, not a guaranteed fact.
- If the model is unavailable or text is empty, issue creation remains usable and a clear message is shown.

Mapped requirements: FR-11, NFR-07, NFR-08.

## US-06 — Review issue statistics
**As an** Administrator, **I want** to see issue counts by status, priority and category, **so that** I can understand the current workload.

Acceptance criteria:
- The summary shows a total count and grouped counts.
- Counts reflect persisted records and update after an issue is created or its status changes.
- An empty database displays zero counts without an error.

Mapped requirements: FR-12, FR-09, NFR-06.

## US-07 — Protect restricted actions
**As an** Administrator, **I want** role-based access to protected actions, **so that** users cannot perform actions outside their responsibilities.

Acceptance criteria:
- Reporter, Developer and Administrator roles are represented explicitly.
- Protected operations check the authenticated user's role on the server.
- A denied action returns an appropriate HTTP 403 response and does not change stored data.

Mapped requirements: FR-01, FR-02, FR-08, FR-10, NFR-02, NFR-03.

## US-08 — Suggest potentially duplicate reports
**As a** Reporter or Developer, **I want** to see similar existing reports, **so that** duplicate issue records can be avoided.

Acceptance criteria:
- When issue text is submitted, the system can return a ranked list of similar existing issues when the similarity component is available.
- Each suggestion includes the existing issue ID, title and similarity score.
- Suggestions are advisory; the system does not silently merge or delete reports.

Mapped requirements: FR-03, FR-06, FR-11, NFR-08. Final-capstone extension: duplicate suggestions.

## Scope note
Authentication, role enforcement and all ML features must be implemented and tested in later phases. This document records intended behavior only.
