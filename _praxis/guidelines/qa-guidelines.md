# QA Guidelines

> Standards for all test generation and quality assurance activities.
> Referenced by: Test Engineer agent, Security Reviewer, Accessibility Checker
> Aligned with: ISTQB Foundation Level + Advanced Test Analyst guidelines

---

## ISTQB Test Design Techniques

All test generation must apply at least one black-box technique and, when source code is available, complement with white-box or experience-based techniques.

### Black-Box Techniques (Specification-Based)

| Technique | When to Use | Minimum Requirement |
|-----------|-------------|---------------------|
| **Equivalence Partitioning (EP)** | Any input with defined valid/invalid ranges | At least 1 test per partition |
| **Boundary Value Analysis (BVA)** | Numeric, date, length, or range constraints | Test min, min+1, max-1, max, and just outside |
| **Decision Table Testing** | Multiple conditions affect an outcome | All feasible combinations for ≤4 conditions; risk-based for more |
| **State Transition Testing** | Entity has lifecycle states (e.g., order, session) | Cover all valid transitions; test invalid transitions for high-risk |
| **Pairwise / Classification Tree** | Many parameter combinations (>3 inputs) | Use pairwise to reduce combinatorial explosion |
| **Use Case Testing** | Complex user interactions or workflows | Main success + all documented exception paths |

### White-Box Techniques (Structure-Based)

| Technique | When to Use | Coverage Goal |
|-----------|-------------|---------------|
| **Statement Coverage** | Minimum for all code | 80% line coverage |
| **Branch / Decision Coverage** | Conditional logic (if/switch) | 70% branch coverage minimum |
| **Condition Coverage** | Complex boolean expressions | Cover each atomic condition as true and false |
| **Path Coverage** | High-risk algorithms | Risk-based selection of critical paths |

### Experience-Based Techniques

| Technique | When to Use |
|-----------|-------------|
| **Error Guessing** | Complement formal techniques with known error patterns |
| **Exploratory Testing** | New or poorly specified features — document findings as Gherkin |
| **Checklist-Based** | Regression testing, common defect patterns |

### Applying Techniques by Risk Level

| Risk Level | Required Techniques |
|------------|---------------------|
| **High** | EP + BVA + Decision Table + Statement + Branch coverage ≥90% |
| **Medium** | EP + BVA + Statement coverage ≥80% |
| **Low** | EP + Statement coverage ≥70% |

---

## Test Pyramid

```
        /  E2E  \           ← Few: critical user journeys
       / Integration \       ← Some: API + DB + service interactions
      /    Unit Tests   \    ← Many: isolated logic verification
     ─────────────────────
```

- **Unit tests**: 70% of test effort — fast, isolated, no I/O
- **Integration tests**: 20% of test effort — verify component interactions
- **E2E tests**: 10% of test effort — critical flows only

## Test Writing Standards

### AAA Pattern
Every test follows Arrange → Act → Assert:

```
// Arrange: set up preconditions and inputs
// Act: execute the behavior under test
// Assert: verify the expected outcome
```

### Naming Convention
Test names describe the behavior being tested:
- `test_{action}_{condition}_{expected_result}`
- `should {expected behavior} when {condition}`

### Independence
- Tests must not depend on execution order
- No shared mutable state between tests
- Each test sets up its own data and tears down after
- Use factories or fixtures for test data — never hardcoded shared objects

### Mocking
- Mock external dependencies (APIs, databases, file systems)
- Never call real services in unit tests
- Integration tests may use test databases or containers
- Document what is mocked and why

## Coverage Requirements

| Metric | Minimum | Target |
|--------|---------|--------|
| Line coverage | 80% | 90% |
| Branch coverage | 70% | 80% |
| Critical path coverage | 100% | 100% |

## Test Categories

### Unit Tests
- Test individual functions, methods, and classes in isolation
- Mock all dependencies
- Test happy path, edge cases, and error handling
- Aim for < 50ms per test
- **Apply**: Equivalence Partitioning for input domains, BVA for numeric/string length limits, Error Guessing for null/empty/type mismatches

### Integration Tests
- Test API endpoints with test database
- Verify request/response contracts
- Test authentication and authorization flows
- Test error responses and status codes
- **Apply**: Decision Tables for endpoints with multiple query parameters, State Transition for entity lifecycle (create → update → delete)

### UI Tests
- Test component rendering with expected props
- Test user interactions (clicks, inputs, navigation)
- Test conditional rendering and dynamic behavior
- Use Testing Library patterns: query by role, label, text — not by CSS selector
- **Apply**: State Transition for multi-step forms/wizards, Use Case Testing for user flows

### Gherkin Scenarios (Given-When-Then)
- Cover acceptance criteria from story definitions
- Include both happy path and error scenarios
- Keep scenarios focused — one behavior per scenario
- Use domain language from the business domain dictionary
- **Apply**: Use Case Testing (main success scenario → Given/When/Then; extensions → alternative scenarios)

### Contract Tests
- Verify API contracts between services
- Consumer-driven contract testing (Pact pattern)
- Breaking contract changes must fail the pipeline
- **Apply**: EP for request/response data types, BVA for payload size limits

### Performance Tests
- Define baseline metrics before testing
- Test under realistic load patterns
- Include ramp-up, steady-state, and spike scenarios
- Document response time, throughput, and error rate targets

## Security Testing

### SAST (Static)
- Run on every code change
- Check for: injection, hardcoded secrets, insecure patterns
- Zero critical/high findings policy

### DAST (Dynamic)
- Run against deployed test environments
- Check for: OWASP Top 10 vulnerabilities
- Include authentication bypass attempts

### Dependency Scanning
- Check for known vulnerabilities in dependencies
- Automated alerts for critical CVEs
- Update policy: critical within 24h, high within 1 week

## Test Data

- Use synthetic data — never production data
- Maintain a test data catalog for reuse
- Include edge cases: empty strings, nulls, max-length inputs, Unicode, special characters
- Date-sensitive tests must use fixed dates, not `now()`
