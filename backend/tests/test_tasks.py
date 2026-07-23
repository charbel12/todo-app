from tests.helpers import valid_task_payload


def test_health_returns_200_with_timestamp(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "timestamp" in body


def test_create_task_returns_201_with_required_fields(client):
    response = client.post(
        "/tasks",
        json=valid_task_payload(
            title="New task",
            description="New description",
            assignee="Alex",
            tags=["urgent"],
        ),
    )
    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "New task"
    assert body["status"] == "ToDo"
    assert body["priority"] == "Medium"
    assert body["description"] == "New description"
    assert body["assignee"] == "Alex"
    assert body["due_date"] is not None
    assert body["tags"] == ["urgent"]
    assert body["is_overdue"] is False
    assert "created_at" in body
    assert "updated_at" in body


def test_create_task_missing_required_fields_returns_422(client):
    response = client.post("/tasks", json={})
    assert response.status_code == 422


def test_create_task_blank_title_returns_422(client):
    response = client.post("/tasks", json=valid_task_payload(title=" "))
    assert response.status_code == 422


def test_create_task_missing_assignee_returns_422(client):
    payload = valid_task_payload()
    del payload["assignee"]
    response = client.post("/tasks", json=payload)
    assert response.status_code == 422


def test_create_task_missing_tags_returns_422(client):
    response = client.post("/tasks", json=valid_task_payload(tags=[]))
    assert response.status_code == 422


def test_create_task_missing_description_returns_422(client):
    payload = valid_task_payload()
    del payload["description"]
    response = client.post("/tasks", json=payload)
    assert response.status_code == 422


def test_create_task_extra_field_returns_422(client):
    response = client.post("/tasks", json=valid_task_payload(made_up="x"))
    assert response.status_code == 422


def test_list_tasks_empty_returns_200(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks_filter_by_status(client):
    client.post("/tasks", json=valid_task_payload(title="Todo one"))
    active = client.post("/tasks", json=valid_task_payload(title="Progress"))
    active_id = active.json()["id"]
    client.patch(f"/tasks/{active_id}", json={"status": "InProgress"})

    response = client.get("/tasks", params={"status": "ToDo"})
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Todo one"


def test_list_tasks_filter_by_priority(client):
    client.post("/tasks", json=valid_task_payload(title="Low", priority="Low"))
    client.post("/tasks", json=valid_task_payload(title="High", priority="High"))

    response = client.get("/tasks", params={"priority": "High"})
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "High"


def test_get_task_by_id_found(client, created_task):
    response = client.get(f"/tasks/{created_task['id']}")
    assert response.status_code == 200
    assert response.json()["title"] == "Seed task"


def test_get_task_by_id_missing_returns_404(client):
    response = client.get("/tasks/999")
    assert response.status_code == 404


def test_patch_task_updates_fields(client, created_task):
    task_id = created_task["id"]
    response = client.patch(
        f"/tasks/{task_id}",
        json={"title": "Updated", "priority": "High", "assignee": "Sam"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Updated"
    assert body["priority"] == "High"
    assert body["assignee"] == "Sam"


def test_patch_task_missing_returns_404(client):
    response = client.patch("/tasks/999", json={"title": "Nope"})
    assert response.status_code == 404


def test_patch_blank_title_returns_422(client, created_task):
    response = client.patch(f"/tasks/{created_task['id']}", json={"title": "  "})
    assert response.status_code == 422


def test_patch_title_only_skips_transition_validation(client, created_task):
    response = client.patch(f"/tasks/{created_task['id']}", json={"title": "Renamed"})
    assert response.status_code == 200
    assert response.json()["title"] == "Renamed"


def test_status_transition_todo_to_in_progress(client, created_task):
    response = client.patch(f"/tasks/{created_task['id']}", json={"status": "InProgress"})
    assert response.status_code == 200
    assert response.json()["status"] == "InProgress"


def test_status_transition_in_progress_to_done(client, created_task):
    task_id = created_task["id"]
    client.patch(f"/tasks/{task_id}", json={"status": "InProgress"})
    response = client.patch(f"/tasks/{task_id}", json={"status": "Done"})
    assert response.status_code == 200
    assert response.json()["status"] == "Done"


def test_status_transition_todo_to_done_rejected(client, created_task):
    response = client.patch(f"/tasks/{created_task['id']}", json={"status": "Done"})
    assert response.status_code == 422


def test_status_transition_same_status_rejected(client, created_task):
    response = client.patch(f"/tasks/{created_task['id']}", json={"status": "ToDo"})
    assert response.status_code == 422


def test_status_transition_matrix(client):
    task_id = client.post("/tasks", json=valid_task_payload(title="Matrix")).json()["id"]

    assert client.patch(f"/tasks/{task_id}", json={"status": "InProgress"}).status_code == 200
    assert client.patch(f"/tasks/{task_id}", json={"status": "Done"}).status_code == 200
    assert client.patch(f"/tasks/{task_id}", json={"status": "ToDo"}).status_code == 422
    assert client.patch(f"/tasks/{task_id}", json={"status": "InProgress"}).status_code == 200
    assert client.patch(f"/tasks/{task_id}", json={"status": "InProgress"}).status_code == 422
    assert client.patch(f"/tasks/{task_id}", json={"title": "Renamed"}).status_code == 200


def test_delete_task_returns_204_empty_body(client, created_task):
    response = client.delete(f"/tasks/{created_task['id']}")
    assert response.status_code == 204
    assert response.content == b""


def test_delete_task_missing_returns_404(client):
    response = client.delete("/tasks/404")
    assert response.status_code == 404


def test_break_invalid_transition_without_validator(client, monkeypatch):
    import app.main as main_module

    def noop_validate(current, new):
        return None

    monkeypatch.setattr(main_module, "validate_status_transition", noop_validate)
    task_id = client.post("/tasks", json=valid_task_payload(title="Break")).json()["id"]
    response = client.patch(f"/tasks/{task_id}", json={"status": "Done"})
    assert response.status_code == 200

    monkeypatch.undo()
    task_id2 = client.post("/tasks", json=valid_task_payload(title="Guard")).json()["id"]
    assert client.patch(f"/tasks/{task_id2}", json={"status": "Done"}).status_code == 422
