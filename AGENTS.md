# AGENTS.md

## Cursor Cloud specific instructions

This is a **Task Tracker** app: a FastAPI backend (in-memory storage, no DB/auth) plus a static vanilla HTML/CSS/JS frontend. See `README.md` for full setup, run, and API docs, and `docs/testing.md` for the test breakdown.

### Services

- **Backend API** (required): FastAPI/Uvicorn on `127.0.0.1:8000`. Run from `backend/` with the venv active:
  `uvicorn app.main:app --reload --host 127.0.0.1 --port 8000`
- **Frontend** (needed only for UI/E2E): static server run from the **repo root** (not `frontend/`):
  `python3 -m http.server 5174`, then open `http://localhost:5174/frontend/`.

### Non-obvious caveats

- The venv lives at `backend/.venv` and is git-ignored; the update script recreates/refreshes it. Activate it (`source backend/.venv/bin/activate`) before running backend commands or `pytest`, or use `backend/.venv/bin/<tool>` directly.
- The frontend hardcodes the API base URL to `http://127.0.0.1:8000` (`frontend/app.js`). The backend **must** be on `127.0.0.1:8000` (use `127.0.0.1`, not `localhost`) or the UI shows "Could not reach API".
- The frontend static server must be started from the repo root because the UI is served under the `/frontend/` subpath.
- Storage is in-memory: restarting the backend clears all tasks.

### Test / lint

- Tests (from `backend/`, venv active): `python -m tests.verify_a` (9 model checks) and `pytest tests/ -v` (42 tests). Pytest uses the in-process FastAPI/httpx client, so **no running server is needed** for tests.
- There is **no linter** configured and **no build step** for either service.
