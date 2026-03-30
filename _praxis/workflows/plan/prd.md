# Workflow: Product Requirements Document

**Phase**: Plan (Phase 2)
**Agent**: Product Manager
**Command**: `/plan:prd`

## Purpose
Create a comprehensive Product Requirements Document with functional requirements, non-functional requirements, MoSCoW prioritization, and success metrics for Level 2+ projects.

## Input
- `_praxis-output/discovery/research-brief.md` (if exists)
- `_praxis-output/planning/product-brief.md` (if exists)
- User's requirements or feature description

## Output
- `_praxis-output/planning/PRD.md`

## Steps

### 1. Read Context
- Read discovery output or product brief (predecessor artifacts)
- If neither exists, work from user's direct input
- Read business domain for ubiquitous language: @.gemini/context/business-domain.md

### 2. Write PRD
Use template: @_praxis/templates/prd.md

Include ALL sections:

**Executive Summary** (5-10 lines)
- Problem, solution, scope, target users

**Functional Requirements** (FR-001 through FR-N)
- Each requirement:
  - ID: FR-{NNN}
  - Title: Action-oriented description
  - Description: Detailed requirement
  - Acceptance Criteria: Given-When-Then format
  - Priority: Must / Should / Could / Won't (MoSCoW)

**Non-Functional Requirements** (NFR-001 through NFR-N)
- Each requirement:
  - ID: NFR-{NNN}
  - Category: Performance / Security / Scalability / Usability / Accessibility
  - Requirement: Measurable target (not "fast" but "< 200ms at p95")
  - Priority: Must / Should / Could

**User Stories**
- Derived from functional requirements
- Format: "As a {role}, I want to {action}, so that {benefit}"
- Linked to FR IDs

**Out of Scope**
- Explicit list of what is NOT included
- Prevents scope creep

**Success Metrics**
- Measurable KPIs with targets and measurement methods
- Timeline for achieving metrics

**Fairness & Bias Considerations**
- Impact on different user groups
- Potential bias in algorithms or data
- Accessibility requirements

### 3. Gate 2 Check
- All FRs have acceptance criteria: YES/NO
- All NFRs have measurable targets: YES/NO
- MoSCoW classification complete: YES/NO
- Out of scope defined: YES/NO
- Success metrics are measurable: YES/NO

### 4. Report Gate Result
- If PASS: "Gate 2 PASSED — Next: `/validate:requirements`"
- If FAIL: List specific gaps with locations

### 5. Batch Limit
PRD should not exceed 500 lines. If requirements are extensive, split into multiple documents or summarize lower-priority items.
