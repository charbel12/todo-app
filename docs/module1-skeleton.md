# Module 1 skeleton scope

This repo uses the **Module 1 folder skeleton** and adds later-module behavior (models, storage, rules, tests, frontend) on top.

## Skeleton SHOULD include

| Item | In this repo |
|------|----------------|
| Folders: `app/`, `app/api/routes/`, `app/core/`, `app/models/`, `app/storage/`, `tests/` | Yes — under `backend/` |
| Full CRUD task endpoints | Yes — `GET/POST/PATCH/DELETE /tasks` |
| `requirements.txt` with FastAPI + Uvicorn | Yes — `backend/requirements.txt` |
| `app/main.py` creating the FastAPI app | Yes — `backend/app/main.py` |
| `GET /health` → 200, `{"status":"ok","timestamp":"..."}` | Yes |
| `.env.example`, `.gitignore`, `README.md` | Yes |

## Skeleton should NOT include yet (Module 1)

| Item | Status in this repo |
|------|---------------------|
| Authentication or user accounts | Not included |
| Production database or deployment setup | Not included — no ORM, database file, or Docker |
| Full business logic or data persistence behavior | **Deferred in Module 1**; added in later modules via `app/storage/` (in-memory lab store) and `app/business_rules.py` |
| Docker / cloud / microservice complexity | Not included |

## What was added after the skeleton (Modules 2–3)

- Pydantic v2 models with validators (`app/models/`)
- In-memory storage helpers (`app/storage/memory.py`) — lab only, resets on restart
- Status transition rules (`app/business_rules.py`)
- Pytest suite + `tests/verify_a.py`
- Kanban frontend with drag-and-drop and create/edit modal

## Verify skeleton baseline

```powershell
cd backend
.\.venv\Scripts\activate
curl http://localhost:8000/health
python -m tests.verify_a
pytest tests/ -v
```
