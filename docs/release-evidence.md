# Release Evidence

## Baseline

- **Branch:** `final-project`
- **Date:** 2026-07-28
- **Local app run command:**
  ```bash
  cd backend
  source .venv/bin/activate   # after: python -m venv .venv && pip install -r requirements.txt
  uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
  ```
- **`/health` result:**
  ```bash
  curl http://127.0.0.1:8000/health
  # {"status":"ok","timestamp":"..."}
  # HTTP 200
  ```
- **Frontend check:** With the backend running, opened `http://localhost:5174/frontend/` (after `python -m http.server 5174` from repo root). Kanban board shows To Do / In Progress / Done columns; **Create task** opens the create-edit modal with title, description, priority, assignee, due date, and tags fields.
- **Test command:**
  ```bash
  cd backend
  source .venv/bin/activate
  pytest tests/ -v
  python -m tests.verify_a
  ```
- **Test result:** `42 passed` (pytest). `verify_a`: all 9 Part A checks passed. No failures; none introduced by final-project work.

## CI evidence

- **Workflow file:** `.github/workflows/ci.yml`
- **Latest run link or note:** Green GitHub Actions run on `final-project` after push — all tests passed (`https://github.com/charbel12/todo-app/actions`)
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
  # HTTP 200, {"status":"ok","timestamp":"..."}
  ```
  Verified locally: image built, container ran, and `/health` returned HTTP 200.
- **Non-root check:** Dockerfile creates `appuser`, `chown`s `/app`, and sets `USER appuser` before the runtime command.
- **No-baked-secrets check:** `.dockerignore` excludes `.env`, `.env.*`, `backend/.env`, and `.venv`. Dockerfile copies only `backend/requirements.txt` and `backend/` source — no secrets file is copied into the image.

## Documentation claim-vs-reality log

| Claim checked | Evidence used | Result | Change made, if any |
|---|---|---|---|
| README says `GET /health` returns 200 with `status` and `timestamp` | `curl http://127.0.0.1:8000/health` while uvicorn was running | **Matches** — HTTP 200, JSON includes both fields | None |
| README says `pytest tests/ -v` runs 42 tests and all pass | Ran `pytest tests/ -v` from `backend/` | **Matches** — 42 passed | None |
| CI workflow runs pytest on push and pull request with no shortcuts | Green GitHub Actions run on `final-project` | **Matches** — pytest passed on push | None |
| Docker image serves `/health` on port 8000 | `docker build`, `docker run`, `curl http://localhost:8000/health` | **Matches** — HTTP 200 from container | None |
