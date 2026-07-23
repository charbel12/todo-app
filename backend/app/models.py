from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator

from app.due_dates import compute_is_overdue, validate_due_date_for_create
from app.tags_util import normalize_tags, require_tags


class TaskStatus(str, Enum):
    TODO = "ToDo"
    IN_PROGRESS = "InProgress"
    DONE = "Done"


class TaskPriority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


def _strip_required(value: str, field_name: str) -> str:
    stripped = value.strip()
    if not stripped:
        raise ValueError(f"{field_name} cannot be blank")
    return stripped


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=1000)
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    assignee: str = Field(min_length=1, max_length=120)
    due_date: date
    tags: list[str] = Field(min_length=1)

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, value: str) -> str:
        return _strip_required(value, "title")

    @field_validator("description")
    @classmethod
    def description_not_blank(cls, value: str) -> str:
        return _strip_required(value, "description")

    @field_validator("assignee")
    @classmethod
    def assignee_not_blank(cls, value: str) -> str:
        return _strip_required(value, "assignee")

    @field_validator("due_date")
    @classmethod
    def due_date_valid_on_create(cls, value: date) -> date:
        return validate_due_date_for_create(value)

    @field_validator("tags", mode="before")
    @classmethod
    def validate_tags(cls, value: list[str] | None) -> list[str]:
        return require_tags(value)


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, min_length=1, max_length=1000)
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    assignee: str | None = Field(default=None, min_length=1, max_length=120)
    due_date: date | None = None
    tags: list[str] | None = None

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _strip_required(value, "title")

    @field_validator("description")
    @classmethod
    def description_not_blank(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _strip_required(value, "description")

    @field_validator("assignee")
    @classmethod
    def assignee_not_blank(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _strip_required(value, "assignee")

    @field_validator("tags", mode="before")
    @classmethod
    def validate_tags(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        return require_tags(value)


class TaskTagsUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tags: list[str] = Field(min_length=1)

    @field_validator("tags", mode="before")
    @classmethod
    def validate_tags(cls, value: list[str] | None) -> list[str]:
        return require_tags(value)


class TaskResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: int
    title: str
    description: str
    status: TaskStatus
    priority: TaskPriority
    assignee: str
    due_date: date
    tags: list[str] = Field(min_length=1)
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def is_overdue(self) -> bool:
        return compute_is_overdue(self.due_date, self.status)
