# Architecture Document — {Project Name}

**Date**: {YYYY-MM-DD}
**Author**: Architect Agent
**Version**: 1.0
**Readiness Score**: {0-100%}

---

## 1. System Overview

{High-level description of the system architecture.}

### Architecture Diagram

```
{ASCII or Mermaid diagram showing major components and data flow}
```

### Architecture Style
- **Pattern**: {Layered / Hexagonal / Microservices / Serverless / Monolith}
- **Communication**: {REST / GraphQL / gRPC / Event-driven}
- **Deployment**: {Single server / Container orchestration / Serverless}

## 2. Component Breakdown

### Component: {Name}
- **Responsibility**: {What this component does}
- **Internal structure**: {Layers or modules}
- **Dependencies**: {Other components it depends on}
- **Owned entities**: {Data model entities this component manages}

### Component: {Name}
{Repeat for each major component}

## 3. Data Model

### Entity-Relationship Diagram

```
{ASCII or Mermaid ER diagram}
```

### Entity: {Name}

| Field | Type | Constraints | Description |
|-------|------|------------|-------------|
| id | {type} | PK, auto-generated | Unique identifier |
| {field} | {type} | {constraints} | {description} |

**Relationships**:
- {Entity} has many {Related Entity}
- {Entity} belongs to {Parent Entity}

**Indexes**:
- {field(s)} — {purpose}

## 4. API Design

### {Resource} Endpoints

#### `{METHOD} /api/v1/{resource}`

**Description**: {What this endpoint does}
**Authentication**: Required / Public
**Rate Limit**: {requests/minute}

**Request**:
```json
{
  "{field}": "{type} — {description}"
}
```

**Response (200)**:
```json
{
  "{field}": "{type} — {description}"
}
```

**Error Responses**:
| Status | Description |
|--------|-------------|
| 400 | {Validation error} |
| 401 | {Not authenticated} |
| 403 | {Not authorized} |
| 404 | {Not found} |

## 5. Authentication & Authorization

- **Method**: {JWT / OAuth2 / Session / API Key}
- **Token lifecycle**: {Issuance, refresh, revocation}
- **Authorization model**: {RBAC / ABAC / per-resource}

### Roles & Permissions

| Role | Permissions |
|------|------------|
| {Role} | {Create, Read, Update, Delete — for which resources} |

## 6. NFR Strategies

| NFR ID | Requirement | Strategy | Target | Monitoring |
|--------|-------------|----------|--------|-----------|
| NFR-001 | {Requirement} | {Implementation approach} | {Metric} | {How observed} |

## 7. Integration Points

| External System | Integration Method | Data Format | Error Handling |
|----------------|-------------------|-------------|----------------|
| {System} | {REST API / MQ / SDK} | {JSON / XML / Protobuf} | {Retry / Circuit breaker} |

## 8. Technology Decisions

{List significant decisions. Full ADRs are in `_praxis-output/architecture/adrs/`}

| Decision | Choice | Rationale | ADR |
|----------|--------|-----------|-----|
| {Decision} | {Technology} | {Why} | ADR-{NNN} |
