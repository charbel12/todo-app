# Prompt comparison log (Module 2)

## Vague POST prompt (not applied)

```
Write a POST /tasks endpoint using FastAPI.
```

**What AI would likely miss:**
- HTTP 201 instead of 200
- Uses wrong or invented models
- Creates a second `FastAPI()` app
- Skips `response_model=TaskResponse`
- No import from `app.storage.add_task`

## Strict POST prompt (applied)

```
Attach app/models.py and app/storage.py.

Add POST /tasks to the existing app in app/main.py:
- Use TaskCreate request body and TaskResponse response model
- Call storage.add_task
- Return HTTP 201
- Do NOT create a new FastAPI app
- Do NOT add status transition validation yet (Part 2.3)
```

**What the strict prompt fixed:**
- Correct status code 201
- Reuses existing app and storage helpers
- Inspectable imports and response schema
