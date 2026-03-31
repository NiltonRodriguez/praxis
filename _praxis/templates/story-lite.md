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

- `{exact/path/to/file.ext}` — {what changes in this file}

## Acceptance Criteria

- [ ] **AC-1**: Given {precondition}, when {action}, then {expected result}
- [ ] **AC-2**: Given {precondition}, when {action}, then {expected result} *(Level 1 only)*
- [ ] **AC-3**: Given {precondition}, when {action}, then {expected result} *(Level 1 only)*

## Verification

```bash
# Command(s) to verify the change works
{e.g., pytest tests/unit/test_module.py -v}
```

## Escalation Triggers

Escalate to Level 2+ (`/plan:brief`) if during implementation any of these occur:
- More than 3 files need modification
- A public API contract, database schema, or shared interface must change
- A new external dependency is required
- The change introduces a new architectural component
