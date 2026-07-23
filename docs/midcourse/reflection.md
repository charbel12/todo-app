# Reflection

For the mid-course Task Tracker I used Cursor Agent as the primary AI coding assistant, with terminal commands to run uvicorn, pytest, and a simple HTTP server for the frontend. The app builds on the Module 2 baseline: FastAPI, Pydantic v2 models, in-memory storage, and a vanilla JavaScript Kanban UI—no SQLAlchemy, database, or authentication.

I chose two scoped features from the approved list: **due dates + overdue filter** and **tags / labels**. Due dates add a clear backend rule (`is_overdue` derived from date and status) plus optional validation that rejects past dates on create. Tags add validation and filtering without a separate persistence layer.

AI helped most when I wrote constrained prompts with acceptance criteria—for example, specifying `is_overdue` on the API response, `GET /tasks?overdue=true`, tag chip rendering, and the exact pytest cases I needed. Cursor generated model extensions, storage filters, and frontend changes quickly once the contract was explicit.

AI slowed me down when prompts were vague or when generated docs described features that were not yet in code. Early drafts referenced `/api/tasks`, old status names (`Pending`/`Active`), and test files that did not exist. I corrected those by aligning documentation with the real `/tasks` routes and the Module 2 status enum (`ToDo`, `InProgress`, `Done`).

My review changed the result in three important places. First, I kept overdue computation on the API side so filters and pytest stay consistent. Second, I rejected a separate tags table in favor of a validated list on the task model. Third, after instructor feedback I removed an out-of-scope assignee sort/filter feature and restored optional `due_date`, `tags`, and `assignee` on create—while keeping past-due validation when a due date is provided, since creating an already-expired task would be a logical bug tied directly to the overdue feature.

The workflow was: baseline tests green → mini-ADR → Feature 1 → Feature 2 → full pytest → documentation. Break tests on overdue logic, blank-tag validation, and status transitions confirmed the tests guard real behavior. That matches what the course asks for—using AI to move faster while remaining accountable for the final design, tests, and submission artifacts.
