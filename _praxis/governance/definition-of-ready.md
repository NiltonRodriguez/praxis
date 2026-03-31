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
