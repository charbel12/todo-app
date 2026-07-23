# Verification

## Baseline check (before feature work)

| Check | Result |
|-------|--------|
| App runs (FastAPI + in-memory storage) | Pass |
| `GET /health` | `{"status":"ok","timestamp":"..."}` |
| Create task defaults to ToDo | Pass |
| Status transitions ToDo → InProgress → Done | Pass |
| Invalid transition ToDo → Done | `422` |

## Backend test results

Run from `backend/`:

```powershell
.\.venv\Scripts\activate
python -m tests.verify_a
pytest tests/ -v
```

| Suite | Tests | Purpose |
|-------|-------|---------|
| `verify_a.py` | 8 | Pydantic model checks (course script) |
| `test_tasks.py` | 22 | Baseline CRUD + transitions |
| `test_due_dates.py` | 8 | Feature 1 (due dates + overdue) |
| `test_tags.py` | 6 | Feature 2 (tags) |

| `test_assignee.py` | 6 | Feature 3 (assignee filter/sort) |

**Total:** 42 pytest tests + 8 model verification checks.

Expected: all pass.

## Manual browser checks

| # | Steps | Expected |
|---|-------|----------|
| 1 | Open frontend, click **Create task**, submit title only | Task in To Do column |
| 2 | Create task with due date + tags | Card shows due date and tag chips |
| 3 | Create task, edit due date to a past date | **Overdue** pill visible |
| 4 | Check **Overdue only** + Apply filters | Only overdue tasks shown |
| 5 | Enter tag filter `urgent` + assignee `Dana` + Apply | Only matching tasks shown |
| 6 | Check **Sort by assignee** + Apply | Cards ordered by assignee within columns |
| 7 | Drag ToDo → In Progress → Done | Status advances |
| 8 | Drag ToDo → Done directly | Alert + task stays ToDo |

## Behavior contract (before / after features)

| Behavior | Before features | After features |
|----------|-----------------|----------------|
| `POST /tasks` | title, description, assignee, priority | + optional `due_date`, `tags` |
| `GET /tasks` | all tasks | + `?overdue=true`, `?tag=`, `?assignee=`, `?sort=assignee` |
| Task card UI | title, status, assignee | + due date, overdue pill, tag chips |
| Status rules | Module 2 matrix | unchanged |
| Filters | status, priority | + tag, assignee, overdue, sort above board |

Re-run `pytest -v` after changes: all tests must pass.

## Break Test evidence

### Break Test 1 — overdue filter
1. **Break:** Monkeypatch `compute_is_overdue` in storage to always return `False`.
2. **Run:** `pytest tests/test_due_dates.py::test_break_overdue_filter_when_logic_disabled -v`
3. **Expected:** FAIL when broken (filter returns 0 tasks).
4. **Restore:** Revert monkeypatch in test teardown.
5. **Re-run:** PASS.

### Break Test 2 — blank tag validation
1. **Break:** Comment out blank-tag check in `app/tags_util.py`.
2. **Run:** `pytest tests/test_tags.py::test_create_task_rejects_blank_tag -v`
3. **Expected:** FAIL (blank tag accepted).
4. **Restore:** Re-enable validation.
5. **Re-run:** PASS.

## Submission checklist
- [x] Three scoped features implemented (due dates, tags, assignee sort/filter)
- [x] Both visible in frontend
- [x] At least 4 new pytest tests (12 feature tests added)
- [x] `docs/midcourse/` documentation complete
- [x] README run + test instructions
- [x] No secrets or credentials committed

## Implementation plan (executed)

1. Extend Pydantic models with `due_date`, `tags`, and computed `is_overdue`
2. Add `due_dates.py` and `tags_util.py` helpers
3. Extend storage filters and `PATCH /tasks/{id}/tags`
4. Add `test_due_dates.py` and `test_tags.py`
5. Update Kanban UI: modal fields, card chips/pills, filter bar
6. Update `docs/midcourse/*`, behavior contract, and README
