# Workflow: Generate Tests

**Phase**: Test (Phase 8)
**Agent**: Test Engineer
**Command**: `/test:generate {scope}`

## Purpose
Generate unit, integration, and UI test suites strictly derived from the **REASONS Canvas** (§R AC, §O Operations, §Safeguards edge cases). Tests for scenarios not in the canvas indicate canvas under-specification and route to `/spdd:prompt-update` (Rule SYNC-1).

## Input
- Source code for the specified scope
- Resolved canvas (per `@_praxis/helpers.md#canvas-location-resolution`)
- `_praxis/guidelines/qa-guidelines.md`

## Output
- Test files in project test directories

## Steps

### 1. Analyze Scope and Resolve Canvas
- Read the source code files for the specified scope.
- Resolve and read the canvas for the story.
- Map source code to canvas §O Operations and §S file paths.
- Build the test-case-derivation table:
  - Each §R Acceptance Criterion → 1 test
  - Each §O Operation → at least 1 happy-path test verifying the body
  - Each §Safeguards row → 1 test (input → expected behavior + error code)

### 2. Generate Unit Tests (70% effort)
For each function/method:
- **Happy path**: Expected input → expected output
- **Edge cases**: Empty input, null, boundary values, max length
- **Error handling**: Invalid input, exception paths
- **Pattern**: Arrange → Act → Assert

Naming: `test_{function}_{condition}_{expected_result}`

Mock all external dependencies:
- Database calls → mock repository
- API calls → mock HTTP client
- File system → mock file operations

### 3. Generate Integration Tests (20% effort)
For each endpoint (backend) or page (frontend):
- **Request/response validation**: Correct status codes and schemas
- **Authentication**: Protected endpoints reject unauthenticated requests
- **Validation**: Invalid input returns structured errors
- **Persistence**: Data is correctly stored/retrieved

### 4. Generate UI Tests (10% effort, frontend only)
For each component:
- **Rendering**: Component renders with expected props
- **Interactions**: Click, input, submit trigger expected behavior
- **State changes**: Loading → loaded, error states rendered
- Query by role, label, text — never by CSS selector

### 5. Verify Coverage
- Run coverage analysis (or recommend the command)
- Report: line coverage %, branch coverage %
- Flag uncovered critical paths

### 6. Gate 8 Verdict (per `@_praxis/helpers.md#gate-verdict-schema`)
- All tests pass.
- Line coverage ≥80%.
- Branch coverage ≥70%.
- Every §R AC, every §O Operation, every §Safeguards row has a corresponding test.
- A failing test for a scenario NOT in canvas §Safeguards → emit reason `EDGE_CASE_MISSING_FROM_SAFEGUARDS`. **Do NOT add the case to tests as a workaround.** State Engine routes to `/spdd:prompt-update`.

### 7. Routing on Gate 8 verdict (Engine, not agent)
- **PASS** → State Engine routes to `/review:security` per `_praxis/governance/orchestration-rules.md` §2.
- **FAIL with `EDGE_CASE_MISSING_FROM_SAFEGUARDS`** → State Engine routes to `/spdd:prompt-update {story-id}`. Canvas Safeguards is updated, code regenerated, tests re-derived.
- **FAIL with coverage shortfall** → emit `COVERAGE_BELOW_THRESHOLD`; add tests within existing canvas scope only.
