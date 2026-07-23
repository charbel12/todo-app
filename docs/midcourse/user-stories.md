# User stories

Selected features:
1. **Due dates + overdue filter**
2. **Tags / labels**
3. **Sort / filter by assignee** (linked to tags)

Each story includes acceptance criteria and test scenarios (2 happy, 1 failing).

---

## Feature 1: Due dates + overdue filter

### US-D1: Set a due date when creating a task
**As a** user, **I want** to add an optional due date in the create modal, **so that** I can track deadlines.

**Acceptance criteria**
- Due date field is optional in the create modal.
- Valid `YYYY-MM-DD` values are saved and shown on the task card.
- Past dates on **create** are rejected with `422`.
- Invalid date format is rejected by the API with `422`.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | Create task with due date `2026-12-31` → card shows due date, `is_overdue=false`. |
| Happy 2 | Create task without due date → card has no due date line. |
| Failing | POST with `due_date: "not-a-date"` → `422`. |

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
| Happy 1 | Task with past due date in ToDo → shows Overdue pill. |
| Happy 2 | Task with future due date → no Overdue pill. |
| Failing | Mark overdue task as Done → Overdue pill disappears after refresh. |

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
| Happy 1 | One overdue + one future task → overdue filter shows only the overdue task. |
| Happy 2 | Clear filters → both tasks visible again. |
| Failing | Overdue filter with no overdue tasks → `200` and empty columns (no error). |

---

### US-D4: Update a due date
**As a** user, **I want** to change a task’s due date after creation, **so that** deadlines can move.

**Acceptance criteria**
- `PATCH /tasks/{id}` accepts a valid `due_date` or `null`.
- Updated due date appears on the card after refresh.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | PATCH due date to `2026-06-01` → response includes new date. |
| Happy 2 | PATCH due date to `null` → card no longer shows due date. |
| Failing | PATCH due date for missing task id → `404 task_not_found`. |

---

## Feature 2: Tags / labels

### US-T1: Add tags when creating a task
**As a** user, **I want** to enter comma-separated tags in the create modal, **so that** I can categorize tasks.

**Acceptance criteria**
- Tags are optional on create.
- Tags are trimmed, de-duplicated (case-insensitive), and shown as chips on cards.
- Empty tag values are rejected with `422`.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | Create with `urgent, backend` → both chips render. |
| Happy 2 | Create with duplicate `Urgent, urgent` → one chip stored. |
| Failing | Create with `valid,` (empty tag) → `422 empty_tag`. |

**AI assumption corrected:** AI suggested a separate `tags` table. I rejected that and stored normalized comma-separated tags on the task row to stay within course scope.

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
| Failing | Filter by tag with no matches → empty board, status `200`. |

---

### US-T3: Update tags on an existing task
**As a** user, **I want** to update tags via the API, **so that** labels stay current.

**Acceptance criteria**
- `PATCH /tasks/{id}/tags` replaces the tag list.
- Blank tags are rejected.
- Unrelated updates (assignee) do not clear tags unless tags endpoint is called.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | PATCH tags to `["gamma"]` → card shows one chip. |
| Happy 2 | PATCH assignee after setting tags → tags unchanged. |
| Failing | PATCH tags with `[""]` → `422`. |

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
| Failing | Create with 11 tags → `422 too_many_tags`. |

---

## Feature 3: Sort / filter by assignee (linked to tags)

### US-A1: Filter tasks by assignee
**As a** user, **I want** to filter the board by assignee, **so that** I can see one person's work.

**Acceptance criteria**
- Assignee filter in the filter bar (next to tag filter).
- `GET /tasks?assignee=Dana` returns only Dana's tasks (case-insensitive).
- Can combine with tag filter: `GET /tasks?tag=urgent&assignee=Dana`.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | Two assignees → filter returns only matching tasks. |
| Happy 2 | Tag + assignee combined → only tasks matching both. |
| Failing | Invalid `sort` value → `422`. |

**AI assumption corrected:** AI suggested a separate users table. I kept assignee as a string on the task and linked suggestions to the tag filter via `GET /tasks/assignees?tag=`.

---

### US-A2: Sort tasks by assignee
**As a** user, **I want** to sort tasks by assignee name, **so that** the board is easier to scan.

**Acceptance criteria**
- `GET /tasks?sort=assignee` orders tasks alphabetically by assignee.
- Tasks with no assignee appear last.
- Frontend **Sort by assignee** checkbox applies the sort.

**Tests**
| Type | Scenario |
|------|----------|
| Happy 1 | Alex, Dana, Zoe, unassigned → sorted Alex, Dana, Zoe, unassigned. |
| Happy 2 | Sort works together with tag filter. |
| Failing | `sort=priority` → `422`. |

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
| Happy 2 | Empty tag → all assignees listed. |
| Failing | N/A (read-only endpoint). |
