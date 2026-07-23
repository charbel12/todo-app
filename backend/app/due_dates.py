from datetime import date


def compute_is_overdue(due_date: date | None, status) -> bool:
    if due_date is None:
        return False
    status_value = status.value if hasattr(status, "value") else str(status)
    if status_value == "Done":
        return False
    return due_date < date.today()


def validate_due_date_for_create(due_date: date | None) -> date:
    if due_date is None:
        raise ValueError("due_date is required")
    if due_date < date.today():
        raise ValueError("due_date cannot be in the past")
    return due_date
