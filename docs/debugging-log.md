# Debugging log

## Issue 1: Wrong status enum vs course verify_a
**Symptom:** `verify_a` failed on defaults (`TaskStatus.TODO` not found).
**Fix:** Renamed enums to `ToDo`, `InProgress`, `Done`; set `assignee=None` default.
**Result:** All 8 `verify_a` checks PASS.

## Issue 2: Transition matrix mismatch
**Symptom:** Tests expected one-way Kanban; Module 2 allows Done→InProgress.
**Fix:** Rewrote `business_rules.py` with course `VALID_TRANSITIONS` frozenset; reject same-status.
**Result:** Matrix returns 200, 200, 422, 200, 422, 200.

## Issue 3: Frontend column labels
**Symptom:** UI used Pending/Active; API returns ToDo/InProgress.
**Fix:** Updated `frontend/index.html` and `app.js` column mapping.
**Result:** Cards render in correct columns.

## Issue 4: Break Test — transition validator
**Symptom:** Needed proof tests protect behavior.
**Fix:** Monkeypatched `validate_status_transition` in `app.main`; invalid ToDo→Done returned 200.
**Result:** Restored validator; test expects 422 again.

## Issue 5: Break Test — blank title (manual)
**Symptom:** Pydantic v2 ignores monkeypatch on `title_not_blank` in pytest.
**Fix:** Comment out validator in `app/models.py`, run `test_create_task_blank_title_returns_422` → FAIL; restore → PASS.
