# Prompt log

Tools used: Cursor Agent (Claude), terminal commands for run/test verification.

## Feature 1: Due dates + overdue filter

### Prompt 1 (planning)
```
Add optional due_date to Task model and API. Compute is_overdue in the backend
(due_date < today and status != Done). Support GET /tasks?overdue=true and
PATCH /tasks/{id}. Add due date to create modal, show due date and
overdue pill on cards, and add an overdue checkbox above the board.
```

**AI returned:** Model + schema changes, filter query param, frontend modal/card updates.

**Decision:** Accepted backend `is_overdue` computation. Edited filter to keep Kanban columns and apply client refresh via query string.

---

### Prompt 2 (tests)
```
Write pytest tests for due dates: valid create, overdue filter, invalid date 422,
and PATCH due-date update. Use in-memory storage with TestClient fixture.
```

**AI returned:** `test_due_dates.py` with four async tests.

**Decision:** Accepted all four tests. Added to baseline `conftest.py` dependency override pattern.

---

### Prompt 3 (weak → strong)
**Weak prompt**
```
add due dates
```

**Strong rewrite**
```
Extend POST /tasks and TaskResponse with optional due_date (YYYY-MM-DD).
Reject invalid dates with 422. Add is_overdue boolean on TaskOut.
Add GET /tasks?overdue=true. Add PATCH /tasks/{id}.
Update frontend modal and cards; add overdue-only filter checkbox.
Add pytest: happy create, overdue filter, invalid date, update due date.
```

**AI returned:** Only a date input with no validation or filter.

**Decision:** Rejected weak output. Used strong prompt to get full stack + tests.

---

### Terminal prompts (copy/paste)

```powershell
# Run backend
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

```powershell
# Create task with due date
curl http://127.0.0.1:8000/tasks -Method POST -ContentType "application/json" -Body '{"title":"Late report","due_date":"2020-01-01"}'
```

```powershell
# List overdue tasks only
curl "http://127.0.0.1:8000/tasks?overdue=true"
```

```powershell
# Invalid date (expect 422)
curl http://127.0.0.1:8000/tasks -Method POST -ContentType "application/json" -Body '{"title":"Bad","due_date":"yesterday"}'
```

---

## Feature 2: Tags / labels

### Prompt 1 (planning)
```
Add tags as a comma-separated field on tasks with server validation
(trimmed, non-empty, max 10 tags, max 30 chars). Support create/update and
GET /tasks?tag=urgent. Show tag chips on cards and tag input in modal.
Add tag filter above the board.
```

**AI returned:** `tags_util.py`, schema list field, storage serialization, filter param.

**Decision:** Accepted comma-separated storage. Rejected separate tags table as over-scoped.

---

### Prompt 2 (tests)
```
Add pytest for tags: create with tags, reject empty tag, filter by tag,
update tags after assignee change. Expect 422 on blank tag.
```

**AI returned:** `test_tags.py` with four tests.

**Decision:** Accepted. Verified assignee patch does not wipe tags unless tags endpoint is called.

---

### Prompt 3 (weak → strong)
**Weak prompt**
```
make tags work
```

**Strong rewrite**
```
Store tags on Task as normalized comma-separated string. API accepts tags: string[]
on create and PATCH /tasks/{id}/tags. Validate non-empty trimmed tags.
Add GET /tasks?tag=value filter (case-insensitive). Frontend: comma input
in modal, chips on cards, tag filter field. Pytest: create, empty tag 422,
filter by tag, update tags preserves assignee.
```

**AI returned:** UI-only tags with no server validation.

**Decision:** Rejected. Implemented server validation per assignment requirements.

---

### Terminal prompts (copy/paste)

```powershell
# Create task with tags
curl http://127.0.0.1:8000/tasks -Method POST -ContentType "application/json" -Body '{"title":"API work","tags":["urgent","backend"]}'
```

```powershell
# Filter by tag
curl "http://127.0.0.1:8000/tasks?tag=urgent"
```

```powershell
# Reject empty tag (expect 422)
curl http://127.0.0.1:8000/tasks -Method POST -ContentType "application/json" -Body '{"title":"Bad tags","tags":["ok",""]}'
```

```powershell
# Update tags on existing task
curl http://127.0.0.1:8000/tasks/1/tags -Method PATCH -ContentType "application/json" -Body '{"tags":["docs"]}'
```

---

## Baseline / workflow prompts

```powershell
# Baseline tests before changes (run on mid-course-project branch)
cd backend
.\.venv\Scripts\activate
pytest -q
```

```powershell
# Full test suite after both features
pytest -v
```

```powershell
# Serve frontend
cd ..
python -m http.server 5173
# open http://localhost:5173/frontend/
```
