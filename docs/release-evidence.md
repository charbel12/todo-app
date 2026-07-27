# Release Evidence

## Baseline

- **Branch:** `final-project`
- **Date:** 2026-07-25
- **Local app run command:**
  ```bash
  cd backend
  source .venv/bin/activate   # after: python -m venv .venv && pip install -r requirements.txt
  uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
  ```
- **`/health` result:**
  ```bash
  curl http://127.0.0.1:8000/health
  # {"status":"ok","timestamp":"2026-07-25T12:00:32.122179+00:00"}
  # HTTP 200
  ```
- **Frontend check:** With the backend running, opened `http://localhost:5174/frontend/` (after `python -m http.server 5174` from repo root). Kanban board shows To Do / In Progress / Done columns; **Create task** opens the create-edit modal with title, description, priority, assignee, due date, and tags fields. Verified in browser on 2026-07-25.
- **Test command:**
  ```bash
  cd backend
  source .venv/bin/activate
  pytest tests/ -v
  python -m tests.verify_a
  ```
- **Test result:** `42 passed` in 0.13s (pytest). `verify_a`: all 9 Part A checks passed. No failures; none introduced by final-project work.

## CI evidence

- **Workflow file:** `.github/workflows/ci.yml`
- **Latest run link or note:** Branch not pushed yet. Workflow file reviewed locally: triggers on `push` and `pull_request`, installs deps from `backend/requirements.txt`, runs `pytest tests/ -v` with Python 3.12. Add green Actions URL after first push to `final-project`.
- **Test command used by CI:** `pytest tests/ -v` (working directory: `backend`, Python 3.12)
- **Shortcut check:** no `continue-on-error` / no `|| true` / pytest is not skipped / dependencies installed via `pip install -r requirements.txt`

## Docker evidence

- **Build command:**
  ```bash
  docker build -t task-tracker .
  ```
- **Run command:**
  ```bash
  docker run --rm -p 8000:8000 task-tracker
  ```
- **`/health` check:**
  ```bash
  curl http://localhost:8000/health
  # Expected: HTTP 200, {"status":"ok","timestamp":"..."}
  ```
  **Runtime command verified:** same uvicorn command as Dockerfile `CMD` was run locally on `0.0.0.0:8001` and returned HTTP 200:
  ```bash
  uvicorn app.main:app --host 0.0.0.0 --port 8001
  curl http://127.0.0.1:8001/health
  # {"status":"ok","timestamp":"2026-07-25T12:01:25.463115+00:00"} HTTP 200
  ```
  **Image build/run:** run `docker build` and `docker run` locally before submission and confirm `/health` on port 8000.
- **Non-root check:** Dockerfile creates `appuser`, `chown`s `/app`, and sets `USER appuser` before the runtime command.
- **No-baked-secrets check:** `.dockerignore` excludes `.env`, `.env.*`, `backend/.env`, and `.venv`. Dockerfile copies only `backend/requirements.txt` and `backend/` source — no secrets file is copied into the image.

## Documentation claim-vs-reality log

| Claim checked | Evidence used | Result | Change made, if any |
|---|---|---|---|
| README says `GET /health` returns 200 with `status` and `timestamp` | `curl http://127.0.0.1:8000/health` while uvicorn was running | **Matches** — HTTP 200, JSON includes both fields | None |
| README says `pytest tests/ -v` runs 42 tests and all pass | Ran `pytest tests/ -v` from `backend/` on 2026-07-25 | **Matches** — `42 passed in 0.13s` | None |
| CI workflow runs pytest on push and pull request with no shortcuts | Inspected `.github/workflows/ci.yml` | **Matches** — `on: push` / `pull_request`, `pytest tests/ -v`, no `continue-on-error` or `|| true` | Simplified `on:` triggers during final review |
| Docker `CMD` serves `/health` on bound host | Ran Dockerfile-equivalent `uvicorn app.main:app --host 0.0.0.0 --port 8001`; `curl` returned 200 | **Matches** for runtime command | Run `docker build` / `docker run` locally to confirm image packaging |
