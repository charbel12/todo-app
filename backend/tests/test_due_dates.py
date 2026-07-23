from datetime import date, timedelta

from tests.helpers import valid_task_payload


def test_create_task_with_valid_due_date(client):
    response = client.post(
        "/tasks",
        json=valid_task_payload(title="Report", due_date="2026-12-31"),
    )
    assert response.status_code == 201
    body = response.json()
    assert body["due_date"] == "2026-12-31"
    assert body["is_overdue"] is False


def test_create_task_with_invalid_due_date_returns_422(client):
    response = client.post(
        "/tasks",
        json=valid_task_payload(title="Bad date", due_date="not-a-date"),
    )
    assert response.status_code == 422


def test_create_task_with_past_due_date_returns_422(client):
    past = (date.today() - timedelta(days=1)).isoformat()
    response = client.post(
        "/tasks",
        json=valid_task_payload(title="Already late", due_date=past),
    )
    assert response.status_code == 422


def test_create_task_without_due_date_returns_201(client):
    payload = valid_task_payload()
    del payload["due_date"]
    response = client.post("/tasks", json=payload)
    assert response.status_code == 201
    assert response.json()["due_date"] is None
    assert response.json()["is_overdue"] is False


def test_patch_due_date_updates_task(client, created_task):
    task_id = created_task["id"]
    response = client.patch(
        f"/tasks/{task_id}",
        json={"due_date": "2026-08-01"},
    )
    assert response.status_code == 200
    assert response.json()["due_date"] == "2026-08-01"


def test_patch_past_due_date_allowed_on_update(client, created_task):
    past = (date.today() - timedelta(days=2)).isoformat()
    task_id = created_task["id"]
    response = client.patch(f"/tasks/{task_id}", json={"due_date": past})
    assert response.status_code == 200
    assert response.json()["due_date"] == past
    assert response.json()["is_overdue"] is True


def test_overdue_filter_returns_only_overdue_tasks(client):
    past = (date.today() - timedelta(days=3)).isoformat()
    future = (date.today() + timedelta(days=3)).isoformat()

    late = client.post("/tasks", json=valid_task_payload(title="Late", due_date=future))
    late_id = late.json()["id"]
    client.patch(f"/tasks/{late_id}", json={"due_date": past})
    client.post("/tasks", json=valid_task_payload(title="On time", due_date=future))

    response = client.get("/tasks", params={"overdue": "true"})
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Late"
    assert tasks[0]["is_overdue"] is True


def test_done_task_with_past_due_date_is_not_overdue(client):
    past = (date.today() - timedelta(days=5)).isoformat()
    future = (date.today() + timedelta(days=5)).isoformat()
    created = client.post("/tasks", json=valid_task_payload(title="Finished late", due_date=future))
    task_id = created.json()["id"]
    client.patch(f"/tasks/{task_id}", json={"due_date": past})
    client.patch(f"/tasks/{task_id}", json={"status": "InProgress"})
    client.patch(f"/tasks/{task_id}", json={"status": "Done"})

    response = client.get("/tasks", params={"overdue": "true"})
    assert response.status_code == 200
    assert response.json() == []


def test_overdue_filter_with_no_matches_returns_empty(client):
    future = (date.today() + timedelta(days=5)).isoformat()
    client.post("/tasks", json=valid_task_payload(title="On time", due_date=future))

    response = client.get("/tasks", params={"overdue": "true"})
    assert response.status_code == 200
    assert response.json() == []


def test_combine_tag_and_overdue_filters(client):
    past = (date.today() - timedelta(days=2)).isoformat()
    future = (date.today() + timedelta(days=5)).isoformat()

    overdue_urgent = client.post(
        "/tasks",
        json=valid_task_payload(title="Late urgent", due_date=future, tags=["urgent"]),
    )
    client.patch(f"/tasks/{overdue_urgent.json()['id']}", json={"due_date": past})

    overdue_docs = client.post(
        "/tasks",
        json=valid_task_payload(title="Late docs", due_date=future, tags=["docs"]),
    )
    client.patch(f"/tasks/{overdue_docs.json()['id']}", json={"due_date": past})

    response = client.get("/tasks", params={"overdue": "true", "tag": "urgent"})
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Late urgent"


def test_break_overdue_filter_when_logic_disabled(client, monkeypatch):
    import app.storage as storage_module

    monkeypatch.setattr(storage_module, "compute_is_overdue", lambda due_date, status: False)

    past = (date.today() - timedelta(days=1)).isoformat()
    future = (date.today() + timedelta(days=1)).isoformat()
    created = client.post("/tasks", json=valid_task_payload(title="Should be overdue", due_date=future))
    client.patch(f"/tasks/{created.json()['id']}", json={"due_date": past})

    response = client.get("/tasks", params={"overdue": "true"})
    assert response.status_code == 200
    assert response.json() == []

    monkeypatch.undo()

    response = client.get("/tasks", params={"overdue": "true"})
    assert len(response.json()) == 1
