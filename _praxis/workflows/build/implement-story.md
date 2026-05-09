# Workflow: Implement Story

**Phase**: Build (Phase 7)
**Agent**: Backend Developer / Frontend Developer
**Command**: `/build:story {story-id}`

## Purpose
Implement a specific story by generating production code from the **approved REASONS Canvas** — Operations from §O, Norms from §N, Safeguards from §Safeguards. **In-place edge-case patches are forbidden** (Rule SYNC-1, `_praxis/governance/orchestration-rules.md` §4).

## Input
- Resolved canvas (per `@_praxis/helpers.md#canvas-location-resolution`):
  - L0/L1: `.gemini/specs/SPEC-{NNN}.md` (slim REASONS inline)
  - L2: `_praxis-output/stories/epics/**/STORY-{id}.md` (full REASONS inline)
  - L3/L4: `_praxis-output/stories/epics/**/canvases/STORY-{id}-canvas.md` (linked from story wrapper)
- `_praxis-output/architecture/architecture.md`
- `_praxis-output/project-context.md`
- JIT context: `backend/GEMINI.md` or `frontend/GEMINI.md`

## Output
- Source code files in project directories

## Steps

### 0. Run Full Test Suite Baseline + Canvas Approval Check

Before making any changes:
1. Run the full project test suite. All tests must pass before coding begins. If pre-existing failures exist: STOP and report. Do NOT build on broken ground.
2. Record baseline: `{total_tests} tests, {pass_count} passing`.
3. **Resolve and read the canvas** for `{story-id}` per `@_praxis/helpers.md#canvas-location-resolution`.
4. **Verify canvas is approved** (`approved_by` non-null, `approved_at` set). If unapproved: emit Gate 7 verdict with reason `CANVAS_NOT_APPROVED` and STOP. The State Engine routes back to Phase 6.

### 1. Read Story / Canvas
- Read the story file's metadata (priority, sprint, dependencies).
- Read the canvas's REASONS sections — these are the spec.
- Identify backend / frontend / full-stack from canvas §S file map.

### 2. Read Architecture
- Identify the components affected by this story
- Understand the project's architecture to follow (from `_praxis-output/architecture/architecture.md`)
- Note any patterns or conventions specific to the affected area

### 3. Select Agent
- Backend story → Backend Developer agent process
- Frontend story → Frontend Developer agent process
- Full-stack → Backend first, then Frontend

### 4. Implement Component by Component — From Canvas §O

The canvas §S file map is **authoritative** for where each component lives. The canvas §O Operations are **authoritative** for what each component does. Generate code from these directly — do not improvise.

Follow the project's architecture as defined in `_praxis-output/architecture/architecture.md`. Start from the innermost/core components and work outward.

**Common implementation orders by architecture style**:

**Layered** (default for simple projects):
```
Layer 1: Model/Entity        → Data structure
Layer 2: Repository/DAO      → Data access
Layer 3: Service             → Business logic
Layer 4: Router/Controller   → API endpoint + validation
```

**Hexagonal / Clean Architecture**:
```
Layer 1: Domain Model        → Entities, Value Objects, Aggregates
Layer 2: Ports (interfaces)  → Input/output contracts
Layer 3: Use Cases           → Application logic
Layer 4: Adapters            → REST controllers, DB repositories, external services
```

**Frontend** (adapt to project’s frontend architecture):
```
Layer 1: Service             → API communication
Layer 2: Hook                → State + side effects
Layer 3: Component           → UI elements
Layer 4: Page/Container      → Composition + routing
Layer 5: Styles              → CSS
```

### 5. Per-Layer Checklist
For each layer:
- [ ] Code follows dev guidelines + applicable Norms from canvas §N
- [ ] Single responsibility maintained
- [ ] Input validation at entry layer (backend: router; frontend: form)
- [ ] Error handling with structured responses (codes from canvas §Safeguards)
- [ ] No hardcoded secrets or configuration
- [ ] Every Operation from canvas §O for this layer is implemented
- [ ] No Safeguards (canvas §Safeguards) violated
- [ ] Recommend commit: `feat({layer}): {story-id} — {description}`

### 6. Batch Limit Check
- Count generated lines
- If > 500 lines: STOP and inform the user
- If > 250 lines: FLAG for potential splitting
- Recommend completing the story in multiple invocations if needed

### 7. Gate 7 Verdict (per `@_praxis/helpers.md#gate-verdict-schema`)

Emit machine-readable verdict block. Reason codes from `_praxis/governance/orchestration-rules.md` §3:

| Check | Reason code on fail |
|---|---|
| Code compiles/passes lint | (no specific code; standard lint failures) |
| Formatter passes | (standard) |
| Type checker passes (strict) | (standard) |
| Cyclomatic complexity ≤10 | (standard) |
| ≤500 lines changed | `BATCH_LIMIT_EXCEEDED` |
| Architecture pattern + canvas §S followed | `CANVAS_DRIFT_REFACTOR` |
| Input validation at entry layer | `INPUT_VALIDATION_MISSING` |
| No hardcoded secrets | `SECRET_DETECTED` |
| Every §O Operation implemented | `OPERATIONS_NOT_IMPLEMENTED` |
| No §Safeguards violated | `SAFEGUARD_VIOLATION` |
| Full test suite passes (all cases trace to canvas) | `EDGE_CASE_MISSING_FROM_SAFEGUARDS` (when failing test is for a case not in §Safeguards) |

> **Full test suite**: Run ALL project tests (not just affected scope). Compare against Step 0 baseline.

### 8. Routing on Gate 7 verdict (Engine, not agent)

- **PASS** → State Engine routes to `/test:generate {scope}` per `orchestration-rules.md` §2.
- **FAIL with SYNC-class reason** (`OPERATIONS_NOT_IMPLEMENTED`, `SAFEGUARD_VIOLATION`, `EDGE_CASE_MISSING_FROM_SAFEGUARDS`) → State Engine routes to `/spdd:prompt-update {story-id}` (Rule SYNC-1). **The agent does not patch the code.**
- **FAIL with `CANVAS_DRIFT_REFACTOR`** → reviewer / user runs `/spdd:sync` (Rule SYNC-2) to mirror the structural change to the canvas.
- **FAIL with non-SYNC reason** (lint, complexity, batch limit, secret) → fix in place; this is a code-quality issue, not a canvas issue.
