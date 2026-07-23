# Verification



## Baseline check (before feature work)



| Check | Result |

|-------|--------|

| App runs (FastAPI + in-memory storage) | Pass |

| `GET /health` | `{"status":"ok","timestamp":"..."}` |

| Create task with title defaults to ToDo | Pass |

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

| `verify_a.py` | 9 | Pydantic model checks (course script) |

| `test_tasks.py` | 23 | CRUD, transitions, title-only create |

| `test_due_dates.py` | 11 | Feature 1 (due dates + overdue) |

| `test_tags.py` | 8 | Feature 2 (tags) |



**Total:** 42 pytest tests + 9 model verification checks.



Expected: all pass.



### Happy vs failing coverage (pytest)



Each feature suite includes **happy-path** tests (valid create/filter → `200`/`201`) and **failing-path** tests (invalid input → `422`, missing resource → `404`). Examples:



| Feature | Happy (pass) | Failing (reject) |

|---------|--------------|------------------|

| Due dates | Valid due date on create; overdue filter returns late tasks; create without due date | Invalid date format `422`; past date on create `422` |

| Tags | Create with tags; filter by tag; PATCH tags; create without tags | Blank tag `422`; too many tags `422` |

| Baseline | CRUD, valid transitions, title-only create | Blank title `422`; invalid transition `422`; not found `404` |



See `docs/midcourse/user-stories.md` for story-level happy/failing scenarios per feature.



## Manual browser checks



| # | Steps | Expected |

|---|-------|----------|

| 1 | Open frontend, click **Create task**, enter title only, submit | Task appears in To Do column |

| 2 | Click **Create task**, leave title empty, submit | Form shows validation error; task not created |

| 3 | Create task with future due date + tags | Card shows due date and tag chips |

| 4 | Edit a task, set due date to a past date, save | **Overdue** pill visible on card |

| 5 | Check **Overdue only** + **Apply filters** | Only overdue tasks shown |

| 6 | Enter tag `urgent` + **Apply filters** | Only urgent-tagged tasks shown |

| 7 | Drag ToDo → In Progress → Done | Status advances |

| 8 | Drag ToDo → Done directly | Alert + task stays ToDo |



## Behavior contract (before / after features)



| Behavior | Before features | After features |

|----------|-----------------|----------------|

| `POST /tasks` | title required; optional description, assignee, priority | + optional `due_date`, `tags`; past due date rejected on create when provided |

| `GET /tasks` | all tasks | + `?overdue=true`, `?tag=` |

| Task card UI | title, status, assignee | + due date, overdue pill, tag chips |

| Status rules | Module 2 matrix | unchanged |

| Filters | status, priority | + tag, overdue above board |

| Create validation | title required | title required; optional fields validated when provided |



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



### Break Test 3 — status transition guard

1. **Run:** `pytest tests/test_tasks.py::test_break_invalid_transition_without_validator -v`

2. **Expected:** PASS (proves validator can be disabled and test catches it).



## Submission checklist

- [x] Two scoped features implemented (due dates + overdue, tags)

- [x] All features visible in frontend

- [x] At least 4 new pytest tests (19 feature tests across two suites)

- [x] Happy and failing scenarios in pytest and user stories

- [x] `docs/midcourse/` documentation complete

- [x] README run + test instructions

- [x] No secrets or credentials committed



## Implementation plan (executed)



1. Extend Pydantic models with optional `due_date`, `tags`, and computed `is_overdue`

2. Add `due_dates.py` and `tags_util.py` helpers

3. Extend storage filters and `PATCH /tasks/{id}/tags`

4. Add `test_due_dates.py` and `test_tags.py`

5. Update Kanban UI: modal fields, card chips/pills, filter bar

6. Update `docs/midcourse/*`, behavior contract, and README

