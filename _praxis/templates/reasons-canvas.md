---
canvas_id: "{STORY-NNN}-canvas"
story_ref: "{STORY-NNN}"
epic: "{epic-name}"
canvas_version: 1
created_at: "{ISO-8601}"
last_updated_at: "{ISO-8601}"
last_sync_direction: null   # null | SYNC-1 | SYNC-2
approved_by: null           # set by HITL Gate 6 — required before /build:story
approved_at: null
---

# REASONS Canvas — {STORY-NNN}: {Title}

> Standalone canvas — used at Tier 3+ (project.level ≥ 3).
> The story file at `_praxis-output/stories/epics/{epic}/STORY-{NNN}.md` carries metadata
> (FR mapping, priority, sprint, dependencies) and a `Canvas:` link to this file.
> All implementation specs live here. Updates flow per `orchestration-rules.md` §4 (SYNC-1 / SYNC-2).

---

## R — Requirements

**Problem statement.** {What user need or system gap this addresses, in one paragraph.}

**Source requirements.** {FR-NNN, NFR-NNN — comma list}

**User story.**
As a {role}, I want to {action}, so that {benefit}.

**Acceptance Criteria** (Given / When / Then):

### AC-1: {Criterion title}
- **Given** {precondition}
- **When** {action}
- **Then** {expected result}

### AC-2: {Criterion title}
- ...

**Definition of Done** (per SPDD Step 2):
- [ ] All ACs verified by automated tests
- [ ] {Specific testable scenario 1}
- [ ] {Specific testable scenario 2}
- [ ] Operations honored (each entry in §O implemented)
- [ ] No Safeguards (§Safeguards) violated

---

## E — Entities

> Domain model: entities, fields, types, relationships.
> Filled BEFORE §A and §O — Abstraction-First (HA Skill).

| Entity | Field | Type | Constraints | Notes |
|---|---|---|---|---|
| {Entity} | {field} | {type} | {required, unique, length, regex, FK} | {meaning} |

**Relationships** (text diagram):

```
{Entity A} ──(1:n)──► {Entity B}
{Entity B} ──(n:m)──► {Entity C}    via {join entity}
```

**Invariants:**
- {Domain invariant — e.g., "An Order may not transition to SHIPPED without a paid Payment"}

---

## A — Approach

> Strategic direction. One paragraph. JIT-link patterns, do not paste them.

{Strategic direction: which architectural style applies, which patterns are involved, which subsystems are touched. Reference patterns by name, link via `@_praxis/guidelines/...` for JIT loading.}

**Patterns referenced** (see `_praxis/guidelines/knowledge-base.md` for JIT routes):
- {Pattern name} — `@_praxis/guidelines/design-patterns.md#...` — {why it fits here}
- {Architecture style} — `@_praxis/guidelines/architecture-styles-backend.md#...` — {why}

**Out of scope.** {What this story explicitly does NOT do — anti-scope to prevent drift.}

---

## S — Structure

> Components, dependencies, file layout, blast radius — merged into one section.

**Components touched / created:**

| Component | Action | Path | Purpose |
|---|---|---|---|
| {Model} | create | {path/to/model.py} | {entity persistence} |
| {Service} | create | {path/to/service.py} | {business logic} |
| {Router} | modify | {path/to/router.py} | {add endpoint} |
| {Test} | create | {path/to/test_*.py} | {AC verification} |

**Dependencies introduced:**
- {New library or none} — {justification}

**Blast radius:**

| Affected file | Dependents | Risk | Mitigation |
|---|---|---|---|
| {existing file} | {N callers} | low/med/high | {explicit mitigation} |

---

## O — Operations

> Method-level execution plan (per SPDD). The agent generates code from these entries directly.
> Each Operation is a callable unit with a signature and step-by-step body.

### Operation: {function_name}({params}) -> {return_type}

**Layer:** {router | service | repository | component}
**File:** `{path}`

**Body:**
```
1. Validate {input field} per Safeguards.
2. Query {repository}.{method}({args}).
3. If {condition} → raise {ErrorType} with code {code}.
4. Transform {data} via {operation}.
5. Persist {entity} via {repository}.{method}.
6. Return {result shape}.
```

**API contract** (if router-layer):
- Method + path: `{METHOD} /api/v1/{resource}`
- Request: `{field: type, ...}` — example: `{...}`
- Response 200: `{field: type, ...}` — example: `{...}`
- Response 4xx: `{error_code, message}` — codes: {list}

### Operation: {next_function}(...)
...

---

## N — Norms

> Cross-cutting standards JIT-loaded from project guidelines.
> List ONLY the norms that apply to this story; the project default Norms are inherited globally.

| Norm | Source | Applied to |
|---|---|---|
| Parameterized queries (no string concatenation) | `@_praxis/guidelines/web-security-guidelines.md#sql-injection` | All repository methods in §O |
| Structured logging with correlation IDs | `@_praxis/guidelines/observability-guidelines.md#logs` | Service-layer entry/exit |
| Cyclomatic complexity ≤ 10 per function | `@_praxis/guidelines/dev-guidelines.md#complexity` | All §O functions |
| {Project-specific Norm} | `@...` | {scope} |

---

## Safeguards

> **Non-negotiable boundaries.** Violating any one fails Gate 7 with `SAFEGUARD_VIOLATION`.

**Forbidden:**
- Library X — {reason} ({alternative})
- Pattern Y — {reason}
- {Specific anti-pattern}

**Hard limits:**
- Latency: {p99 < N ms}
- Throughput: {N rps minimum}
- Memory: {N MB ceiling}

**Edge cases that MUST be handled** (each is a test case derived by `/test:generate`):

| Scenario | Input | Expected behavior | Error code |
|---|---|---|---|
| Empty input | {} | 400 Bad Request | `EMPTY_INPUT` |
| Not found | id not in DB | 404 Not Found | `NOT_FOUND` |
| Duplicate | existing id | 409 Conflict | `DUPLICATE` |
| Unauthorized | missing/invalid token | 401 Unauthorized | `AUTH_REQUIRED` |
| Forbidden | wrong role | 403 Forbidden | `FORBIDDEN` |
| {Domain-specific} | ... | ... | ... |

**Security rules:**
- Input sanitization at router layer (per Norm parameterized queries)
- No secrets in error messages or logs
- Rate-limit {endpoint} at {N rpm per IP}

---

## Approval (HITL — Gate 6 binding signature)

> Required for `level >= 3`. The State Engine refuses `/build:story` until this block is filled.
> Signing this canvas is the binding approval — code regeneration after this point is autonomous within the canvas's bounds.

- **Approved by:** {name}
- **Approved at:** {ISO-8601}
- **Canvas version at approval:** {N}

---

## Sync history (audit cross-reference)

> Populated automatically by `audit-canvas.{sh,ps1}` — do NOT edit manually.
> Each entry mirrors a `canvas_events:` entry from `_praxis-output/audit/`.

| evt-id | timestamp | event | direction | trigger | sections |
|---|---|---|---|---|---|
| evt-... | ... | created | — | stories:breakdown | — |
