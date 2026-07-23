from enum import Enum

from app.models import TaskResponse


class TaskSort(str, Enum):
    ASSIGNEE = "assignee"


def sort_tasks(tasks: list[TaskResponse], sort_by: TaskSort | None) -> list[TaskResponse]:
    if sort_by is None:
        return tasks
    if sort_by == TaskSort.ASSIGNEE:
        return sorted(
            tasks,
            key=lambda task: (
                task.assignee is None,
                (task.assignee or "").casefold(),
                task.title.casefold(),
            ),
        )
    return tasks
