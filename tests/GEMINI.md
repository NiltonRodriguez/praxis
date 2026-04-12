# Tests Context

> This file is auto-loaded by Gemini when working inside the `tests/` directory.
> It provides rules for test generation and execution.

## Test Pyramid

- **Unit tests** (70%) — Fast, isolated, mock external dependencies
- **Integration tests** (20%) — Real layers, test API contracts
- **UI / E2E tests** (10%) — Critical user flows only

## Rules

- Follow the **AAA pattern**: Arrange → Act → Assert
- Test names describe behavior: `test_should_return_404_when_user_not_found`
- Each test must be independent — no shared mutable state between tests
- Mock only external boundaries (DB, HTTP, file system)
- Coverage targets: 80% (Level 2+), 70% (Level 0-1)
- Security tests: no hardcoded credentials, parameterized queries verified
- Test data must be synthetic — never use production data

## File Organization

```
tests/
  unit/
    backend/       # Unit tests for backend layers
    frontend/      # Unit tests for hooks, utils
  integration/     # API endpoint tests
  ui/              # Component rendering tests
  e2e/             # End-to-end user flow tests
  fixtures/        # Shared test data and factories
```

## Commit Convention

```
test: short description
test(backend): short description
test(frontend): short description
```

## Quality Gate (Gate 8 — Test)

After test generation, verify:
1. **Full project test suite passes** (existing + new) — every test in the project, not just the affected scope
2. Line coverage ≥80% (Level 2+), ≥70% (Level 0-1)
3. Branch coverage ≥70% (Level 2+)
4. All acceptance criteria from the story/spec are covered by at least one test

> Any test that was passing before and now fails indicates a regression. Fix the code or test before proceeding.

## ISTQB Test Design Techniques

Select techniques by risk level:

| Risk Level | Required Techniques |
|------------|---------------------|
| **High** | Equivalence Partitioning + BVA + Decision Table + Branch coverage ≥90% |
| **Medium** | Equivalence Partitioning + BVA + Statement coverage ≥80% |
| **Low** | Equivalence Partitioning + Statement coverage ≥70% |

Additional techniques applied contextually:
- **State Transition Testing**: entities with lifecycle states (orders, sessions, subscriptions)
- **Pairwise Testing**: features with >3 input combinations
- **Use Case Testing**: complex user flows from acceptance criteria

See `_praxis/guidelines/qa-guidelines.md` for the full technique reference.

## Observability Test Coverage

When the project includes observability infrastructure (per `observability_enforcement` in `config.yaml`):
- Verify structured log output includes required fields (`timestamp`, `level`, `correlation_id`)
- Verify no PII appears in log output (test with mock PII data)
- Verify metrics are emitted at service boundaries (mock metric collector)
- Verify trace context propagation across service calls (integration tests)
