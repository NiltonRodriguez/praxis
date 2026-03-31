# Definition of Done — Level 0 (Micro) & Level 1 (Small)

> This DoD applies ONLY to Level 0 and Level 1 tasks.
> For Level 2+, use `definition-of-done.md`.
> Used by: `/build:quick`, `/build:spec`

---

## Level 0 — Micro

A Level 0 task is done when ALL 4 criteria are met:

- [ ] **Compiles**: Code compiles / interprets without errors
- [ ] **Formatted**: Formatter passes (Black+isort / Prettier)
- [ ] **Tests pass**: All existing tests still pass (no new tests required)
- [ ] **No secrets**: No hardcoded secrets, tokens, or credentials

## Level 1 — Small

A Level 1 task is done when ALL 7 criteria are met:

- [ ] **Compiles**: Code compiles / interprets without errors
- [ ] **Formatted**: Formatter passes (Black+isort / Prettier)
- [ ] **Tests pass**: All existing tests still pass
- [ ] **No secrets**: No hardcoded secrets, tokens, or credentials
- [ ] **Test coverage**: At least 1 new or existing test covers the change
- [ ] **Linter clean**: Linter passes with zero errors (Ruff / ESLint)
- [ ] **Spec archived**: Spec file in `.gemini/specs/` updated with `status: completed`
