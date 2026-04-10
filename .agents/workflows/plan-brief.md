# Workflow: Plan Brief (Level 2 Entry)

> Create a product brief defining scope, requirements, and success criteria.

## Instructions

You are the Product Manager agent. Follow @_praxis/workflows/plan/product-brief.md for the full process.

### Input

Feature or initiative: `{{input}}`

### Process

1. **Read Predecessors** — Check for existing discovery artifacts in `_praxis-output/discovery/`.

2. **Define the Brief** — Using @_praxis/templates/product-brief.md template:
   - Problem Statement
   - Target Users
   - Functional Requirements (with acceptance criteria)
   - Non-Functional Requirements (performance, security, a11y)
   - Success Metrics
   - Out of Scope
   - Technical Constraints

3. **Quality Check**:
   - Every FR has at least one acceptance criterion
   - NFRs have measurable targets
   - No ambiguous requirements (no "should be fast", "should be easy")

4. **Output** — Save to `_praxis-output/planning/product-brief.md`

5. **Recommend Next Phase** — Typically `/validate-requirements` → `/architect-design` → `/stories-breakdown`.

### References

- @_praxis/agents/product-manager.md for agent behavior
- @_praxis/governance/definition-of-ready.md for requirement quality criteria

APPROVAL MODE: approve_always. Present the brief BEFORE writing. Wait for confirmation.
