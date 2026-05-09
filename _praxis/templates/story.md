---
story_id: "STORY-NNN"
epic: "{epic-name}"
priority: "{Must | Should | Could}"
effort: "{XS | S | M | L | XL}"
sprint: "{N}"
source_requirements: ["FR-NNN", "NFR-NNN"]
dependencies: ["STORY-NNN"]

# Canvas mode — resolved by Scrum Master from project.level (see _praxis/helpers.md#canvas-location-resolution).
# At L2: canvas is embedded in this file (sections below).
# At L3/L4: canvas is at the path in `canvas_path` and the REASONS sections below are NOT rendered.
canvas_mode: "embedded"      # "embedded" (L2) | "linked" (L3/L4)
canvas_path: null            # set when canvas_mode == "linked": _praxis-output/stories/epics/{epic}/canvases/STORY-NNN-canvas.md
canvas_version: 1
approved_by: null            # binding HITL signature (Gate 6)
approved_at: null
---

# Story: {STORY-NNN} — {Title}

**Epic**: {Epic Name}
**Source Requirements**: {FR-NNN, FR-NNN}
**Priority**: {Must / Should / Could}
**Effort**: {XS / S / M / L / XL}
**Sprint**: {Sprint number}

---

## Dependencies

- {STORY-NNN}: {why depends}

## Blast Radius (summary)

> Full blast-radius detail lives in §S — Structure (embedded canvas) or in the linked canvas at `canvas_path`.

| Affected file | Dependents | Risk |
|---|---|---|
| `{path}` | `{dependent}` | {Low / Medium / High} |

---

> **Tier-mode rendering.**
> When `canvas_mode: embedded` (L2 — single-file authoring), the REASONS Canvas sections below are populated.
> When `canvas_mode: linked` (L3/L4 — versioned-artifact authoring), the REASONS sections below are **omitted**;
> the canvas lives at `canvas_path` (see `_praxis/templates/reasons-canvas.md` for its structure) and `/build:story` resolves it via `_praxis/helpers.md#canvas-location-resolution`.

---

## R — Requirements *(embedded mode only)*

**Description.**
As a **{role}**, I want to **{action}**, so that **{benefit}**.

**Acceptance Criteria** (Given / When / Then):

### AC-1: {Criterion title}
```
Given {precondition}
When {action}
Then {expected result}
```

### AC-2: {Error case}
```
Given {precondition}
When {invalid action}
Then {error response with message}
```

**Definition of Done** (per SPDD Step 2):
- [ ] All ACs verified by automated tests
- [ ] {Specific testable scenario}
- [ ] Operations honored (each entry in §O implemented)
- [ ] No Safeguards (§Safeguards) violated
- [ ] Code compiles, formats, lints, type-checks
- [ ] Cyclomatic complexity ≤10 per function
- [ ] Full project test suite passes
- [ ] Architecture pattern followed
- [ ] No hardcoded secrets

---

## E — Entities *(embedded mode only)*

> Domain model — defined BEFORE §A and §O (Abstraction-First).

| Entity | Field | Type | Constraints | Notes |
|---|---|---|---|---|
| {Entity} | {field} | {type} | {required, unique, FK} | {default, index} |

**Relationships:**
```
{Entity A} ──(1:n)──► {Entity B}
```

**Invariants:**
- {Domain invariant}

---

## A — Approach *(embedded mode only)*

{Strategic direction in one paragraph: which architectural style, which patterns, which subsystems are touched.}

**Patterns referenced** (JIT — load from `knowledge-base.md`):
- {Pattern name} — `@_praxis/guidelines/design-patterns.md#...`

**Out of scope.** {What this story does NOT do.}

---

## S — Structure *(embedded mode only)*

> File map + dependencies + blast radius — merged.

| Component | Action | Path | Purpose |
|---|---|---|---|
| {Model} | create | `{path}` | {entity persistence} |
| {Service} | create | `{path}` | {business logic} |
| {Router} | modify | `{path}` | {endpoint} |
| {Test} | create | `{path}` | {AC verification} |

**Blast radius:**

| Affected file | Dependents | Risk | Mitigation |
|---|---|---|---|
| `{path}` | `{dependent}` | low/med/high | {explicit} |

---

## O — Operations *(embedded mode only)*

> Method-level execution plan. The agent generates code from these entries directly.

### Operation: `{function_name}({params}) -> {return}`

**Layer:** {router / service / repository / component}
**File:** `{path}`

**Body:**
```
1. Validate {input} per Safeguards.
2. Query {repository}.{method}({args}).
3. If {condition} → raise {ErrorType} with code {code}.
4. Transform {data} via {operation}.
5. Persist {entity} via {repository}.{method}.
6. Return {result shape}.
```

**API contract** (router-layer only):
- `{METHOD} /api/v1/{resource}`
- Request: `{schema}` — example: `{...}`
- Response 200: `{schema}` — example: `{...}`
- Response 4xx: `{error_code, message}` — codes: {list}

### Operation: `{next_function}(...)`
...

---

## N — Norms *(embedded mode only)*

> Cross-cutting standards JIT-loaded from project guidelines.
> List ONLY norms that apply to this story; project defaults are inherited globally.

| Norm | Source | Applied to |
|---|---|---|
| Parameterized queries | `@_praxis/guidelines/web-security-guidelines.md#sql-injection` | All repository methods in §O |
| Structured logging with correlation IDs | `@_praxis/guidelines/observability-guidelines.md#logs` | Service-layer entry/exit |
| Cyclomatic complexity ≤ 10 | `@_praxis/guidelines/dev-guidelines.md#complexity` | All §O functions |

---

## Safeguards *(embedded mode only)*

> **Non-negotiable boundaries.** Violating any one fails Gate 7 with `SAFEGUARD_VIOLATION`.

**Forbidden:**
- {Library X} — {reason} ({alternative})
- {Pattern Y} — {reason}

**Hard limits:**
- Latency: {p99 < N ms}
- Throughput: {N rps minimum}

**Edge cases that MUST be handled** (each becomes a test case):

| Scenario | Input | Expected behavior | HTTP / Error code |
|---|---|---|---|
| Empty input | `null` / `""` | Validation error | 400 / `EMPTY_INPUT` |
| Not found | valid id, no record | Not found error | 404 / `NOT_FOUND` |
| Duplicate | existing unique field | Conflict error | 409 / `DUPLICATE` |
| Unauthorized | missing/invalid token | Auth error | 401 / `AUTH_REQUIRED` |
| Forbidden | wrong role | Forbidden | 403 / `FORBIDDEN` |
| {Domain-specific} | ... | ... | ... |

**Security rules:**
- Input sanitization at router layer
- No secrets in error messages or logs
- Rate-limit at {N rpm per IP}

---

## Approval (HITL — Gate 6 binding signature) *(both modes)*

> Required for `level >= 2`. The State Engine refuses `/build:story` until this block is filled.

- **Approved by:** {name}
- **Approved at:** {ISO-8601}
- **Canvas version at approval:** {N}

---

## Sync history (audit cross-reference) *(both modes)*

> Populated automatically by `audit-canvas.{sh,ps1}` — do NOT edit manually.
> Each entry mirrors a `canvas_events:` entry from `_praxis-output/audit/`.

| evt-id | timestamp | event | direction | trigger | sections |
|---|---|---|---|---|---|
| evt-... | ... | created | — | stories:breakdown | — |
