# Spec: {SPEC-NNN} — {Title}

> **Level**: {0 — Micro / 1 — Small}
> **Date**: {YYYY-MM-DD}
> **Status**: {draft / in_progress / completed}
> **File**: `.gemini/specs/{SPEC-NNN}.md`
>
> ⚠️ For Level 2+, use `_praxis/templates/story.md` (embedded REASONS at L2) or
> `_praxis/templates/reasons-canvas.md` (linked from story.md at L3+).

---

> **Slim REASONS Canvas** (L0 / L1).
> Sections below are a tighter form of the full canvas in `reasons-canvas.md`:
> R, E, O, Safeguards stay; A and S collapse into a single line; N is inherited from
> project Norms (no per-spec list at this tier).

## R — Requirements

**What and why** *(REQUIRED — 1-2 sentences):*
{What changes and why it is necessary.}

**Acceptance Criteria:**
- [ ] **AC-1**: Given {precondition}, when {action}, then {expected result}
- [ ] **AC-2**: *(Level 1 only)* Given {precondition}, when {action}, then {expected result}
- [ ] **AC-3**: *(Level 1 only)* Given {precondition}, when {action}, then {expected result}

## E — Entities

<!-- Field-level for L0 (1 file usually = 1 entity touched). Skip if no entity touched. -->

| Entity | Field | Type | Constraint | Notes |
|---|---|---|---|---|
| {Entity} | {field} | {type} | {required, unique} | {default} |

## Approach & Files *(A + S collapsed)*

<!-- Level 0: max 1 file. Level 1: max 3 files. -->

- **Pattern / fit:** {e.g., layered (router → service → repository); follow existing pattern in `path/to/similar.ext`}

| File Path | Layer | What Changes |
|---|---|---|
| `{exact/path/to/file.ext}` | {model / service / router / component / config / test} | {what changes} |

**Affected dependencies** (full test suite validates these):
- `{path/to/dependent.ext}` — {imports affected file because...}

## O — Operations

<!-- One per touched function. Stay tight. -->

### `{function_name}({params}) -> {return}`
**File:** `{path}`
**Body:**
```
1. {step}
2. {step}
3. {step / return}
```

## Safeguards *(security + edge cases)*

**Security quick-check** (verify before completing — mark N/A where not applicable):
- [ ] No hardcoded secrets, tokens, API keys, or connection strings
- [ ] User input is validated/sanitized before use
- [ ] No `eval()`, `exec()`, or dynamic code execution with user data
- [ ] Parameterized queries used (no string concatenation for SQL/NoSQL)
- [ ] Sensitive data not logged or exposed in error messages
- [ ] *(If AI/LLM feature)* LLM outputs are validated before rendering or executing

**Edge cases** *(Level 1 only — at least 1-2):*

| Scenario | Input | Expected Behavior |
|---|---|---|
| {Empty input} | `null / "" / missing` | {Return 400 with validation error} |
| {Not found} | {valid format, no record} | {Return 404} |

---

## Verification

```bash
# Commands to verify the change works
{e.g., pytest tests/unit/test_module.py -v}
```

## Definition of Done

### Level 0 — Micro
- [ ] Code compiles / interprets without errors
- [ ] Formatter passes
- [ ] **Full project test suite passes** (all existing tests still pass)
- [ ] No hardcoded secrets or credentials
- [ ] Safeguards security quick-check above is all PASS or N/A
- [ ] All Operations honored

### Level 1 — Small *(all Level 0 criteria plus):*
- [ ] At least 1 new or existing test covers the change
- [ ] Linter clean — zero errors
- [ ] Edge cases from Safeguards table are handled in code
- [ ] Efficient patterns used (no polling where events available; caching for repeated reads)
- [ ] Spec status updated to `completed` in `.gemini/specs/`

## Escalation Triggers

Escalate to Level 2+ (`/plan:brief`) if during implementation any of these occur:
- More than 3 files need modification
- A public API contract, database schema, or shared interface must change
- A new external dependency is required
- The change introduces a new architectural component
