# Running tests

All automated tests live under `backend/tests/`. Run them from the `backend` folder with the virtual environment activated.

## Prerequisites

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate          # Windows PowerShell
# source .venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
```

---

## Quick run (everything)

```powershell
cd backend
.\.venv\Scripts\activate
python -m tests.verify_a
pytest tests/ -v
```

| Step | Command | Expected |
|------|---------|----------|
| Model checks | `python -m tests.verify_a` | **8/8 PASS** |
| Full API suite | `pytest tests/ -v` | **53 passed** |

Quiet output:

```powershell
pytest tests/ -q
```

---

## Test suites

### 1. Course model verification (`verify_a.py`)

Validates Pydantic models directly (not HTTP):

```powershell
python -m tests.verify_a
```

Checks:
- Whitespace / empty / too-long title rejection
- Default values (`ToDo`, `Medium`, empty description)
- Extra fields rejected on create
- `id` rejected on create
- `created_at` rejected on update
- Invalid status rejected

---

### 2. Baseline API tests (`test_tasks.py`)

Core Module 2 behavior — health, CRUD, filters, status transitions:

```powershell
pytest tests/test_tasks.py -v
```

**25 tests**, including:
- `GET /health` with timestamp
- Create task defaults
- Title validation (missing, blank, extra fields)
- List filters by `status` and `priority`
- Get / patch / delete by id
- Status transition matrix: `200, 200, 422, 200, 422, 200`
- Break test: invalid transition passes only when validator is disabled

Run a single test:

```powershell
pytest tests/test_tasks.py::test_status_transition_matrix -v
```

---

### 3. Feature 1 — Due dates + overdue (`test_due_dates.py`)

```powershell
pytest tests/test_due_dates.py -v
```

**11 tests**, including:

| Test | What it verifies |
|------|------------------|
| `test_create_task_with_valid_due_date` | Future date accepted on create |
| `test_create_task_with_invalid_due_date_returns_422` | Bad format rejected |
| `test_create_task_with_past_due_date_returns_422` | **Past date rejected on create** |
| `test_create_task_missing_due_date_returns_422` | Missing due date rejected |
| `test_patch_due_date_updates_task` | Due date can be updated |
| `test_patch_past_due_date_allowed_on_update` | Past date allowed on PATCH |
| `test_overdue_filter_returns_only_overdue_tasks` | `GET /tasks?overdue=true` |
| `test_overdue_filter_with_no_matches_returns_empty` | No overdue tasks → `[]` |
| `test_combine_tag_and_overdue_filters` | Tag + overdue intersection |
| `test_done_task_with_past_due_date_is_not_overdue` | Done tasks are never overdue |
| `test_break_overdue_filter_when_logic_disabled` | Break test for overdue logic |

Run only overdue create validation:

```powershell
pytest tests/test_due_dates.py::test_create_task_with_past_due_date_returns_422 -v
```

Run only overdue filter:

```powershell
pytest tests/test_due_dates.py::test_overdue_filter_returns_only_overdue_tasks -v
```

---

### 4. Feature 2 — Tags / labels (`test_tags.py`)

```powershell
pytest tests/test_tags.py -v
```

**8 tests**, including:

| Test | What it verifies |
|------|------------------|
| `test_create_task_with_tags` | Tags saved on create |
| `test_create_task_deduplicates_tags` | Duplicate tags de-duplicated |
| `test_create_task_rejects_blank_tag` | Empty tag → `422` |
| `test_create_task_rejects_missing_tags` | Missing tags → `422` |
| `test_filter_tasks_by_tag` | `GET /tasks?tag=urgent` |
| `test_patch_tags_replaces_list` | `PATCH /tasks/{id}/tags` |
| `test_patch_assignee_preserves_tags` | Unrelated update keeps tags |
| `test_create_task_rejects_too_many_tags` | More than 10 tags → `422` |

Run only tag filter:

```powershell
pytest tests/test_tags.py::test_filter_tasks_by_tag -v
```

---

### 5. Feature 3 — Assignee sort / filter (`test_assignee.py`)

```powershell
pytest tests/test_assignee.py -v
```

**9 tests**, including:

| Test | What it verifies |
|------|------------------|
| `test_filter_tasks_by_assignee` | `GET /tasks?assignee=Dana` |
| `test_filter_assignee_is_case_insensitive` | Case-insensitive assignee match |
| `test_combine_tag_and_assignee_filters` | `?tag=urgent&assignee=Dana` |
| `test_sort_tasks_by_assignee` | `?sort=assignee` alphabetical order |
| `test_sort_by_assignee_with_tag_filter` | Sort within tag-filtered results |
| `test_list_assignees_for_tag` | `GET /tasks/assignees?tag=urgent` |
| `test_list_all_assignees` | `GET /tasks/assignees` |
| `test_filter_assignee_with_no_matches_returns_empty` | Unknown assignee → `[]` |
| `test_invalid_sort_value_returns_422` | Bad `sort` param rejected |

---

## Run new feature tests together

```powershell
pytest tests/test_due_dates.py tests/test_tags.py tests/test_assignee.py -v
```

Expected: **28 passed**

---

## Break tests (manual workflow)

These tests confirm that removing validation causes failures.

### Overdue filter break test

```powershell
pytest tests/test_due_dates.py::test_break_overdue_filter_when_logic_disabled -v
```

The test temporarily disables overdue logic and asserts the filter returns no tasks.

### Invalid transition break test

```powershell
pytest tests/test_tasks.py::test_break_invalid_transition_without_validator -v
```

The test temporarily disables transition validation and asserts `ToDo → Done` is accepted, then re-enables the guard.

### Blank tag break test (manual)

1. Comment out the blank-tag check in `backend/app/tags_util.py`
2. Run: `pytest tests/test_tags.py::test_create_task_rejects_blank_tag -v`
3. Expected: **FAIL**
4. Restore the check and re-run: **PASS**

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `ModuleNotFoundError: No module named 'app'` | Run commands from `backend/` (pytest.ini sets `pythonpath = .`) |
| `pytest` not found | Activate the virtual environment first |
| Tests pass locally but API fails in browser | Start backend: `uvicorn app.main:app --reload --host 127.0.0.1 --port 8000` |

---

## Summary

| Suite | File | Tests |
|-------|------|-------|
| Model verification | `verify_a.py` | 9 |
| Baseline API | `test_tasks.py` | 25 |
| Due dates + overdue | `test_due_dates.py` | 11 |
| Tags / labels | `test_tags.py` | 8 |
| Assignee sort/filter | `test_assignee.py` | 9 |
| **Total** | | **53 pytest + 9 verify** |
