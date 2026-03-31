# Workflow: Test Strategy

**Phase**: Test (Phase 8)
**Agent**: Test Engineer
**Command**: `/test:strategy`

## Purpose
Create a risk-based test strategy defining the test pyramid, coverage targets, critical paths, and recommended tools.

## Input
- `_praxis-output/architecture/architecture.md`
- `_praxis-output/planning/PRD.md`
- `_praxis/guidelines/qa-guidelines.md`

## Output
- `_praxis-output/reviews/test-strategy.md`

## Steps

### 1. Analyze Architecture
- Identify components and their risk levels
- Map critical business flows
- Identify integration points and external dependencies

### 2. Risk Classification
For each component/feature:
- **High risk**: Payment, authentication, data integrity, external integrations
- **Medium risk**: CRUD operations, UI workflows, data transformations
- **Low risk**: Static pages, configuration, cosmetic features

### 3. Define Test Pyramid
Using template: @_praxis/templates/test-strategy.md

- **Unit tests** (70%): All business logic, validators, transformations
- **Integration tests** (20%): API endpoints, database operations, service interactions
- **E2E tests** (10%): Critical user journeys only

### 4. Select ISTQB Test Design Techniques
Per component risk level, assign techniques from @_praxis/guidelines/qa-guidelines.md:

| Risk Level | Required Techniques |
|------------|---------------------|
| **High** | EP + BVA + Decision Table + Branch coverage ≥90% |
| **Medium** | EP + BVA + Statement coverage ≥80% |
| **Low** | EP + Statement coverage ≥70% |

Additional technique selection:
- Entity with lifecycle states → State Transition Testing
- Endpoint with multiple query parameters → Decision Table Testing
- Feature with >3 input combinations → Pairwise Testing
- Complex user flows → Use Case Testing

### 5. Coverage Targets
- Line coverage: ≥80% (≥90% for high-risk components)
- Branch coverage: ≥70% (≥80% for high-risk components)
- Critical path coverage: 100%

### 5. Testing Tools
Based on `.gemini/context/tech-stack.md`:
- Recommend test runner, assertion library, mocking framework
- Recommend coverage tool
- Recommend E2E tool (if applicable)

### 7. Critical Paths for E2E
- List user journeys that must have E2E coverage
- Define pass/fail criteria for each

### 8. Recommend Next Steps
- `/test:generate {scope}` — generate tests for specific scope
- `/test:gherkin {feature}` — generate acceptance test scenarios
