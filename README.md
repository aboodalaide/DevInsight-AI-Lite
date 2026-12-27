# DevInsight AI Lite
## Issue Tracking and Analysis — Field Training Project

DevInsight AI Lite is an evolving issue-management project. It began as a Python command-line issue processor (Week 01), gained requirements and system design (Week 02), a persistent FastAPI/SQLAlchemy backend (Week 03), and a connected responsive browser interface (Week 04).

## Features

- Load issue records from a JSON file.
- Validate required fields, IDs, titles, priorities, and statuses.
- Reject duplicate issue IDs.
- Search by issue ID or title keyword.
- Sort by priority, ID, title, or status.
- Display counts by priority and status.
- Add issues and save the updated records to JSON.
- Handle invalid input and file errors.
- Unit tests using Python's built-in `unittest` framework.

## Requirements

- Python 3.10 or newer.
- Install the backend and web dependencies from `requirements.txt` for Weeks 03–04.
- The original Week 01 CLI utility continues to use the Python standard library.

## Project structure

```text
DevInsight-AI-Lite/
├── src/
│   ├── main.py
│   ├── issue.py
│   ├── validator.py
│   ├── processor.py
│   └── storage.py
├── sample-data/
│   ├── issues.json
│   └── invalid_issues.json
├── tests/
│   └── test_processor.py
├── docs/
│   └── SAMPLE_OUTPUT.md
├── requirements.txt
└── README.md
```

## Setup

Open a terminal in the project folder.

### 1. Create a virtual environment

Windows:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

## Run

From the project root:

```bash
python src/main.py
```

The Week 01 command-line utility loads `sample-data/issues.json` automatically and displays an interactive menu.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Issue data rules

Every issue must contain:

| Field | Rule |
|---|---|
| `id` | Unique positive integer |
| `title` | Non-empty string |
| `priority` | `Low`, `Medium`, `High`, or `Critical` |
| `status` | `Open`, `In Progress`, `Resolved`, or `Closed` |

The supplied records are fictional and are only for demonstration.

## Data structures used

- **List:** keeps the issue records in display order.
- **Dictionary:** indexes issues by ID for fast lookup.
- **Set:** tracks IDs and detects duplicates.
- **Class:** `Issue` represents one issue; `IssueProcessor` handles processing operations.

## Exception handling

The utility handles invalid menu input, invalid issue records, duplicate IDs, missing files, and malformed JSON. Validation failures are reported with readable messages instead of terminating the application unexpectedly.

## Big-O complexity

**Title search: O(n)**

The `search_by_title()` operation checks each issue title once. If there are `n` issues, the number of comparisons grows linearly with the number of records. Therefore, its time complexity is **O(n)**. It uses **O(k)** additional space for the result list, where `k` is the number of matching issues.

For comparison, ID lookup through the dictionary index (`search_by_id()`) is **O(1) average time**.

## Sample input/output and boundary cases

See [`docs/SAMPLE_OUTPUT.md`](docs/SAMPLE_OUTPUT.md). The examples cover normal records, an empty list, a missing title, a repeated ID, and an invalid priority.

## GitHub submission checklist

Before submitting:

1. Add the student name(s) and GitHub username(s) below.
2. Commit and push the project files.
3. Add the instructor account `GhostReaperXX` under repository **Settings → Collaborators**.
4. Share the repository URL and the commit or release identifying Week 01.
5. Do not upload `.venv`, credentials, private data, or local editor settings.

### Student information

- Student name(s): Abdulrhman Younis
- GitHub username(s): `aboodalaide`
- Week: `01 — Python Foundations`


## Weekly deliverables

This repository contains one evolving project. Each week has its own evidence and documentation; the final application integrates the implemented phases.

| Week | Deliverable | Evidence |
|---|---|---|
| 01 | Python Foundations | Source utility, sample JSON data, tests and Big-O explanation |
| 02 | Requirements and Design | [SRS](docs/week-02/SRS.md), [User Stories and Acceptance Criteria](docs/week-02/USER_STORIES.md), [System Diagrams](docs/week-02/DIAGRAMS.md), [Prioritized Backlog and Traceability](docs/week-02/BACKLOG.md) |
| 03 | Backend and Database | [FastAPI + SQLAlchemy API](docs/week-03/API.md), relational models, CRUD endpoints and API tests |
| 04 | Full-Stack Web Application | [Responsive browser interface](docs/week-04/WEB_APP.md), Jinja2 templates, Bootstrap layout, connected CRUD forms, search and status updates |
| 05 | Applied Machine Learning | [Dataset, TF-IDF model and evaluation](docs/week-05/ML.md), reproducible scripts, held-out metrics and error analysis |
| 06 | Intelligent Systems Integration and Secure Development | [Week 06 integration notes](docs/week-06/INTEGRATION.md), model inference, TF-IDF cosine-similarity suggestions and role-based authentication |
| 07 | Testing and Free Deployment | [Render + Neon deployment guide](docs/week-07/DEPLOYMENT.md), PostgreSQL driver, database health check and CI tests |
| 08 | Final Capstone Delivery | Pending final integration and demonstration |

### Week 02 planning note

The Week 02 documents describe intended behavior and design. They do not claim that later-week features are already implemented. The backlog maps requirements to planned work and acceptance evidence.

### Submission evidence

For each weekly delivery, share the repository URL and the commit or release that identifies the work. Keep credentials, private data and virtual-environment folders out of the repository. Instructor access should be granted to `GhostReaperXX` under **Settings → Collaborators**.


## Week 03 — Backend and Database

The Week 03 backend is implemented in `src/devinsight_api/`. It provides persistent issue CRUD endpoints using FastAPI, Pydantic, SQLAlchemy and SQLite. See [Week 03 API documentation](docs/week-03/API.md) for setup, endpoint details, request examples, validation behavior and database instructions.

Run the API from the repository root after installing `requirements.txt`:

```powershell
uvicorn devinsight_api.main:app --app-dir src --reload
```

Run the API tests with `python -m pytest -q`. The Week 01 command-line utility remains available through `python src/main.py`.


## Week 04 — Full-Stack Web Application

The browser interface is served by FastAPI using Jinja2 templates and Bootstrap. It supports issue listing, details, create/edit forms, title/description search, status/priority filters and status updates. Browser actions use the same REST endpoints and persistent SQLAlchemy database documented in Week 03. See [Week 04 web application notes](docs/week-04/WEB_APP.md).

Start the application from the repository root:

```powershell
python -m pip install -r requirements.txt
uvicorn devinsight_api.main:app --app-dir src --reload
```

Open `http://127.0.0.1:8000` for the web interface or `http://127.0.0.1:8000/docs` for API documentation.


## Week 05 — Applied Machine Learning

A synthetic, labeled issue dataset and reproducible TF-IDF + Logistic Regression classifier are included. Training selects regularization using validation macro-F1, evaluates against a majority-class baseline on a group-held-out test split, and writes a joblib model plus evaluation/error reports. See [Week 05 ML documentation](docs/week-05/ML.md). Run `python -m ml.prepare_dataset` then `python -m ml.train_model` to reproduce the artifacts.


## Week 06 — Intelligent Systems Integration and Secure Development

Week 06 follows the project roadmap because a separate Week 06 task PDF was not present in the supplied files. It connects the saved classifier to FastAPI, adds TF-IDF cosine-similarity duplicate suggestions, and introduces password hashing, signed short-lived bearer tokens and role-based write permissions. See [Week 06 integration and security notes](docs/week-06/INTEGRATION.md).


## Week 07 — Testing and Free Deployment

The app is prepared for Render Free with Neon PostgreSQL persistence. The deployment blueprint and setup/verification instructions are in [Week 07 deployment guide](docs/week-07/DEPLOYMENT.md). A public live URL and post-redeployment persistence evidence still require connecting your Render and Neon accounts and configuring their environment variables.
