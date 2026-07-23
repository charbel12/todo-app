from tests.helpers import valid_task_payload


def test_create_task_with_tags(client):
    response = client.post(
        "/tasks",
        json=valid_task_payload(title="API work", tags=["urgent", "backend"]),
    )
    assert response.status_code == 201
    body = response.json()
    assert body["tags"] == ["urgent", "backend"]


def test_create_task_rejects_blank_tag(client):
    response = client.post(
        "/tasks",
        json=valid_task_payload(title="Bad tags", tags=["ok", ""]),
    )
    assert response.status_code == 422


def test_create_task_without_tags_returns_201(client):
    payload = valid_task_payload()
    del payload["tags"]
    response = client.post("/tasks", json=payload)
    assert response.status_code == 201
    assert response.json()["tags"] == []


def test_create_task_deduplicates_tags(client):
    response = client.post(
        "/tasks",
        json=valid_task_payload(title="Dedup", tags=["Urgent", "urgent", "backend"]),
    )
    assert response.status_code == 201
    assert response.json()["tags"] == ["Urgent", "backend"]


def test_filter_tasks_by_tag(client):
    client.post("/tasks", json=valid_task_payload(title="One", tags=["urgent"]))
    client.post("/tasks", json=valid_task_payload(title="Two", tags=["docs"]))

    response = client.get("/tasks", params={"tag": "urgent"})
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "One"


def test_patch_tags_replaces_list(client, created_task):
    task_id = created_task["id"]
    response = client.patch(
        f"/tasks/{task_id}/tags",
        json={"tags": ["alpha", "beta"]},
    )
    assert response.status_code == 200
    assert response.json()["tags"] == ["alpha", "beta"]


def test_patch_assignee_preserves_tags(client, created_task):
    task_id = created_task["id"]
    client.patch(f"/tasks/{task_id}/tags", json={"tags": ["keep"]})
    response = client.patch(f"/tasks/{task_id}", json={"assignee": "Sam"})
    assert response.status_code == 200
    assert response.json()["tags"] == ["keep"]
    assert response.json()["assignee"] == "Sam"


def test_create_task_rejects_too_many_tags(client):
    tags = [f"tag{i}" for i in range(11)]
    response = client.post("/tasks", json=valid_task_payload(title="Too many", tags=tags))
    assert response.status_code == 422
