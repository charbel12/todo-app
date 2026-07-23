# Reflection

I built the Task Tracker from scratch with FastAPI, Pydantic v2, and in-memory storage—no SQLAlchemy or database. Cursor helped generate the model layer, storage helpers, CRUD routes, and pytest suite. The most useful prompts attached real files and named exact verification gates (`verify_a`, transition matrix, Break Test).

Cursor guessed wrong enum names (`Pending` vs `ToDo`) and one-way status rules until I compared against the course `verify_a.py` and Module 2 transition table. Replacing our custom verification script with the course script made the contract unambiguous.

My review enforced server-side transition validation (not UI-only), `assignee=None` defaults, and the six-step matrix **200, 200, 422, 200, 422, 200**. Break Test on the transition validator proved the invalid-transition test fails when validation is removed.

The workflow was: models → `verify_a` green → storage → CRUD → business rules → pytest → frontend status labels. That order caught schema mistakes before endpoint work compounded them.
