# User stories

Selected features:
1. **Due dates + overdue filter**
2. **Tags / labels**
3. **Sort / filter by assignee** (linked to tags)

Each story includes acceptance criteria and test scenarios (2 happy, 1 failing).

**Create form rule (all features):** title, description, assignee, due date, and at least one tag are **required** on `POST /tasks`. Past due dates are rejected on create (`422`) but allowed on `PATCH`.

---

## Feature 1: Due dates + overdue filter

### US-D1: Set a due date when creating a task
**As a** user, **I want** to add a required due date in the create modal, **so that** I can track deadlines.

**Acceptance criteria**
- Due date field is required in the create modal.
- Valid `YYYY-MM-DD` values are saved and shown on the task card.
- Past dates on **create** are rejected with `422`.
- Invalid date format is rejected by the API with `422`.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | Create task with due date `2026-12-31` → card shows due date, `is_overdue=false`. |
| Happy 2 | Create with all required fields → `201` and due date stored. |
| Failing | POST with `due_date: "not-a-date"` → `422`. |

**Pytest:** `test_create_task_with_valid_due_date`, `test_create_task_with_invalid_due_date_returns_422`, `test_create_task_missing_due_date_returns_422`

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

## Feature 2: Tags / labels

### US-T1: Add tags when creating a task
**As a** user, **I want** to enter comma-separated tags in the create modal, **so that** I can categorize tasks.

**Acceptance criteria**
- At least one tag is required on create.
- Tags are trimmed, de-duplicated (case-insensitive), and shown as chips on cards.
- Empty tag values are rejected with `422`.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | Create with `urgent, backend` → both chips render. |
| Happy 2 | Create with duplicate `Urgent, urgent` → one chip stored. |
| Failing | Create with `valid,` (empty tag) → `422`. |

**Pytest:** `test_create_task_with_tags`, `test_create_task_deduplicates_tags`, `test_create_task_rejects_blank_tag`, `test_create_task_rejects_missing_tags`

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

---

## Feature 3: Sort / filter by assignee (linked to tags)

### US-A1: Filter tasks by assignee
**As a** user, **I want** to filter the board by assignee, **so that** I can see one person's work.

**Acceptance criteria**
- Assignee is required on create.
- Assignee filter in the filter bar (next to tag filter).
- `GET /tasks?assignee=Dana` returns only Dana's tasks (case-insensitive).
- Can combine with tag filter: `GET /tasks?tag=urgent&assignee=Dana`.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | Two assignees → filter returns only matching tasks. |
| Happy 2 | Tag + assignee combined → only tasks matching both. |
| Failing | Filter by unknown assignee → `200` and `[]`. |

**Pytest:** `test_filter_tasks_by_assignee`, `test_filter_assignee_is_case_insensitive`, `test_combine_tag_and_assignee_filters`, `test_filter_assignee_with_no_matches_returns_empty`

**AI assumption corrected:** AI suggested a separate users table. I kept assignee as a string on the task and linked suggestions to the tag filter via `GET /tasks/assignees?tag=`.

---

### US-A2: Sort tasks by assignee
**As a** user, **I want** to sort tasks by assignee name, **so that** the board is easier to scan.

**Acceptance criteria**
- `GET /tasks?sort=assignee` orders tasks alphabetically by assignee, then title.
- Frontend **Sort by assignee** checkbox applies the sort.
- Invalid `sort` values return `422`.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | Alex, Dana, Zoe → sorted Amy/Bob/Zed by assignee name. |
| Happy 2 | Sort + tag filter together → filtered set is sorted. |
| Failing | `sort=priority` → `422`. |

**Pytest:** `test_sort_tasks_by_assignee`, `test_sort_by_assignee_with_tag_filter`, `test_invalid_sort_value_returns_422`

---

### US-A3: Assignee suggestions for a tag
**As a** user, **I want** assignee suggestions when I filter by tag, **so that** I can pick from people on tagged tasks.

**Acceptance criteria**
- `GET /tasks/assignees` returns unique assignee names sorted A–Z.
- `GET /tasks/assignees?tag=urgent` returns only assignees on urgent tasks.
- Frontend datalist updates when the tag filter changes.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | Three tasks, two with tag `urgent` → assignee list has two names. |
| Happy 2 | No tag param → all assignees listed. |
| Failing | N/A (read-only endpoint). |

**Pytest:** `test_list_assignees_for_tag`, `test_list_all_assignees`

---

## Cross-cutting: required fields on create

### US-R1: All create fields required
**As a** user, **I want** the create form to require every field, **so that** tasks are complete when added.

**Acceptance criteria**
- `POST /tasks` requires title, description, assignee, due_date, and tags.
- Missing or blank values return `422`.
- Frontend blocks submit with a clear error before calling the API.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | Full valid payload → `201`. |
| Happy 2 | All fields present with defaults for priority/status. |
| Failing | Missing assignee, tags, description, or due date → `422`. |

**Pytest:** `test_create_task_returns_201_with_required_fields`, `test_create_task_missing_assignee_returns_422`, `test_create_task_missing_tags_returns_422`, `test_create_task_missing_description_returns_422`, `test_create_task_missing_required_fields_returns_422`
