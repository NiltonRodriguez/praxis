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
