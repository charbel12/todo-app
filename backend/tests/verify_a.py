from datetime import date, timedelta

from pydantic import ValidationError

from app.models import TaskCreate, TaskPriority, TaskStatus, TaskUpdate


def expect_fail(label, fn):
    try:
        fn()
        print(f"FAIL: {label} — value was accepted but should have been rejected")
    except ValidationError:
        print(f"PASS: {label}")


def expect_ok(label, fn):
    try:
        fn()
        print(f"PASS: {label}")
    except Exception as e:
        print(f"FAIL: {label} — {e}")


def _valid_kwargs(**overrides):
    future = (date.today() + timedelta(days=30)).isoformat()
    payload = {
        "title": "Hello",
        "description": "Details",
        "assignee": "Dana",
        "due_date": future,
        "tags": ["work"],
    }
    payload.update(overrides)
    return payload


# 1. Whitespace title rejected
expect_fail("whitespace title rejected", lambda: TaskCreate(**_valid_kwargs(title=" ")))
# 2. Empty title rejected
expect_fail("empty title rejected", lambda: TaskCreate(**_valid_kwargs(title="")))
# 3. Title over 200 chars rejected
expect_fail("title > 200 chars rejected", lambda: TaskCreate(**_valid_kwargs(title="x" * 201)))
# 4. Valid payload accepted, status/priority defaults applied


def _ok_defaults():
    t = TaskCreate(**_valid_kwargs())
    assert t.status == TaskStatus.TODO
    assert t.priority == TaskPriority.MEDIUM
    assert t.description == "Details"
    assert t.assignee == "Dana"
    assert t.tags == ["work"]


expect_ok(
    "defaults applied (status=ToDo, priority=Medium) with required fields",
    _ok_defaults,
)
# 5. extra='forbid' — unknown field rejected on TaskCreate
expect_fail(
    "extra field rejected on TaskCreate",
    lambda: TaskCreate(**_valid_kwargs(made_up="value")),  # type: ignore[arg-type]
)
# 6. id NOT settable via TaskCreate
expect_fail("id rejected on TaskCreate", lambda: TaskCreate(**_valid_kwargs(id="abc")))  # type: ignore[arg-type]
# 7. created_at NOT settable via TaskUpdate
expect_fail(
    "created_at rejected on TaskUpdate",
    lambda: TaskUpdate(created_at="2025-01-01T00:00:00Z"),  # type: ignore[call-arg]
)
# 8. Invalid enum value rejected
expect_fail(
    "invalid status rejected",
    lambda: TaskCreate(**_valid_kwargs(status="Whatever")),  # type: ignore[arg-type]
)
# 9. Missing assignee rejected
expect_fail(
    "missing assignee rejected",
    lambda: TaskCreate(title="Hello", description="d", due_date="2026-12-31", tags=["a"]),  # type: ignore[call-arg]
)
print("--- Part A verifications complete ---")
