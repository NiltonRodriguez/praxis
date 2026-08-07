# Workflow: Gherkin Scenarios

**Phase**: Test (Phase 8)
**Agent**: Test Engineer
**Command**: `/test:gherkin {feature}`

## Purpose
Generate Given-When-Then acceptance test scenarios from story acceptance criteria, covering happy paths, error paths, and edge cases.

## Input
- `_praxis-output/stories/epics/**/{story-id}.md` (acceptance criteria)
- `.gemini/context/business-domain.md` (domain language)

## Output
- Gherkin feature files in test directories

## Steps

### 1. Read Acceptance Criteria
Extract all acceptance criteria from the specified story or feature.

### 2. Generate Scenarios
For each acceptance criterion:

**Happy path scenario**:
```gherkin
Feature: {Feature name}

  Scenario: {Description of expected behavior}
    Given {precondition}
    And {additional precondition}
    When {action}
    Then {expected result}
    And {additional expected result}
```

**Error path scenario**:
```gherkin
  Scenario: {Description of error case}
    Given {precondition}
    When {invalid action or missing data}
    Then {expected error response}
```

**Edge case scenarios**:
- Empty/null input
- Boundary values
- Concurrent operations
- Permission denied

### 3. Use Domain Language
- Use terms from `.gemini/context/business-domain.md`
- Scenarios should be readable by non-technical stakeholders
- Avoid implementation details in scenarios

### 4. Scenario Outline for Data-Driven Tests
When multiple inputs need the same flow:
```gherkin
  Scenario Outline: {Description}
    Given {precondition}
    When I submit <input>
    Then I should see <result>

    Examples:
      | input | result |
      | valid_data | success |
      | empty | error |
```
