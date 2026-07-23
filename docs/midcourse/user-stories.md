# User stories

Selected features:
1. **Due dates + overdue filter**
2. **Tags / labels**

**Create form rule:** only `title` is required on `POST /tasks`. `description`, `assignee`, `due_date`, and `tags` are optional. If a `due_date` is provided on create, it must not be in the past (`422`). Past due dates are allowed on `PATCH`.

---

## Feature 1: Due dates + overdue filter

### US-D1: Set a due date when creating a task
**As a** user, **I want** to optionally add a due date in the create modal, **so that** I can track deadlines.

**Acceptance criteria**
- Due date field is optional in the create modal.
- Valid `YYYY-MM-DD` values are saved and shown on the task card.
- Past dates on **create** are rejected with `422` when a date is provided.
- Invalid date format is rejected by the API with `422`.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | Create task with due date `2026-12-31` → card shows due date, `is_overdue=false`. |
| Happy 2 | Create with title only → `201`, `due_date` is `null`, `is_overdue=false`. |
| Failing | POST with `due_date: "not-a-date"` → `422`. |

**Pytest:** `test_create_task_with_valid_due_date`, `test_create_task_with_invalid_due_date_returns_422`, `test_create_task_without_due_date_returns_201`

**AI assumption corrected:** AI initially suggested computing overdue only in the UI. I kept overdue computation in the backend (`is_overdue` on API responses) so filters and tests stay consistent.

---

### US-D2: See overdue tasks
**As a** user, **I want** overdue tasks to be visually marked, **so that** I can prioritize them.

**Acceptance criteria**
- A task is overdue when `due_date < today` and status is not `Done`.
- Overdue tasks show an **Overdue** pill on the card.
- Done tasks with a past due date are not marked overdue.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | Task patched to past due date in ToDo → `is_overdue=true`. |
| Happy 2 | Task with future due date → `is_overdue=false`. |
| Failing | Mark overdue task as Done → excluded from overdue filter. |

**Pytest:** `test_patch_past_due_date_allowed_on_update`, `test_done_task_with_past_due_date_is_not_overdue`

---

### US-D3: Filter overdue tasks
**As a** user, **I want** an overdue-only filter above the board, **so that** I can focus on late work.

**Acceptance criteria**
- Checkbox **Overdue only** calls `GET /tasks?overdue=true`.
- Only overdue, non-Done tasks are returned.
- Clearing filters restores the full board.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | One overdue + one on-time task → overdue filter shows only the overdue task. |
| Happy 2 | Combine tag + overdue filters → intersection applied. |
| Failing | Overdue filter with no overdue tasks → `200` and `[]`. |

**Pytest:** `test_overdue_filter_returns_only_overdue_tasks`, `test_combine_tag_and_overdue_filters`, `test_overdue_filter_with_no_matches_returns_empty`

---

### US-D4: Update a due date
**As a** user, **I want** to change a task’s due date after creation, **so that** deadlines can move.

**Acceptance criteria**
- `PATCH /tasks/{id}` accepts a valid `due_date` (including past dates on update).
- Updated due date appears on the card after refresh.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | PATCH due date to `2026-06-01` → response includes new date. |
| Happy 2 | PATCH due date to a past date → `is_overdue=true`. |
| Failing | PATCH due date for missing task id → `404 task_not_found`. |

**Pytest:** `test_patch_due_date_updates_task`, `test_patch_past_due_date_allowed_on_update`

---

### US-D5: Reject past due dates on create
**As a** developer, **I want** optional due-date validation on create, **so that** users cannot add tasks that are already expired.

**Acceptance criteria**
- `POST /tasks` without `due_date` succeeds.
- `POST /tasks` with a past `due_date` returns `422`.
- This validation is part of the due dates feature (overdue detection depends on valid due dates).

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | Create without due date → `201`. |
| Happy 2 | Create with future due date → `201`. |
| Failing | Create with yesterday's date → `422`. |

**Pytest:** `test_create_task_without_due_date_returns_201`, `test_create_task_with_past_due_date_returns_422`

---

## Feature 2: Tags / labels

### US-T1: Add tags when creating a task
**As a** user, **I want** to optionally enter comma-separated tags in the create modal, **so that** I can categorize tasks.

**Acceptance criteria**
- Tags are optional on create (empty list allowed).
- When provided, tags are trimmed, de-duplicated (case-insensitive), and shown as chips on cards.
- Empty tag values are rejected with `422`.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | Create with `urgent, backend` → both chips render. |
| Happy 2 | Create without tags → `tags: []`. |
| Failing | Create with `valid,` (empty tag) → `422`. |

**Pytest:** `test_create_task_with_tags`, `test_create_task_without_tags_returns_201`, `test_create_task_rejects_blank_tag`

**AI assumption corrected:** AI suggested a separate `tags` table. I rejected that and kept tags as a validated list on the task model.

---

### US-T2: Filter tasks by tag
**As a** user, **I want** to filter the board by tag, **so that** I can see related tasks together.

**Acceptance criteria**
- Tag filter calls `GET /tasks?tag={value}`.
- Matching is case-insensitive.
- No matches returns `200` with `[]`.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | Filter `urgent` → only urgent-tagged tasks shown. |
| Happy 2 | Combine tag filter with overdue filter → intersection applied. |
| Failing | Filter by tag with no matches → `200` and `[]`. |

**Pytest:** `test_filter_tasks_by_tag`, `test_combine_tag_and_overdue_filters`

---

### US-T3: Update tags on an existing task
**As a** user, **I want** to update tags via the API, **so that** labels stay current.

**Acceptance criteria**
- `PATCH /tasks/{id}/tags` replaces the tag list.
- Blank tags are rejected.
- Unrelated updates (assignee) do not clear tags.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | PATCH tags to `["gamma"]` → card shows one chip. |
| Happy 2 | PATCH assignee after setting tags → tags unchanged. |
| Failing | PATCH tags with `[""]` → `422`. |

**Pytest:** `test_patch_tags_replaces_list`, `test_patch_assignee_preserves_tags`, `test_create_task_rejects_blank_tag`

---

### US-T4: Validate tag limits
**As a** developer, **I want** tag validation on the server, **so that** bad input cannot break the UI.

**Acceptance criteria**
- Max 10 tags per task.
- Max 30 characters per tag.
- Validation errors return `422`.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | Create with 3 short tags → saved successfully. |
| Happy 2 | Update tags to a smaller valid set → succeeds. |
| Failing | Create with 11 tags → `422`. |

**Pytest:** `test_create_task_rejects_too_many_tags`, `test_patch_tags_replaces_list`
