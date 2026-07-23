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

## Feature 3: Sort / filter by assignee (linked to tags)

### Prompt 1 (planning)
```
Add assignee filter and sort to GET /tasks. Support ?assignee=Dana and ?sort=assignee
(case-insensitive filter, alphabetical sort). Combine with ?tag= filter.
Add GET /tasks/assignees with optional ?tag= for datalist suggestions in the
filter bar next to the existing tag filter.
```

**AI returned:** `sorting.py`, storage filter/sort helpers, `/tasks/assignees` route, frontend assignee input + sort checkbox.

**Decision:** Accepted API-side sort so pytest and UI stay aligned. Linked assignee suggestions to active tag filter.

---

### Prompt 2 (tests)
```
Add pytest for assignee: filter by assignee, case-insensitive match, combine tag+assignee,
sort=assignee, list assignees for tag, invalid sort 422. Use valid_task_payload helper.
```

**AI returned:** `test_assignee.py` with six tests.

**Decision:** Accepted. Extended with empty-filter and sort+tag combination tests to match user stories.

---

### Prompt 3 (weak → strong)
**Weak prompt**
```
sort by assignee
```

**Strong rewrite**
```
Extend GET /tasks with ?assignee= (case-insensitive exact match) and ?sort=assignee
(unassigned last is not needed — assignee required on create). Add GET /tasks/assignees
and optional ?tag= scoping. Frontend: assignee filter field with datalist, Sort by
assignee checkbox, combined with tag/overdue filters. Pytest: filter, combined filters,
sort order, assignee list, invalid sort 422.
```

**AI returned:** Client-only sort with no API param.

**Decision:** Rejected. Implemented backend sort and tests first.

---

### Terminal prompts (copy/paste)

```powershell
# Filter by assignee
curl "http://127.0.0.1:8000/tasks?assignee=Dana"
```

```powershell
# Combine tag + assignee + sort
curl "http://127.0.0.1:8000/tasks?tag=urgent&assignee=Dana&sort=assignee"
```

```powershell
# List assignees for a tag
curl "http://127.0.0.1:8000/tasks/assignees?tag=urgent"
```

---

## Required fields (cross-cutting)

### Prompt 1
```
Make all create-form fields required on backend and frontend: title, description,
assignee, due_date, tags (min 1). Reject past due_date on POST but allow on PATCH.
Add pytest for missing assignee, tags, description, due_date. Update user stories.
```

**AI returned:** Pydantic validators, frontend required attributes, `valid_task_payload()` test helper.

**Decision:** Accepted. Updated docs and tests to match.

---

## Instructor feedback — scope correction

### Prompt 1
```
Address mid-course feedback: keep only two approved features (due dates + overdue,
tags). Remove assignee sort/filter feature. Make due_date, tags, and assignee
optional on create (title only required). Keep past-due validation when due_date
is provided on create. Align mini-adr and all docs with implementation.
```

**AI returned:** Removed `sorting.py`, `/tasks/assignees`, assignee filter/sort UI and tests; updated models, frontend, and documentation.

**Decision:** Accepted. Past-due-on-create kept as optional validation within the due dates feature.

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
