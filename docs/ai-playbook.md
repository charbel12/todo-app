# Personal AI Playbook

*One page. Rules I actually use on this project — not a generic policy.*

## When I reach for AI first

- **Boilerplate with a clear contract** — Pydantic models, pytest fixtures, FastAPI route stubs when I attach `models.py`, `storage.py`, and the behavior contract.
- **Repetitive test cases** — CRUD and filter tests that follow the same Arrange / Act / Assert shape.
- **Docs and release artifacts** — README sections, `AGENTS.md`, CI/Docker scaffolds that I will verify with real commands afterward.
- **"Compare these two approaches"** — e.g. vague vs strict prompts (`docs/prompt-comparison.md`).

## When I do not reach for AI first

- **Status transitions and enum names** — AI often invents `Pending` / `Active`; I read `verify_a.py` and the transition matrix first.
- **Security-sensitive changes** — auth, CORS in production, secret handling. I inspect the diff manually.
- **When I need to learn the system** — early in a module, I read existing code before asking AI to rewrite it.
- **Final submission scope** — the brief says protect the app; I do not ask AI to refactor working code for the final project.

## My non-negotiables

- No real secrets or personal data in prompts or commits.
- No `continue-on-error`, skipped tests, or `|| true` in CI to fake green builds.
- No new product features on the final branch unless the course explicitly allows it.
- If I cannot explain a changed line, it does not ship.

## My review rules

1. Read the diff file-by-file; reject drive-by edits outside the task.
2. Run the verification gate named in the task (`verify_a`, `pytest`, `curl /health`, `docker build`).
3. Grade AI findings: **Useful / Noise / Wrong** for code review; **Valid / False Positive / Noise** for security.
4. Log rejections and corrections in `docs/final-ai-review.md` or `docs/correction-log.md`.

## What I am still figuring out

- How much to automate security scans in CI without false positives on a course-sized app.
- When a team should standardize on `AGENTS.md` vs per-repo README guardrails.
- Best way to keep AI playbook rules short enough that I actually re-read them before merging.

## Decision Card

| Situation | My rule |
|-----------|---------|
| **New feature** | Check course scope and behavior contract first; attach acceptance tests to the prompt. |
| **Code review** | Grade each AI comment; keep only what I verified. |
| **Debugging** | Reproduce with a failing test or curl, then ask AI with the exact error output. |
| **Infrastructure** | CI/Docker must run the same commands as README; no shortcuts. |
| **Never paste** | Secrets, `.env`, tokens, real user data. |
| **Personal rule** | **Course scripts win** — if AI disagrees with `verify_a.py`, the script wins until I understand why. |
