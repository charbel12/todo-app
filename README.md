# Task Tracker

A Kanban-style task tracker built with **FastAPI**, **Pydantic v2**, and **vanilla HTML/CSS/JS**. Tasks are stored in memory (no database, no authentication).

The app supports drag-and-drop between columns, create/edit modals, status transition rules, and two mid-course features: **due dates with overdue filtering** and **tags / labels**.

---

## Features

### Core (Modules 1–3)

| Feature | Description |
|---------|-------------|
| Kanban board | Three columns: **To Do**, **In Progress**, **Done** |
| Drag and drop | Move tasks between columns; invalid moves are rejected by the API |
| Create / edit tasks | Title, description, priority, assignee |
| Status rules | ToDo → InProgress → Done; Done can reopen to InProgress |
| Filters | Filter tasks by `status` and `priority` |
| Health check | `GET /health` returns status and timestamp |
| Tests | 42+ pytest tests plus 9 model verification checks |

### Mid-course Feature 1: Due dates + overdue filter

| Item | Behavior |
|------|----------|
| Due date field | Optional `YYYY-MM-DD` on create and update |
| Overdue detection | `is_overdue` is computed when `due_date < today` and status is not `Done` |
| Overdue filter | `GET /tasks?overdue=true` returns only overdue tasks |
| Create validation | **Past due dates are rejected on create** (`422`) — you cannot create a task that is already overdue |
| Update behavior | Past due dates are allowed on **PATCH** (a task can become overdue after creation or when a deadline passes) |
| Frontend | Due date in modal, due date + **Overdue** pill on cards, **Overdue only** checkbox filter |

### Mid-course Feature 2: Tags / labels

| Item | Behavior |
|------|----------|
| Tags on tasks | Optional list of strings on create and update |
| Validation | Trimmed, non-empty, de-duplicated (case-insensitive), max 10 tags, max 30 chars each |
| Tag filter | `GET /tasks?tag=urgent` (case-insensitive) |
| Tag endpoint | `PATCH /tasks/{id}/tags` replaces the full tag list without changing other fields |
| Frontend | Comma-separated tags in modal, tag chips on cards, tag filter bar |

---

## Project structure

```
backend/
  app/
    main.py            # FastAPI app and routes
    models.py          # Pydantic models
    storage.py         # In-memory store
    business_rules.py  # Status transition rules
    due_dates.py       # Overdue logic and create validation
    tags_util.py       # Tag normalization
  tests/
    verify_a.py        # Course model checks (9)
    test_tasks.py      # Baseline API tests
    test_due_dates.py  # Due date feature tests
    test_tags.py       # Tag feature tests
  main.py              # Optional entry point
  requirements.txt
frontend/
  index.html
  app.js
  styles.css
docs/
docs/midcourse/
```

---

## Prerequisites

- Python 3.11+ (3.14 tested)
- A terminal (PowerShell or bash)

---

## Setup

From the **repository root**:

```powershell
cd backend
python -m venv .venv
```

Activate the virtual environment:

**Windows (PowerShell):**
```powershell
.\.venv\Scripts\activate
```

**macOS / Linux:**
```bash
source .venv/bin/activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Copy environment file (optional):

```powershell
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

---

## Run the backend

Choose **one** of these options from the `backend` folder (with the virtual environment activated).

**Option A — uvicorn (recommended):**
```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Option B — entry script from `backend`:**
```powershell
python main.py
```

**Option C — run app module directly:**
```powershell
python app/main.py
```

API base URL: `http://127.0.0.1:8000`

Quick check:
```powershell
curl http://127.0.0.1:8000/health
```

> If `localhost:8000` returns a different app, use `127.0.0.1:8000` consistently (frontend is configured this way).

---

## Run the frontend

Open a **second terminal** from the **repository root**:

```powershell
python -m http.server 5174
```

Open in your browser:

```
http://localhost:5174/frontend/
```

Make sure the backend is running before using the UI.

---

## Run tests

From the `backend` folder with the virtual environment activated:

```powershell
python -m tests.verify_a
pytest tests/ -v
```

See **[docs/testing.md](docs/testing.md)** for per-suite commands, feature test breakdown, and break-test steps.

Expected results:

| Suite | Count | Purpose |
|-------|-------|---------|
| `verify_a.py` | 9 | Pydantic model validation (course script) |
| `test_tasks.py` | 23 | CRUD, transitions, title-only create |
| `test_due_dates.py` | 11 | Due date feature tests |
| `test_tags.py` | 8 | Tag feature tests |
| **Total** | **42 pytest** + **9 verify** | All should pass |

---

## Run with Docker

From the **repository root** (Docker must be installed):

```bash
docker build -t task-tracker .
docker run --rm -p 8000:8000 task-tracker
```

In another terminal:

```bash
curl http://localhost:8000/health
```

Expected: HTTP `200` with `{"status":"ok","timestamp":"..."}`.

The image runs as non-root user `appuser` and does not copy `.env` or secrets (see `.dockerignore`).

---

## Validation rules

### Task create (`POST /tasks`)

| Field | Rule |
|-------|------|
| `title` | Required, non-blank, max 200 characters |
| `description` | Optional, max 1000 characters (default `""`) |
| `priority` | Optional (`Low`, `Medium`, or `High`; default `Medium`) |
| `assignee` | Optional, max 120 characters |
| `due_date` | Optional `YYYY-MM-DD`; if provided, must not be in the past |
| `tags` | Optional list; when provided: max 10 tags, max 30 chars each, no blank tags |
| Extra fields | Rejected (`422`) |

### Task update (`PATCH /tasks/{id}`)

| Field | Rule |
|-------|------|
| `title` | If sent, non-blank, max 200 characters |
| `description` | If sent, non-blank |
| `assignee` | If sent, non-blank |
| `due_date` | If sent, past dates allowed (task can become overdue) |
| `tags` | If sent, valid tag list (empty allowed to clear) |
| `status` | Must follow transition rules (see below) |

### Status transitions

| Transition | Allowed? |
|------------|----------|
| ToDo → InProgress | Yes |
| InProgress → Done | Yes |
| Done → InProgress | Yes (reopen) |
| ToDo → Done | No (`422`) |
| Done → ToDo | No (`422`) |
| Same → same | No (`422`) |

### Overdue logic

- A task is **overdue** when: `due_date < today` **and** `status != Done`
- Creating a task with a past `due_date` returns **422** (when a date is provided)
- A task created with a future due date can become overdue later (time passes) or via `PATCH`

---

## API reference

| Method | Path | Success | Notes |
|--------|------|---------|-------|
| GET | `/health` | 200 | `{"status":"ok","timestamp":"..."}` |
| GET | `/tasks` | 200 | Query: `status`, `priority`, `overdue`, `tag` |
| POST | `/tasks` | 201 | Create task |
| GET | `/tasks/{id}` | 200 / 404 | |
| PATCH | `/tasks/{id}` | 200 / 404 / 422 | Partial update |
| PATCH | `/tasks/{id}/tags` | 200 / 404 / 422 | Replace tag list |
| DELETE | `/tasks/{id}` | 204 / 404 | Empty body on success |

### Example requests

Create a task:
```powershell
curl -X POST http://127.0.0.1:8000/tasks `
  -H "Content-Type: application/json" `
  -d "{\"title\":\"Write report\",\"priority\":\"High\",\"tags\":[\"urgent\"],\"due_date\":\"2026-12-31\"}"
```

Reject overdue create (past date):
```powershell
curl -X POST http://127.0.0.1:8000/tasks `
  -H "Content-Type: application/json" `
  -d "{\"title\":\"Late task\",\"due_date\":\"2020-01-01\"}"
```
Expected: `422`

Filter overdue tasks:
```powershell
curl "http://127.0.0.1:8000/tasks?overdue=true"
```

Filter by tag:
```powershell
curl "http://127.0.0.1:8000/tasks?tag=urgent"
```

---

## Documentation

| Document | Contents |
|----------|----------|
| [Testing guide](docs/testing.md) | How to run all tests, including feature suites |
| [Module 1 skeleton](docs/module1-skeleton.md) | Project scope |
| [User stories](docs/midcourse/user-stories.md) | Mid-course acceptance criteria |
| [Mini ADR](docs/midcourse/mini-adr.md) | Feature design decisions |
| [Prompt log](docs/midcourse/prompt-log.md) | AI workflow evidence |
| [Verification](docs/midcourse/verification.md) | Test and manual check results |
| [Reflection](docs/midcourse/reflection.md) | Mid-course reflection |
| [Release evidence](docs/release-evidence.md) | Final project baseline, CI, and Docker checks |
| [Final AI review](docs/final-ai-review.md) | AI review grades and ownership evidence |
| [AI playbook](docs/ai-playbook.md) | Personal rules for working with AI |

Also see [AGENTS.md](AGENTS.md) for repo-specific guardrails for AI assistants.

---

## Final Project

**Branch reviewed:** `final-project`

### What this submission demonstrates

- Existing Task Tracker app still runs inside the intended course scope.
- CI runs the pytest suite on push and pull request.
- Docker image builds and runs with `/health` returning 200.
- AI review, security, and ownership evidence is in `docs/`.

### How to run locally

```bash
# Backend
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# Frontend (second terminal, from repo root)
python -m http.server 5174
# Open http://localhost:5174/frontend/
```

### How to run tests

```bash
cd backend
source .venv/bin/activate
pytest tests/ -v
python -m tests.verify_a
```

### How to run with Docker

```bash
# From repository root
docker build -t task-tracker .
docker run --rm -p 8000:8000 task-tracker

# In another terminal
curl http://localhost:8000/health
```

### Evidence files

- [docs/release-evidence.md](docs/release-evidence.md)
- [docs/final-ai-review.md](docs/final-ai-review.md)
- [docs/ai-playbook.md](docs/ai-playbook.md)

### AI assistance summary

AI helped draft or review: CI workflow, Dockerfile, `AGENTS.md`, release evidence docs, and security review notes.

I verified the work by: running `pytest tests/ -v` (42 passed), `python -m tests.verify_a` (9/9 passed), `curl /health` (HTTP 200), and reviewing CI/Docker for shortcuts.

One AI suggestion I rejected or corrected: adding `--reload` to the Docker `CMD` — containers should run a stable process, not a dev reload server.

---

## Submission

- Repository: [github.com/charbel12/todo-app](https://github.com/charbel12/todo-app.git)
- Branch: `final-project`
- Do not commit secrets, `.env` files with credentials, or virtual environment folders
