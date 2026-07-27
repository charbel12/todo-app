# AGENTS.md — Task Tracker

Guidance for AI assistants working in this repository.

## Stack

- **Backend:** Python 3.12, FastAPI, Pydantic v2, in-memory storage (no database)
- **Frontend:** Vanilla HTML/CSS/JS Kanban board in `frontend/`
- **Tests:** pytest + httpx in `backend/tests/`
- **Course scope:** Task CRUD, status transitions, due dates, tags — no auth, comments, or production DB

## Read first

Before changing code, read:

1. `README.md` — run commands, API reference, validation rules
2. `docs/behavior-contract.md` — status transition matrix and API contract
3. `docs/testing.md` — how to run and interpret tests
4. `docs/release-evidence.md` — baseline and release checks for the final project

Do not invent endpoints, enum values, or transition rules. Match existing patterns in `backend/app/`.

## Run commands

From repository root:

```bash
# Backend (from backend/ with venv activated)
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# Frontend (second terminal, from repo root)
python -m http.server 5174
# Open http://localhost:5174/frontend/

# Tests (from backend/)
pytest tests/ -v
python -m tests.verify_a

# Docker (from repo root)
docker build -t task-tracker .
docker run --rm -p 8000:8000 task-tracker
curl http://localhost:8000/health
```

## Project rules

- **No new product features** for the final project: no authentication, comments, notifications, production database, or unrelated UI changes.
- **Protect `app/` and `frontend/`** — in this repo that means `backend/app/` and `frontend/`. Only change for a small bug fix, security fix, or documentation-supported correction. Explain any such change in `docs/final-ai-review.md`.
- **No secrets** — never commit `.env`, tokens, credentials, or real personal data. Use `backend/.env.example` for placeholders only.
- **Verify before submitting** — run `pytest tests/ -v`, check `GET /health`, and review the diff. Do not use `continue-on-error`, `|| true`, or skip tests in CI.
- **You own the output** — if you cannot explain a line, do not add it.

## Docs-first guardrails

- Prefer editing docs (`docs/`, `README.md`, `AGENTS.md`) over application code when the task is release evidence or AI review.
- When asked to add a feature, check `docs/behavior-contract.md` and existing tests first.
- When AI suggests enum names or status rules, compare against `backend/tests/verify_a.py` and `docs/behavior-contract.md` before applying.
- Record AI-assisted decisions in `docs/final-ai-review.md` with grades (Useful / Noise / Wrong or Valid / False Positive / Noise).

## Unexpected edits

If you need to change files under `backend/app/` or `frontend/`:

1. State why (bug, security, or contract correction).
2. Keep the diff minimal.
3. Add or update tests if behavior changes.
4. Document the change in `docs/final-ai-review.md`.
