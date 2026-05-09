# Workflow: Epic Breakdown

**Phase**: Stories (Phase 6)
**Agent**: Scrum Master
**Command**: `/stories:breakdown`

## Purpose
Break a validated PRD into implementable epics and stories. Each story produces a **REASONS Canvas** (R/E/A/S/O/N/Safeguards) — the canvas is the binding spec, authored in Abstraction-First order, and signed by HITL approval before any code generation.

## Input
- `_praxis-output/planning/PRD.md` (validated)
- `_praxis-output/architecture/architecture.md`
- `_praxis-output/retro/canvas-churn-{N-1}.md` (when present — JIT context for next-sprint authoring; summary section only)

## Output
- L0/L1: `.gemini/specs/SPEC-{NNN}.md` (slim REASONS embedded)
- L2: `_praxis-output/stories/epics/{epic-name}/STORY-{NNN}.md` (full REASONS embedded, frontmatter `canvas_mode: embedded`)
- L3/L4: `_praxis-output/stories/epics/{epic-name}/STORY-{NNN}.md` (wrapper, frontmatter `canvas_mode: linked`) + `_praxis-output/stories/epics/{epic-name}/canvases/STORY-{NNN}-canvas.md` (standalone canvas)

## Steps

### 1. Identify Epics
- Group related functional requirements by domain area.
- Each epic represents a cohesive feature area.
- Name epics with kebab-case: `user-authentication`, `order-management`.

### 2. Break Epics into Stories
For each epic, create stories:
- Each story maps to 1-3 functional requirements.
- Each story is scoped to ≤3 endpoints OR ≤5 UI components.
- Stories too large should be split.

### 3. Resolve canvas mode by tier
Per `@_praxis/helpers.md#canvas-location-resolution`:
- **L0/L1** → write to `.gemini/specs/SPEC-{NNN}.md` using `_praxis/templates/story-lite.md` (slim REASONS embedded).
- **L2** → write to `STORY-{NNN}.md` using `_praxis/templates/story.md` with frontmatter `canvas_mode: embedded` (full REASONS inline).
- **L3/L4** → write story wrapper with frontmatter `canvas_mode: linked, canvas_path: ...canvases/STORY-{NNN}-canvas.md`, and write standalone canvas using `_praxis/templates/reasons-canvas.md`.

### 4. Author REASONS in Abstraction-First order (HA-1)

For each story / canvas, populate sections in the order below — DO NOT write §O before §E and §S are complete.

1. **R — Requirements**: problem statement, AC (Given-When-Then), DoD with testable scenarios (per SPDD Step 2).
2. **E — Entities**: domain entities, fields, types, constraints, invariants, relationships.
3. **A — Approach**: strategic direction + JIT-linked patterns from `_praxis/guidelines/knowledge-base.md` (do NOT paste pattern descriptions — link them).
4. **S — Structure**: file map + dependencies + blast radius — every file §O writes to must be enumerated here.
5. **O — Operations**: method-level signatures + step-by-step bodies + API contracts where router-layer.
6. **N — Norms**: JIT-linked rows from `dev-guidelines.md`, `principles.md`, `observability-guidelines.md`, `web-security-guidelines.md` — ONLY norms applicable to this story.
7. **Safeguards**: forbidden libraries/patterns, hard limits (latency, throughput, memory), edge cases with error codes, security rules.

### 5. JIT context: prior canvas-churn

If `_praxis-output/retro/canvas-churn-{N-1}.md` exists, read its **summary** and **"Patterns to Surface"** sections only. Use surfaced patterns to anticipate Safeguards/Norms relevant to this domain. Do NOT load full canvas history.

### 6. HITL canvas approval (Gate 6 binding signature — HA-2)

Present each canvas to the user for approval. On approval:
- Fill the Approval block: `approved_by`, `approved_at` (ISO-8601), `canvas_version: 1`.
- The canvas-audit hook writes `canvas_events: { event: created, sync_direction: null, trigger: stories:breakdown }` to the session audit file.

> **Approval is binding.** Code regeneration after this point is autonomous within the canvas's bounds. Any further behavioral change requires SYNC-1 (`/spdd:prompt-update`) and re-approval.

### 7. Verify Traceability
- Create a requirements → stories mapping.
- Every FR must map to at least one story.
- Every story must link to at least one FR.
- Report orphaned requirements (not traced).

### 8. Estimate Effort
- XS: < 2 hours (simple CRUD, config change)
- S: 2-4 hours (single endpoint + tests)
- M: 4-8 hours (feature with multiple layers)
- L: 1-2 days (complex feature, multiple components)
- XL: 2+ days (should be split into smaller stories)

### 9. Report Summary
- Total epics: N
- Total stories: N
- Effort distribution: XS(n) S(n) M(n) L(n) XL(n)
- Recommended project level based on story count
- Canvas mode used (embedded / linked / slim) per tier
- The State Engine — not this workflow — selects the next command via `_praxis/governance/orchestration-rules.md` §2.
