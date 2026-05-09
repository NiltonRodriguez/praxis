# Definition of Ready (DoR)

> A requirement or story is "Ready" when it meets ALL criteria below.
> Used by: Phase 3 (Validate), Phase 6 (Stories), `/validate:requirements`

---

## Requirement-Level Readiness

A requirement is ready for architecture and implementation when:

### 1. Granularity (Step 0)
- [ ] Requirement is atomic — one behavior per statement
- [ ] No compound requirements (no "and" or "or" combining distinct behaviors)
- [ ] Requirement can be implemented in a single story

### 2. INVEST Compliance (Step 1)
- [ ] **Independent** — Can be implemented without depending on other incomplete requirements
- [ ] **Negotiable** — States the "what," not the "how"
- [ ] **Valuable** — Delivers value to a user or stakeholder
- [ ] **Estimable** — Enough detail to estimate effort
- [ ] **Small** — Can be completed within one sprint/iteration
- [ ] **Testable** — Has acceptance criteria that can be verified

### 3. IEEE 830 Quality (Step 1)
- [ ] **Unambiguous** — One possible interpretation
- [ ] **Complete** — No missing information needed for implementation
- [ ] **Consistent** — Does not contradict other requirements

### 4. Completeness (Step 2)
- [ ] All referenced entities (users, objects, systems) are defined
- [ ] Happy path flow is fully described
- [ ] Error/exception paths are described
- [ ] Non-functional requirements (if any) have measurable targets
- [ ] External dependencies are identified

### 5. Conflict Resolution (Step 2.1)
- [ ] No contradictions with other requirements in the same document
- [ ] Priority conflicts resolved (MoSCoW is consistent)
- [ ] No ambiguous precedence between overlapping requirements

### 6. What / Where / Why (Step 3)
- [ ] **What**: Clear statement of what the requirement does
- [ ] **Where**: Component, layer, or module where it lives
- [ ] **Why**: Business justification or user need it addresses

---

## Story-Level Readiness

A story is ready for implementation when:

- [ ] Linked to a validated requirement (FR-NNN or NFR-NNN)
- [ ] Has acceptance criteria in Given-When-Then format
- [ ] Has effort estimate (story points or T-shirt size)
- [ ] Has priority (MoSCoW)
- [ ] Architecture decisions exist for the affected components
- [ ] Dependencies on other stories are identified and resolvable
- [ ] Scope is bounded: ≤3 endpoints OR ≤5 UI components

---

## REASONS Canvas Readiness — HA Skills as Gate 6 criteria

> Gate 6 (Stories) cannot pass unless ALL three SPDD Human-AI (HA) Skills are demonstrably satisfied
> in the canvas. The canvas is resolved per `_praxis/helpers.md#canvas-location-resolution`
> (inline at L2, external at L3/L4).

### HA-1: Abstraction First

The canvas demonstrates that abstraction precedes implementation detail.

- [ ] **E (Entities) is complete BEFORE O (Operations) is written.** No Operation references an undefined Entity field. Author order in the canvas reflects this.
- [ ] **S (Structure) is complete BEFORE O.** Every file path Operations write to is enumerated in §S.
- [ ] **A (Approach) names the architectural style and patterns** with JIT links — not free-form prose.

**Failure code (gate-verdict):** `ABSTRACTION_FIRST_VIOLATED` — emit when O references entities/files not present in E/S.

### HA-2: Intent Alignment (binding HITL signature)

The canvas's intent is locked before any code is generated.

- [ ] **Approval block is filled** (`approved_by`, `approved_at`, `canvas_version`).
- [ ] **DoD in §R lists testable scenarios**, not vague outcomes.
- [ ] **Safeguards explicitly enumerate forbidden libraries / patterns and hard limits** (latency, throughput).

**Once approved**, code regeneration via `/build:story` runs autonomously within the canvas's bounds.
**Approval is binding**: any further behavioral change requires a SYNC-1 (canvas update) and re-approval.

**Failure code:** `CANVAS_NOT_APPROVED` — emit when `approved_by` is null at Gate 6 evaluation.

### HA-3: Iterative Review — HITL effort moves left

Human review effort concentrates on the canvas (Phase 6), not on raw code (Phase 7+).

- [ ] **Reviewer's primary artifact at Gate 6 is the canvas.** Code review at Gate 7/9 verifies *canvas-vs-implementation drift*, not first-time correctness.
- [ ] **Operations are method-level**, not "implement the user service" hand-waves. A second engineer reading §O can predict the call graph.
- [ ] **Norms reference the project guidelines by JIT link**, not paste them — keeping the canvas focused.

**Failure code:** `OPERATIONS_NOT_METHOD_LEVEL` — emit when an Operation lacks a callable signature.

---

### Canvas-mode-specific checks

| Tier | Additional Gate 6 check |
|---|---|
| L0 / L1 | Slim REASONS sections present in `.gemini/specs/SPEC-{NNN}.md`; A+S collapsed line is filled. |
| L2 | All R/E/A/S/O/N/Safeguards subsections of `STORY-{NNN}.md` are populated (frontmatter `canvas_mode: embedded`). |
| L3 / L4 | Frontmatter `canvas_mode: linked` AND `canvas_path` resolves to an existing `reasons-canvas.md` AND that canvas's `approved_by` is non-null. The wrapper story file's REASONS sections are absent. |
