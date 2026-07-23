from tests.helpers import valid_task_payload


def test_filter_tasks_by_assignee(client):
    client.post("/tasks", json=valid_task_payload(title="A", assignee="Dana"))
    client.post("/tasks", json=valid_task_payload(title="B", assignee="Alex"))

    response = client.get("/tasks", params={"assignee": "Dana"})
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "A"
    assert tasks[0]["assignee"] == "Dana"


def test_filter_assignee_is_case_insensitive(client):
    client.post("/tasks", json=valid_task_payload(title="Case test", assignee="Dana"))

    response = client.get("/tasks", params={"assignee": "dana"})
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_combine_tag_and_assignee_filters(client):
    client.post(
        "/tasks",
        json=valid_task_payload(title="Match", assignee="Dana", tags=["urgent"]),
    )
    client.post(
        "/tasks",
        json=valid_task_payload(title="Wrong tag", assignee="Dana", tags=["docs"]),
    )
    client.post(
        "/tasks",
        json=valid_task_payload(title="Wrong assignee", assignee="Alex", tags=["urgent"]),
    )

    response = client.get("/tasks", params={"tag": "urgent", "assignee": "Dana"})
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Match"


def test_sort_tasks_by_assignee(client):
    client.post("/tasks", json=valid_task_payload(title="Zed", assignee="Zoe"))
    client.post("/tasks", json=valid_task_payload(title="Amy", assignee="Alex"))
    client.post("/tasks", json=valid_task_payload(title="Bob", assignee="Dana"))

    response = client.get("/tasks", params={"sort": "assignee"})
    assert response.status_code == 200
    titles = [task["title"] for task in response.json()]
    assert titles == ["Amy", "Bob", "Zed"]


def test_list_assignees_for_tag(client):
    client.post("/tasks", json=valid_task_payload(title="One", assignee="Dana", tags=["urgent"]))
    client.post("/tasks", json=valid_task_payload(title="Two", assignee="Alex", tags=["urgent"]))
    client.post("/tasks", json=valid_task_payload(title="Three", assignee="Sam", tags=["docs"]))

    response = client.get("/tasks/assignees", params={"tag": "urgent"})
    assert response.status_code == 200
    assert response.json() == ["Alex", "Dana"]


def test_list_all_assignees(client):
    client.post("/tasks", json=valid_task_payload(title="One", assignee="Dana"))
    client.post("/tasks", json=valid_task_payload(title="Two", assignee="Alex"))

    response = client.get("/tasks/assignees")
    assert response.status_code == 200
    assert response.json() == ["Alex", "Dana"]


def test_sort_by_assignee_with_tag_filter(client):
    client.post("/tasks", json=valid_task_payload(title="Zed", assignee="Zoe", tags=["urgent"]))
    client.post("/tasks", json=valid_task_payload(title="Amy", assignee="Alex", tags=["urgent"]))
    client.post("/tasks", json=valid_task_payload(title="Bob", assignee="Dana", tags=["docs"]))

    response = client.get("/tasks", params={"tag": "urgent", "sort": "assignee"})
    assert response.status_code == 200
    titles = [task["title"] for task in response.json()]
    assert titles == ["Amy", "Zed"]


def test_filter_assignee_with_no_matches_returns_empty(client):
    client.post("/tasks", json=valid_task_payload(title="A", assignee="Dana"))

    response = client.get("/tasks", params={"assignee": "Nobody"})
    assert response.status_code == 200
    assert response.json() == []


def test_invalid_sort_value_returns_422(client):
    response = client.get("/tasks", params={"sort": "priority"})
    assert response.status_code == 422
