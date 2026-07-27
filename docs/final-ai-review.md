# Final AI Review and Ownership Evidence

## AGENTS.md guardrails

- Repo-specific stack and commands included: **yes** — FastAPI/Pydantic/vanilla JS, paths under `backend/` and `frontend/`, pytest and Docker commands
- Docs-first/read-first guardrail included: **yes** — points to README, behavior contract, testing guide, and release evidence before code changes
- Unexpected app/frontend edits rule included: **yes** — minimal diffs only, must document in this file

## AI code review mini-log

**File reviewed:** `Dockerfile` (new for final project)

| AI comment | Grade: Useful / Noise / Wrong | Reason | Verification or decision |
|---|---|---|---|
| "Use a multi-stage build to shrink the image" | **Noise** | Course app is tiny; single-stage `python:3.12-slim` is simpler and easier to explain | Kept single-stage Dockerfile; image size is not a grading requirement |
| "Run uvicorn with `--reload` in Docker for development" | **Wrong** | Reload is for local dev only; production-like containers should use a stable process | Used `CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]` without `--reload` |
| "Add a non-root USER for the container" | **Useful** | Reduces container escape risk; matches final-project Docker safety checklist | Added `appuser`, `chown -R appuser:appuser /app`, and `USER appuser` after install steps |

## AI security mini-review

Read-only review of `backend/app/main.py`, `frontend/app.js`, and `Dockerfile`.

| Finding | File evidence | Grade: Valid / False Positive / Noise | Reason | Next action |
|---|---|---|---|---|
| CORS allows all origins by default (`CORS_ALLOW_ORIGINS` defaults to `*`) | `backend/app/main.py` lines 38–44 | **Valid** (low severity) | Any website could call the API from a browser if the backend is exposed | Acceptable for local/course scope; document that production would restrict origins |
| API has no authentication | `backend/app/main.py` — all routes open | **False Positive** | Course scope explicitly excludes auth; in-memory demo app | No change — out of scope for final project |
| Frontend uses `innerHTML` for task cards | `frontend/app.js` lines 104, 127 | **False Positive** | User-controlled fields pass through `escapeHtml()` before insertion | Verified `escapeHtml` is applied to title, status, description, tags, assignee, due date |
| `.env` could be baked into Docker image | `Dockerfile`, `.dockerignore` | **Valid** (prevented) | Secrets in images are a common mistake | `.dockerignore` excludes `.env` and `.env.*`; Dockerfile never copies env files |

## Manual security check

I manually traced data flow from the create-task form to the DOM: title, description, assignee, tags, and due date all go through `escapeHtml()` before `innerHTML` assignment. I also confirmed `.gitignore` and `.dockerignore` both exclude `.env`, and that `load_dotenv()` in `main.py` only reads a local file at runtime — nothing secret is committed or copied into the image. No new XSS or secret-leak issues beyond the known open CORS default.

## One AI output I rejected or corrected

During the mid-course project, AI suggested status enum values `Pending`, `Active`, `Done`. I rejected that and corrected to course values `ToDo`, `InProgress`, `Done` after comparing against `backend/tests/verify_a.py`. I also rejected a one-way Kanban transition rule and replaced it with the Module 2 matrix (including Done → InProgress reopen). Evidence: `docs/correction-log.md`.

For the final project, I rejected adding `--reload` to the Docker `CMD` (see code review log above) because the container should behave like a stable release artifact, not a dev server.

## Three AI usage rules

1. **Never paste:** credentials, `.env` values, API tokens, production logs, or real personal/customer data into AI tools or the repo.
2. **Always verify:** run `pytest tests/ -v`, hit `GET /health`, and read the diff before accepting AI-generated CI, Docker, or app changes.
3. **Record AI contributions by:** grading each suggestion (Useful / Noise / Wrong or Valid / False Positive / Noise) with file evidence and the decision I made.

## Ownership statement

I built and maintained this Task Tracker across the course modules and understand the status transition rules, due-date validation, tag normalization, and test suite. For the final project I added CI, Docker, and documentation myself, ran the tests and health check locally, and graded AI suggestions rather than accepting them blindly. The correction log and this review show where I overrode AI output when it conflicted with `verify_a.py` or course scope. I am comfortable submitting this repository as my own work because I can explain every file, command, and config choice in it.
