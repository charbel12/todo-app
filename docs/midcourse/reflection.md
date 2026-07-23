# Reflection

For the mid-course Task Tracker I used Cursor Agent as the primary AI coding assistant, with terminal commands to run uvicorn, pytest, and a simple HTTP server for the frontend. The app builds on the Module 2 baseline: FastAPI, Pydantic v2 models, in-memory storage, and a vanilla JavaScript Kanban UI—no SQLAlchemy, database, or authentication.

I chose **due dates + overdue filter** and **tags / labels** because both are small enough to finish end-to-end while staying visible in the UI and easy to test. Due dates add a clear backend rule (`is_overdue` derived from date and status). Tags add validation and filtering without introducing a separate persistence layer.

AI helped most when I wrote constrained prompts with acceptance criteria—for example, specifying `is_overdue` on the API response, `GET /tasks?overdue=true`, tag chip rendering, and the exact pytest cases I needed. Cursor generated the model extensions, storage filters, and frontend modal changes quickly once the contract was explicit.

AI slowed me down when prompts were vague or when generated docs described features that were not yet in code. Early drafts referenced `/api/tasks`, old status names (`Pending`/`Active`), and test files that did not exist. I corrected those by aligning documentation with the real `/tasks` routes and the Module 2 status enum (`ToDo`, `InProgress`, `Done`).

My review changed the result in three important places. First, I kept overdue computation on the API side so filters and pytest stay consistent instead of duplicating logic in the browser. Second, I rejected a separate tags table in favor of a validated list on the task model, which matches course scope. Third, I pointed the frontend at `127.0.0.1:8000` after discovering another service on `localhost:8000` during manual testing.

The workflow was: baseline tests green → mini-ADR → Feature 1 backend/tests/UI → Feature 2 backend/tests/UI → full pytest → documentation. Break tests on overdue logic and blank-tag validation confirmed the tests actually guard behavior. That matches what the course asks for—using AI to move faster while remaining accountable for the final design, tests, and submission artifacts.
