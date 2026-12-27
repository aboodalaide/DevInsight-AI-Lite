

# Software Requirements Specification (SRS)

## Project: DevInsight AI Lite
**Week:** 02 – Requirements and Design  
**Version:** 1.0  
**Developer:** Abdulrhman Younis  
**GitHub:** aboodalaide

---

## 1. Introduction

### 1.1 Purpose
DevInsight AI Lite is an issue-tracking and analysis system designed to help users report, manage, review, and analyze software issues.

This document defines the functional and non-functional requirements that will guide the development of the system.

### 1.2 Project Scope
The system will provide a centralized platform for managing software issues.

Users will be able to:
- Submit new software issues.
- View and search reported issues.
- Update issue status.
- Assign issues to developers.
- Classify issues using machine learning.
- View issue summaries and statistics.

### 1.3 Intended Users

The system has three main user roles:

**Reporter**
- Submit new issues.
- View submitted issues.
- Track issue status.

**Developer**
- View assigned issues.
- Review issue details.
- Update issue status.
- Work on assigned issues.

**Administrator**
- Manage users.
- View all issues.
- Assign issues to developers.
- Manage issue records.

---

## 2. Overall System Description

### 2.1 Product Perspective

DevInsight AI Lite will evolve from the Python-based issue-processing utility developed in Week 1 into a web-based issue-management system.

The planned system consists of:
- Web Interface
- Backend API
- Relational Database
- Machine Learning Component

### 2.2 Operating Environment

The planned system will use:
- Python
- FastAPI
- SQLAlchemy
- SQLite for local development
- HTML, CSS and JavaScript
- Bootstrap
- Scikit-learn for machine learning

### 2.3 User Workflow

1. A user logs into the system.
2. The reporter submits a software issue.
3. The backend validates the submitted information.
4. The issue is stored in the database.
5. An administrator or developer reviews the issue.
6. The issue is assigned to a developer.
7. The developer updates its status.
8. The system displays the updated issue information.

If submitted information is invalid, the system displays an understandable error message and does not save the invalid issue.

---

## 3. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | The system shall allow users to log in securely. | High |
| FR-02 | The system shall support Reporter, Developer and Administrator roles. | High |
| FR-03 | The system shall allow reporters to create new issues. | High |
| FR-04 | The system shall validate issue data before saving. | High |
| FR-05 | The system shall display a list of existing issues. | High |
| FR-06 | The system shall allow users to search and filter issues. | Medium |
| FR-07 | The system shall allow authorized users to update issue status. | High |
| FR-08 | The system shall allow authorized Developers and Administrators to assign issues to Developers. | High |
| FR-09 | The system shall store issue records persistently in a database. | High |
| FR-10 | The system shall allow administrators to manage user accounts. | Medium |
| FR-11 | The system shall classify issue categories using a machine learning model. | Medium |
| FR-12 | The system shall provide issue statistics and summaries. | Medium |
| FR-13 | The system shall suggest potentially duplicate issues using text similarity; suggestions shall not automatically merge or delete records. | Medium |

---

## 4. Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-01 | The system shall provide a response within 2 seconds for 95% of normal requests under a test load of 20 concurrent users. |
| NFR-02 | User passwords shall be stored as secure password hashes, never as plain text. |
| NFR-03 | The system shall enforce role-based access control on protected operations. |
| NFR-04 | The web interface shall support desktop and mobile screen sizes. |
| NFR-05 | The system shall validate input on the server side. |
| NFR-06 | The system shall maintain issue records after application restarts. |
| NFR-07 | The system shall provide understandable error messages. |
| NFR-08 | The project shall include automated tests for important system operations. |
| NFR-09 | If a machine-learning component is unavailable, core issue creation, viewing and status management shall remain available and show a clear message for unavailable suggestions. |

---

## 5. System Constraints

- The backend will be developed using Python and FastAPI.
- SQLAlchemy will be used for database operations.
- SQLite will be used during local development.
- The frontend will use HTML, CSS, JavaScript and Bootstrap.
- Machine learning functionality will use Scikit-learn.
- The project will use free development and deployment tools where possible.

---

## 6. Assumptions and Dependencies

- Users have access to a modern web browser.
- The application requires an internet connection when deployed online.
- Each user has an assigned role.
- The machine learning model and text-similarity component will be developed and integrated in later project phases.
- Category predictions and duplicate matches are advisory; users remain responsible for review.
- The system will initially use fictional or permitted sample issue data.

---

## 7. Future Development

The project will be developed incrementally:

- Week 1: Python Issue-Processing Utility.
- Week 2: Requirements and System Design.
- Week 3: Backend and Database.
- Week 4: Full-Stack Web Application.
- Week 5: Applied Machine Learning.
- Week 6: Integration and additional features.
- Week 7: Automated Testing and Deployment.
- Week 8: Final Capstone Delivery.

---

## 8. Conclusion

This SRS defines the main requirements and expected behavior of DevInsight AI Lite.

It provides a foundation for the database design, system architecture, implementation, testing and future development of the project.
