# Behavior contract (Module 2 + mid-course)

## Task fields (`TaskResponse`)
`id`, `title`, `description`, `status`, `priority`, `assignee`, `due_date`, `tags`, `is_overdue`, `created_at`, `updated_at`

## Enums
- **Status:** `ToDo`, `InProgress`, `Done`
- **Priority:** `Low`, `Medium`, `High`

## API

| Method | Path | Success | Notes |
|--------|------|---------|-------|
| GET | `/health` | 200 | `status` + `timestamp` |
| GET | `/tasks` | 200 | optional `status`, `priority`, `overdue`, `tag`, `assignee`, `sort` filters |
| GET | `/tasks/assignees` | 200 | unique assignee names; optional `tag` narrows list |
| POST | `/tasks` | 201 | defaults: ToDo, Medium; all form fields required |
| GET | `/tasks/{id}` | 200 / 404 | |
| PATCH | `/tasks/{id}` | 200 / 404 / 422 | validates transitions only when `status` present |
| PATCH | `/tasks/{id}/tags` | 200 / 404 / 422 | replaces tag list |
| DELETE | `/tasks/{id}` | 204 / 404 | empty body |

## Due dates
- Optional `due_date` on create/update (`YYYY-MM-DD`)
- **Create:** past `due_date` is rejected with `422` (cannot create an already-overdue task)
- **Update:** past `due_date` is allowed (task can become overdue after creation)
- `is_overdue` is computed: `due_date < today` and status ≠ `Done`
- `GET /tasks?overdue=true` returns only overdue tasks

## Tags
- Optional `tags: string[]` on create/update
- Tags are trimmed, de-duplicated (case-insensitive), non-empty, max 10 tags, max 30 chars each
- `GET /tasks?tag=urgent` filters by tag (case-insensitive)
- `PATCH /tasks/{id}/tags` replaces tags; unrelated PATCH fields do not clear tags

## Assignee sort / filter (linked to tags)
- `GET /tasks?assignee=Dana` filters by assignee (case-insensitive exact match)
- `GET /tasks?tag=urgent&assignee=Dana` combines tag + assignee filters
- `GET /tasks?sort=assignee` sorts by assignee (unassigned last), then title
- `GET /tasks/assignees` returns unique assignee names; `?tag=urgent` limits to assignees on tagged tasks

## Status transitions (backend enforced)

| Transition | Valid? |
|------------|--------|
| ToDo → InProgress | Yes |
| InProgress → Done | Yes |
| Done → InProgress | Yes |
| ToDo → Done | No |
| Done → ToDo | No |
| Same → same | No (422) |

## Transition matrix (pytest)
On one task: **200, 200, 422, 200, 422, 200**

## Model verification (`verify_a.py`)
Eight checks: whitespace title, empty title, title > 200, defaults, extra field, id on create, created_at on update, invalid status.
