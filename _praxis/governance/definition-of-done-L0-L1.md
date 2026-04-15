# Definition of Done — Level 0 (Micro) & Level 1 (Small)

> This DoD applies ONLY to Level 0 and Level 1 tasks.
> For Level 2+, use `definition-of-done.md`.
> Used by: `/build:quick`, `/build:spec`
>
> **Sync alert**: This file is inlined in `AGENTS.md` for Jules compatibility. Changes here must be manually reflected in `AGENTS.md` under "Build Phase Quality Gate (DoD — Inline for Jules)".

---

## Level 0 — Micro

A Level 0 task is done when ALL 8 criteria are met:

- [ ] **Spec archived**: Spec file in `.gemini/specs/` updated with `status: completed`
- [ ] **Compiles**: Code compiles / interprets without errors
- [ ] **Formatted**: Formatter passes
- [ ] **Tests pass**: All existing tests still pass (no new tests required)
- [ ] **No secrets**: No hardcoded secrets, tokens, or credentials
- [ ] **Input safe**: User input is validated/sanitized — no eval/exec with user data
- [ ] **No sensitive data in logs**: Error messages and logs do not expose secrets or PII
- [ ] **No unbounded queries**: Data access uses pagination or explicit limits — no `SELECT *` without `LIMIT`

## Level 1 — Small

A Level 1 task is done when ALL 11 criteria are met:

- [ ] **Compiles**: Code compiles / interprets without errors
- [ ] **Formatted**: Formatter passes
- [ ] **Tests pass**: All existing tests still pass
- [ ] **No secrets**: No hardcoded secrets, tokens, or credentials
- [ ] **Test coverage**: At least 1 new or existing test covers the change
- [ ] **Linter clean**: Linter passes with zero errors
- [ ] **Input safe**: User input validated/sanitized — parameterized queries, no eval/exec with user data
- [ ] **No sensitive data in logs**: Error messages and logs do not expose secrets or PII
- [ ] **LLM output safe** *(if AI feature)*: LLM outputs validated/sanitized before rendering or downstream use
- [ ] **Efficient patterns**: No polling where events are available; caching used for repeated reads; no O(n²+) on user-scaled data without justification
- [ ] **Spec archived**: Spec file in `.gemini/specs/` updated with `status: completed`
