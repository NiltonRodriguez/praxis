# Story: {STORY-NNN} — {Title}

**Epic**: {Epic Name}
**Source Requirements**: {FR-NNN, FR-NNN}
**Priority**: {Must / Should / Could}
**Effort**: {XS / S / M / L / XL}
**Sprint**: {Sprint number}

---

## Description

As a **{role}**,
I want to **{action}**,
so that **{benefit}**.

## Acceptance Criteria

### AC-1: {Criterion title}
```
Given {precondition}
When {action}
Then {expected result}
```

### AC-2: {Criterion title}
```
Given {precondition}
When {action}
Then {expected result}
```

### AC-3: {Error case}
```
Given {precondition}
When {invalid action}
Then {error response with message}
```

## AI Implementation Spec

> This section provides precise, unambiguous technical details for the implementing agent.
> It eliminates guesswork and prevents hallucination by specifying exactly what to build.

### Data Model

| Entity | Field | Type | Constraints | Notes |
|--------|-------|------|-------------|-------|
| {Entity} | {field_name} | {string/int/bool/datetime/FK} | {required, unique, max_length=N, nullable} | {default value, index, relation} |

### API Contracts

#### `{METHOD} /api/v1/{resource}`

**Request**:
```json
{
  "field": "type — constraints — example value"
}
```

**Response 200**:
```json
{
  "field": "type — example value"
}
```

**Response 4xx/5xx**:
```json
{
  "error": {
    "code": "{ERROR_CODE}",
    "message": "{Human-readable message}"
  }
}
```

**Validation Rules**:
- {field}: {rule} → {error code if violated}

### Business Logic (Service Layer)

```
FUNCTION {function_name}(params):
  1. Validate {business rule}
  2. Query {repository method} with {criteria}
  3. If {condition} → raise {ErrorType}({message})
  4. Transform {data} → {output format}
  5. Return {result}
```

### UI Components (if frontend story)

| Component | Props | State | Behavior |
|-----------|-------|-------|----------|
| {ComponentName} | `{prop}: {type}` | `{state}: {type}` | {What it renders and when} |

**User Flow**:
1. User sees {initial state}
2. User {action} → {component reaction}
3. On success → {navigation / feedback}
4. On error → {error display with message}

### File Map

| Layer | File Path | Purpose |
|-------|-----------|---------|
| Model | `{path/to/model.ext}` | {Entity definition} |
| Repository | `{path/to/repository.ext}` | {Data access methods} |
| Service | `{path/to/service.ext}` | {Business logic} |
| Router | `{path/to/router.ext}` | {Endpoint definition} |
| Component | `{path/to/Component.ext}` | {UI element} |
| Test | `{path/to/test.ext}` | {Test file} |

### Edge Cases & Error Handling

| Scenario | Input | Expected Behavior | HTTP Status |
|----------|-------|-------------------|-------------|
| {Empty input} | `null` / `""` | {Validation error} | 400 |
| {Not found} | {valid ID, no record} | {Not found error} | 404 |
| {Duplicate} | {existing unique field} | {Conflict error} | 409 |
| {Unauthorized} | {no/invalid token} | {Auth error} | 401 |

---

## Technical Notes

- **Architecture**: {Which components are affected}
- **Data model**: {New entities or modifications}
- **API**: {New or modified endpoints}
- **Frontend**: {New or modified components}

## Dependencies

- {STORY-NNN}: {Why this story depends on it}

## Blast Radius

> Files that **import, depend on, or are affected by** the files being changed. The developer must verify these dependents are not broken by the change. The full project test suite validates this automatically.

| Affected File | Dependents (files that import/use it) | Risk |
|---------------|---------------------------------------|------|
| `{path/to/affected.ext}` | `{path/to/dependent1.ext}`, `{path/to/dependent2.ext}` | {High / Medium / Low} |

## Scope Boundary

- Endpoints: {≤3}
- Components: {≤5}
- Estimated lines: {rough estimate}

## Definition of Done

- [ ] Code compiles, formats, lints, type-checks
- [ ] Cyclomatic complexity ≤10 per function
- [ ] Unit tests written and passing
- [ ] Integration tests written and passing (if applicable)
- [ ] **Full project test suite passes** (all existing tests still pass)
- [ ] Code review passed (including blast radius verification)
- [ ] All acceptance criteria verified
- [ ] Architecture pattern followed
- [ ] No hardcoded secrets
- [ ] Efficiency criteria met (no unbounded queries, caching defined, no polling where events exist)
