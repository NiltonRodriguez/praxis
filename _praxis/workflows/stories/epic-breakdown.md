# Workflow: Epic Breakdown

**Phase**: Stories (Phase 6)
**Agent**: Scrum Master
**Command**: `/stories:breakdown`

## Purpose
Break a validated PRD into implementable epics and stories with acceptance criteria, effort estimates, and requirement traceability.

## Input
- `_praxis-output/planning/PRD.md` (validated)
- `_praxis-output/architecture/architecture.md`

## Output
- `_praxis-output/stories/epics/{epic-name}/{STORY-NNN}.md`

## Steps

### 1. Identify Epics
- Group related functional requirements by domain area
- Each epic represents a cohesive feature area
- Name epics with kebab-case: `user-authentication`, `order-management`

### 2. Break Epics into Stories
For each epic, create stories:
- Each story maps to 1-3 functional requirements
- Each story is scoped to ≤3 endpoints OR ≤5 UI components
- Stories too large should be split

### 3. Write Story Files
Use template: @_praxis/templates/story.md

For each story, write to `_praxis-output/stories/epics/{epic-name}/STORY-{NNN}.md`:
- Story ID
- Title
- As a / I want to / So that
- Source requirements (FR-NNN)
- Acceptance criteria (Given-When-Then)
- **AI Implementation Spec** (critical for agent accuracy):
  - Data Model: exact entities, fields, types, constraints
  - API Contracts: method, path, request/response JSON schemas, validation rules, error codes
  - Business Logic: pseudocode for the service layer (step-by-step)
  - UI Components (if frontend): component names, props, state, behavior
  - File Map: exact file paths per project architecture
  - Edge Cases & Error Handling: scenarios with expected HTTP status codes
- Technical notes (architecture references)
- Effort estimate (T-shirt: XS, S, M, L, XL)
- Priority (from PRD MoSCoW)
- Dependencies (other story IDs)

> **Why AI Implementation Spec?** AI agents implementing stories benefit from precise, unambiguous technical specifications. Vague stories lead to hallucinated field names, invented API paths, and inconsistent error handling. The AI Implementation Spec eliminates guesswork by providing the exact contract, data model, and business rules the agent must follow.

### 4. Verify Traceability
- Create a requirements → stories mapping
- Every FR must map to at least one story
- Every story must link to at least one FR
- Report orphaned requirements (not traced)

### 5. Estimate Effort
- XS: < 2 hours (simple CRUD, config change)
- S: 2-4 hours (single endpoint + tests)
- M: 4-8 hours (feature with multiple layers)
- L: 1-2 days (complex feature, multiple components)
- XL: 2+ days (should be split into smaller stories)

### 6. Report Summary
- Total epics: N
- Total stories: N
- Effort distribution: XS(n) S(n) M(n) L(n) XL(n)
- Recommended project level based on story count
- Recommend: `/stories:sprint` to create sprint plan
