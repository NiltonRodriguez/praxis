# Spec: {SPEC-NNN} — {Title}

> **Level**: {0 — Micro / 1 — Small}
> **Date**: {YYYY-MM-DD}
> **Status**: {draft / in_progress / completed}
> **File**: `.gemini/specs/{SPEC-NNN}.md`
>
> ⚠️ For Level 2+, use `_praxis/templates/story.md` with full AI Implementation Spec.

---

## What and Why

{REQUIRED — 1-2 sentences: what changes and why it is necessary.}

## Affected Files

<!-- Level 0: max 1 file. Level 1: max 3 files. -->

| File Path | Layer | What Changes |
|-----------|-------|-------------|
| `{exact/path/to/file.ext}` | {model / service / router / component / config / test} | {what changes} |

## Affected Dependencies

<!-- Files that import or depend on the affected files above. The full project test suite validates these are not broken. -->

- `{path/to/dependent.ext}` — {imports/uses affected file because...}

## Technical Context

<!-- Keep it brief. Just enough for the implementing agent to make correct decisions. -->

- **Architecture pattern**: {e.g., layered (router → service → repository), hexagonal (adapter → port → use case → domain), clean architecture, DDD}
- **Key constraints**: {e.g., must use existing UserService, response format is JSON:API, auth required}
- **Related code**: {e.g., similar pattern exists in `path/to/similar.ext`}

## Acceptance Criteria

- [ ] **AC-1**: Given {precondition}, when {action}, then {expected result}
- [ ] **AC-2**: Given {precondition}, when {action}, then {expected result} *(Level 1 only)*
- [ ] **AC-3**: Given {precondition}, when {action}, then {expected result} *(Level 1 only)*

## Edge Cases *(Level 1 only)*

<!-- Level 0: skip this section. Level 1: at least 1-2 edge cases. -->

| Scenario | Input | Expected Behavior |
|----------|-------|-------------------|
| {e.g., Empty input} | `{null / "" / missing}` | {e.g., Return 400 with validation error} |
| {e.g., Not found} | `{valid format, no record}` | {e.g., Return 404} |

## Security Quick-Check

<!-- Verify these before marking complete. Mark N/A where not applicable. -->

- [ ] No hardcoded secrets, tokens, API keys, or connection strings
- [ ] User input is validated/sanitized before use
- [ ] No `eval()`, `exec()`, or dynamic code execution with user data
- [ ] Parameterized queries used (no string concatenation for SQL/NoSQL)
- [ ] Sensitive data not logged or exposed in error messages
- [ ] *(If AI/LLM feature)* LLM outputs are validated before rendering or executing

## Verification

```bash
# Command(s) to verify the change works
{e.g., pytest tests/unit/test_module.py -v}
```

## Definition of Done

### Level 0 — Micro
- [ ] Code compiles / interprets without errors
- [ ] Formatter passes
- [ ] **Full project test suite passes** (all existing tests still pass)
- [ ] No hardcoded secrets or credentials
- [ ] Security Quick-Check above is all PASS or N/A

### Level 1 — Small *(all Level 0 criteria plus):*
- [ ] At least 1 new or existing test covers the change
- [ ] Linter clean — zero errors
- [ ] Edge cases from table above are handled in code
- [ ] Efficient patterns used (no polling where events available; caching for repeated reads)
- [ ] Spec status updated to `completed` in `.gemini/specs/`

## Escalation Triggers

Escalate to Level 2+ (`/plan:brief`) if during implementation any of these occur:
- More than 3 files need modification
- A public API contract, database schema, or shared interface must change
- A new external dependency is required
- The change introduces a new architectural component
