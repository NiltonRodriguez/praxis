# Test Strategy — {Project Name}

**Date**: {YYYY-MM-DD}
**Author**: Test Engineer Agent
**Version**: 1.0

---

## 1. Test Pyramid

```
        /   E2E   \           ← {N} tests: critical user journeys
       / Integration \         ← {N} tests: API + DB interactions
      /   Unit Tests    \      ← {N} tests: isolated logic
     ──────────────────────
```

| Level | Percentage | Scope | Tools |
|-------|-----------|-------|-------|
| Unit | 70% | Functions, methods, classes | {test runner} |
| Integration | 20% | Endpoints, services, DB | {test runner + test DB} |
| E2E | 10% | Critical user flows | {E2E tool} |

## 2. Coverage Targets

| Metric | Minimum | Target | Critical Components |
|--------|---------|--------|-------------------|
| Line coverage | 80% | 90% | 95% |
| Branch coverage | 70% | 80% | 90% |
| Critical path coverage | 100% | 100% | 100% |

## 3. Risk Classification

| Component | Risk Level | Rationale | Required Coverage |
|-----------|-----------|-----------|-------------------|
| {Component} | High | {Why it's high risk} | 95% + E2E |
| {Component} | Medium | {Why it's medium risk} | 80% |
| {Component} | Low | {Why it's low risk} | 70% |

## 4. ISTQB Test Design Techniques

> Techniques selected per component based on risk classification and input characteristics.
> Reference: `.gemini/guidelines/qa-guidelines.md` → ISTQB Test Design Techniques

| Component | Techniques Applied | Rationale |
|-----------|--------------------|-----------|
| {Component} | EP, BVA, Decision Table | {High risk, multiple conditions} |
| {Component} | EP, BVA | {Medium risk, numeric inputs} |
| {Component} | EP, State Transition | {Entity lifecycle} |
| {Component} | Pairwise | {Many input combinations} |
| {Component} | Use Case Testing | {Complex user flow} |

### Technique Application Details

**Equivalence Partitioning (EP)**: Identify valid and invalid partitions for each input.

| Input | Valid Partitions | Invalid Partitions |
|-------|------------------|--------------------|
| {input_name} | {valid range/set} | {null, empty, out-of-range} |

**Boundary Value Analysis (BVA)**: Define boundary test values.

| Input | Min | Min+1 | Max-1 | Max | Below Min | Above Max |
|-------|-----|-------|-------|-----|-----------|-----------|
| {input_name} | {val} | {val} | {val} | {val} | {val} | {val} |

**Decision Table**: Map conditions to expected outcomes.

| Condition 1 | Condition 2 | ... | Expected Result |
|-------------|-------------|-----|-----------------|
| T | T | ... | {outcome} |
| T | F | ... | {outcome} |
| F | T | ... | {outcome} |
| F | F | ... | {outcome} |

**State Transition**: Document valid state transitions.

| Current State | Event | Next State | Action |
|---------------|-------|------------|--------|
| {state} | {event} | {state} | {action} |

## 5. Critical Paths (E2E Required)

| # | User Journey | Steps | Pass Criteria |
|---|-------------|-------|---------------|
| 1 | {Journey name} | {Key steps} | {Expected outcome} |
| 2 | {Journey name} | {Key steps} | {Expected outcome} |

## 6. Testing Tools

| Purpose | Tool | Version |
|---------|------|---------|
| Test runner | {tool} | {version} |
| Assertion library | {tool} | {version} |
| Mocking | {tool} | {version} |
| Coverage | {tool} | {version} |
| E2E | {tool} | {version} |
| API testing | {tool} | {version} |

## 7. Test Data Strategy

- Source: Synthetic (never production data)
- Catalog: `{test data location}`
- Approach: Factory functions / Fixtures
- Date handling: Fixed dates (never `now()`)

## 8. CI/CD Integration

- Tests run on: {every push / PR / merge to main}
- Coverage gates: {minimum thresholds enforced in CI}
- Performance tests: {when run — nightly / pre-release}
