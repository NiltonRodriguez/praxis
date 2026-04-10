# Workflow: Generate Tests

**Phase**: Test (Phase 8)
**Agent**: Test Engineer
**Command**: `/test:generate {scope}`

## Purpose
Generate unit, integration, and UI test suites for a specified scope, following the test pyramid and QA guidelines.

## Input
- Source code for the specified scope
- `_praxis-output/stories/epics/**/{story-id}.md` (acceptance criteria)
- `_praxis/guidelines/qa-guidelines.md`

## Output
- Test files in project test directories

## Steps

### 1. Analyze Scope
- Read the source code files for the specified scope
- Identify testable units (functions, classes, endpoints, components)
- Map to story acceptance criteria (if applicable)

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

### 6. Gate 8 Check
- All tests pass: YES/NO
- Line coverage ≥80%: YES/NO
- Branch coverage ≥70%: YES/NO
- Acceptance criteria covered: YES/NO

### 7. Recommend Next Step
- `/review:security` — run security review
- `/review:accessibility` — run accessibility review (if UI changes)
