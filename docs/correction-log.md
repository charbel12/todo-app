# Correction log (Module 2)

| Issue | AI output | Correction |
|-------|-----------|------------|
| Status enum names | `Pending`, `Active`, `Done` | Changed to course values `ToDo`, `InProgress`, `Done` |
| `assignee` default | `""` | Changed to `None` per `verify_a.py` |
| Title max length | 120 | Changed to 200 per course script |
| Transition rules | One-way Kanban only | Replaced with Module 2 matrix (Done→InProgress allowed) |
| Same-status PATCH | Allowed no-op | Rejected with 422 |
| `verify_a.py` | Custom 8 checks | Replaced with course script verbatim |
| File layout | `app/models/` package | Flattened to `app/models.py`, `app/storage.py`, routes in `main.py` |
| Missing timestamps | No `created_at`/`updated_at` | Added on `TaskResponse`, set in storage |
