# Reflection

For the mid-course Task Tracker I used Cursor Agent as the primary AI coding assistant, with terminal commands to run uvicorn, pytest, and a simple HTTP server for the frontend. The app builds on the Module 2 baseline: FastAPI, Pydantic v2 models, in-memory storage, and a vanilla JavaScript Kanban UI—no SQLAlchemy, database, or authentication.

I chose three scoped features: **due dates + overdue filter**, **tags / labels**, and **sort / filter by assignee** (linked to the tag filter bar). Due dates add a clear backend rule (`is_overdue` derived from date and status). Tags add validation and filtering without a separate persistence layer. Assignee sort/filter extends the same filter UI with combined `?tag=` + `?assignee=` queries and `GET /tasks/assignees?tag=` suggestions.

AI helped most when I wrote constrained prompts with acceptance criteria—for example, specifying `is_overdue` on the API response, `GET /tasks?overdue=true`, tag chip rendering, assignee sort order, and the exact pytest cases I needed. Cursor generated model extensions, storage filters, and frontend changes quickly once the contract was explicit.

AI slowed me down when prompts were vague or when generated docs described features that were not yet in code. Early drafts referenced `/api/tasks`, old status names (`Pending`/`Active`), and test files that did not exist. I corrected those by aligning documentation with the real `/tasks` routes and the Module 2 status enum (`ToDo`, `InProgress`, `Done`).

My review changed the result in four important places. First, I kept overdue computation on the API side so filters and pytest stay consistent. Second, I rejected a separate tags table in favor of a validated list on the task model. Third, I linked assignee suggestions to the active tag filter so the UI stays coherent. Fourth, I made all create-form fields required on both backend and frontend—title, description, assignee, due date, and at least one tag—with past due dates rejected on create but allowed on update.

The workflow was: baseline tests green → mini-ADR → Feature 1 → Feature 2 → Feature 3 → required-field validation → full pytest → documentation. Break tests on overdue logic, blank-tag validation, and status transitions confirmed the tests guard real behavior. That matches what the course asks for—using AI to move faster while remaining accountable for the final design, tests, and submission artifacts.
