from datetime import date, timedelta


def valid_task_payload(**overrides) -> dict:
    future = (date.today() + timedelta(days=30)).isoformat()
    payload = {
        "title": "Seed task",
        "description": "Seed description",
        "assignee": "Dana",
        "due_date": future,
        "tags": ["work"],
    }
    payload.update(overrides)
    return payload
