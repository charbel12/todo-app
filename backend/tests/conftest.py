import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import _reset
from tests.helpers import valid_task_payload


@pytest.fixture(autouse=True)
def reset_storage():
    _reset()
    yield
    _reset()


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def created_task(client):
    response = client.post("/tasks", json=valid_task_payload())
    assert response.status_code == 201
    return response.json()
