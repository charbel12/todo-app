# Task Tracker

A Kanban-style task tracker built with **FastAPI**, **Pydantic v2**, and **vanilla HTML/CSS/JS**. Tasks are stored in memory (no database, no authentication).

The app supports drag-and-drop between columns, create/edit modals, status transition rules, and three mid-course features: **due dates with overdue filtering**, **tags / labels**, and **sort/filter by assignee** (linked to tags).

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
| Tests | 53+ pytest tests plus 9 model verification checks |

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

### Mid-course Feature 3: Sort / filter by assignee (linked to tags)

| Item | Behavior |
|------|----------|
| Assignee filter | `GET /tasks?assignee=Dana` (case-insensitive exact match) |
| Combined filters | Works with tag filter: `GET /tasks?tag=urgent&assignee=Dana` |
| Sort | `GET /tasks?sort=assignee` — alphabetical by assignee, unassigned last, then title |
| Assignee list | `GET /tasks/assignees` — unique assignees; `?tag=urgent` narrows to assignees on tagged tasks |
| Frontend | Assignee filter in the filter bar (with tag-linked suggestions), **Sort by assignee** checkbox |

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
    sorting.py         # Assignee sort helper
  tests/
    verify_a.py        # Course model checks (9)
    test_tasks.py      # Baseline API tests
    test_due_dates.py  # Due date feature tests
    test_tags.py       # Tag feature tests
    test_assignee.py   # Assignee sort/filter tests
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
| `test_tasks.py` | 25 | CRUD, transitions, required-field validation |
| `test_due_dates.py` | 11 | Due date feature tests |
| `test_tags.py` | 8 | Tag feature tests |
| `test_assignee.py` | 9 | Assignee filter, sort, tag combo, assignee list |
| **Total** | **53 pytest** + **9 verify** | All should pass |

---

## Validation rules

### Task create (`POST /tasks`)

| Field | Rule |
|-------|------|
| `title` | Required, non-blank, max 200 characters |
| `description` | Required, non-blank, max 1000 characters |
| `priority` | Required (`Low`, `Medium`, or `High`; default `Medium`) |
| `assignee` | Required, non-blank, max 120 characters |
| `due_date` | Required `YYYY-MM-DD`; must not be in the past |
| `tags` | Required; at least one tag, max 10, max 30 chars each |
| Extra fields | Rejected (`422`) |

### Task update (`PATCH /tasks/{id}`)

| Field | Rule |
|-------|------|
| `title` | If sent, non-blank, max 200 characters |
| `description` | If sent, non-blank |
| `assignee` | If sent, non-blank |
| `due_date` | If sent, past dates allowed (task can become overdue) |
| `tags` | If sent, at least one valid tag |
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
- Creating a task with a past `due_date` returns **422**
- A task created with a future due date can become overdue later (time passes) or via `PATCH`

---

## API reference

| Method | Path | Success | Notes |
|--------|------|---------|-------|
| GET | `/health` | 200 | `{"status":"ok","timestamp":"..."}` |
| GET | `/tasks` | 200 | Query: `status`, `priority`, `overdue`, `tag`, `assignee`, `sort` |
| GET | `/tasks/assignees` | 200 | Unique assignees; optional `?tag=` |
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

---

## Submission

- Repository: [github.com/charbel12/todo-app](https://github.com/charbel12/todo-app.git)
- Branch: `mid-course-project`
- Do not commit secrets, `.env` files with credentials, or virtual environment folders
