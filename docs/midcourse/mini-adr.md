# Mini ADR: Mid-course Task Tracker features

## Context
The Task Tracker uses FastAPI, Pydantic v2, and in-memory storage (`app/storage.py`). There is no database, authentication, or ORM.

## Decision: Feature selection

| Feature | Why chosen |
|---------|------------|
| Due dates + overdue filter | Small model change, clear API filter, visible on cards |
| Tags / labels | Complements due dates, easy chips in UI, testable validation |
| Sort / filter by assignee | Extends tag filter bar; combined queries and assignee suggestions |

Rejected optional extensions (bulk ops, saved views, search bar) as out of scope for this checkpoint.

## Feature 1: Due dates + overdue

**Chosen approach**
- Optional `due_date` on `TaskCreate`, `TaskUpdate`, and `TaskResponse`
- `is_overdue` computed in `app/due_dates.py` and exposed via Pydantic `computed_field`
- `GET /tasks?overdue=true` filters overdue tasks
- `PATCH /tasks/{id}` with `due_date` for updates

**Alternatives considered (rejected)**
- UI-only overdue detection — rejected because API filter and pytest would diverge
- Persisting `is_overdue` in storage — rejected; value must stay derived from date + status

## Feature 2: Tags / labels

**Chosen approach**
- `tags: list[str]` on task models, validated in `app/tags_util.py`
- `GET /tasks?tag=urgent` filters by tag (case-insensitive)
- `PATCH /tasks/{id}/tags` replaces the full tag list without touching other fields

**Alternatives considered (rejected)**
- Normalized tag tables — rejected as too large for this checkpoint
- Comma-separated string only in the API — rejected; list type is clearer for tests and frontend

## Feature 3: Sort / filter by assignee (linked to tags)
**Chosen approach**
- `GET /tasks?assignee=` filter (case-insensitive exact match)
- Combine with `?tag=` for narrowed views
- `GET /tasks?sort=assignee` with unassigned tasks last
- `GET /tasks/assignees` helper endpoint; optional `?tag=` scopes suggestions to tagged tasks
- Frontend datalist loads assignee suggestions when tag filter changes

**Alternatives considered (rejected)**
- Separate user accounts table — rejected; assignee stays a string field
- Client-only sort — rejected; API sort keeps tests and UI consistent

## Storage
- In-memory dict in `app/storage.py`
- `_reset()` for pytest isolation
- No database file, Docker, or ORM

## Consequences
- Positive: simple local run, fast pytest, clear separation of models vs storage
- Trade-off: data resets when the server restarts
