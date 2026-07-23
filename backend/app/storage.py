from datetime import datetime, timezone

from app.due_dates import compute_is_overdue
from app.models import TaskCreate, TaskPriority, TaskResponse, TaskStatus, TaskUpdate
from app.sorting import TaskSort, sort_tasks

_tasks: dict[int, TaskResponse] = {}
_next_id = 1


def _now() -> datetime:
    return datetime.now(timezone.utc)


def add_task(payload: TaskCreate) -> TaskResponse:
    global _next_id
    now = _now()
    task = TaskResponse(
        id=_next_id,
        title=payload.title,
        description=payload.description,
        status=TaskStatus.TODO,
        priority=payload.priority,
        assignee=payload.assignee,
        due_date=payload.due_date,
        tags=payload.tags,
        created_at=now,
        updated_at=now,
    )
    _tasks[_next_id] = task
    _next_id += 1
    return task


def get_all_tasks(
    status: TaskStatus | None = None,
    priority: TaskPriority | None = None,
    overdue: bool | None = None,
    tag: str | None = None,
    assignee: str | None = None,
    sort_by: TaskSort | None = None,
) -> list[TaskResponse]:
    tasks = list(_tasks.values())
    if status is not None:
        tasks = [task for task in tasks if task.status == status]
    if priority is not None:
        tasks = [task for task in tasks if task.priority == priority]
    if overdue is True:
        tasks = [task for task in tasks if compute_is_overdue(task.due_date, task.status)]
    if tag is not None:
        needle = tag.strip().casefold()
        if needle:
            tasks = [
                task
                for task in tasks
                if any(existing.casefold() == needle for existing in task.tags)
            ]
    if assignee is not None:
        needle = assignee.strip().casefold()
        if needle:
            tasks = [
                task
                for task in tasks
                if task.assignee is not None and task.assignee.casefold() == needle
            ]
    return sort_tasks(tasks, sort_by)


def list_assignees(tag: str | None = None) -> list[str]:
    tasks = get_all_tasks(tag=tag)
    names = {task.assignee for task in tasks if task.assignee}
    return sorted(names, key=str.casefold)


def get_task_by_id(task_id: int) -> TaskResponse | None:
    return _tasks.get(task_id)


def update_task(task_id: int, payload: TaskUpdate) -> TaskResponse | None:
    existing = _tasks.get(task_id)
    if existing is None:
        return None

    data = existing.model_dump(exclude_computed_fields=True)
    updates = payload.model_dump(exclude_unset=True)
    data.update(updates)
    data["updated_at"] = _now()
    updated = TaskResponse(**data)
    _tasks[task_id] = updated
    return updated


def update_task_tags(task_id: int, tags: list[str]) -> TaskResponse | None:
    existing = _tasks.get(task_id)
    if existing is None:
        return None

    data = existing.model_dump(exclude_computed_fields=True)
    data["tags"] = tags
    data["updated_at"] = _now()
    updated = TaskResponse(**data)
    _tasks[task_id] = updated
    return updated


def delete_task(task_id: int) -> bool:
    if task_id not in _tasks:
        return False
    del _tasks[task_id]
    return True


def _reset() -> None:
    global _next_id
    _tasks.clear()
    _next_id = 1
