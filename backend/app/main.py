import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# Allow `python app/main.py` or `python main.py` from inside app/
_BACKEND_ROOT = Path(__file__).resolve().parent.parent
if str(_BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(_BACKEND_ROOT))

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware

from app.business_rules import validate_status_transition
from app.models import (
    TaskCreate,
    TaskPriority,
    TaskResponse,
    TaskStatus,
    TaskTagsUpdate,
    TaskUpdate,
)
from app.storage import (
    add_task,
    delete_task,
    get_all_tasks,
    get_task_by_id,
    list_assignees,
    update_task,
    update_task_tags,
)
from app.sorting import TaskSort

load_dotenv()


def create_app() -> FastAPI:
    app = FastAPI(title="Task Tracker API", version="0.3.0")
    origins = os.getenv("CORS_ALLOW_ORIGINS", "*").split(",")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    def health_check() -> dict[str, str]:
        return {
            "status": "ok",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    @app.get("/tasks", response_model=list[TaskResponse])
    def list_tasks(
        status_filter: TaskStatus | None = Query(default=None, alias="status"),
        priority: TaskPriority | None = Query(default=None),
        overdue: bool | None = Query(default=None),
        tag: str | None = Query(default=None),
        assignee: str | None = Query(default=None),
        sort: TaskSort | None = Query(default=None),
    ) -> list[TaskResponse]:
        return get_all_tasks(
            status=status_filter,
            priority=priority,
            overdue=overdue,
            tag=tag,
            assignee=assignee,
            sort_by=sort,
        )

    @app.get("/tasks/assignees", response_model=list[str])
    def read_assignees(tag: str | None = Query(default=None)) -> list[str]:
        return list_assignees(tag=tag)

    @app.get("/tasks/{task_id}", response_model=TaskResponse)
    def read_task(task_id: int) -> TaskResponse:
        task = get_task_by_id(task_id)
        if task is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="task_not_found")
        return task

    @app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
    def create_task(payload: TaskCreate) -> TaskResponse:
        return add_task(payload)

    @app.patch("/tasks/{task_id}", response_model=TaskResponse)
    def patch_task(task_id: int, payload: TaskUpdate) -> TaskResponse:
        existing = get_task_by_id(task_id)
        if existing is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="task_not_found")

        if payload.status is not None:
            try:
                validate_status_transition(existing.status, payload.status)
            except ValueError as exc:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=str(exc),
                ) from exc

        updated = update_task(task_id, payload)
        assert updated is not None
        return updated

    @app.patch("/tasks/{task_id}/tags", response_model=TaskResponse)
    def patch_task_tags(task_id: int, payload: TaskTagsUpdate) -> TaskResponse:
        existing = get_task_by_id(task_id)
        if existing is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="task_not_found")

        updated = update_task_tags(task_id, payload.tags)
        assert updated is not None
        return updated

    @app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
    def remove_task(task_id: int) -> None:
        deleted = delete_task(task_id)
        if not deleted:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="task_not_found")

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("app.main:app", host=host, port=port, reload=True)