# Workflow: System Design

**Phase**: Architect (Phase 4)
**Agent**: Architect
**Command**: `/architect:design`

## Purpose
Generate a comprehensive system architecture from validated requirements, covering component design, data model, API contracts, and NFR strategies.

## Input
- `_praxis-output/planning/PRD.md` (validated)
- `.gemini/context/project-architecture.md`
- `.gemini/context/tech-stack.md`
- `_praxis/guidelines/backend-architecture.md`
- `_praxis/guidelines/frontend-architecture.md`
- `_praxis/guidelines/knowledge-base.md` (router — always loaded)
- `_praxis/guidelines/architecture-styles-backend.md` (JIT via knowledge-base)
- `_praxis/guidelines/architecture-styles-frontend.md` (JIT via knowledge-base)
- `_praxis/guidelines/design-patterns.md` (JIT via knowledge-base)
- `_praxis/guidelines/integration-patterns.md` (JIT via knowledge-base)
- `_praxis/guidelines/agentic-architecture.md` (JIT — only for AI/agent systems)

## Output
- `_praxis-output/architecture/architecture.md`
- `_praxis-output/architecture/adrs/ADR-{NNN}.md` (as needed)

## Steps

### 1. Read Inputs
- Read validated PRD for functional and non-functional requirements
- Read project architecture patterns
- Read tech stack constraints
- Load knowledge base router: @_praxis/guidelines/knowledge-base.md
- Use the Architecture Style Decision Tree to select appropriate backend and frontend architecture styles

### 2. System Overview
- High-level architecture diagram (ASCII or Mermaid)
- Identify major system components
- Map data flow between components
- Identify external system integration points

### 3. Component Breakdown
For each major component:
- Name and responsibility
- Internal structure (layers, modules)
- Dependencies on other components
- Owned entities from data model

### 4. Data Model
- Entity-Relationship diagram (ASCII or Mermaid)
- For each entity:
  - Fields with types and constraints
  - Relationships (1:1, 1:N, N:M)
  - Indexes
  - Lifecycle (creation → active → archived → deleted)

### 5. API Design
For each endpoint:
- Method and path (e.g., `POST /api/v1/users`)
- Request schema (fields, types, validation rules)
- Response schema (success and error)
- Authentication requirement
- Rate limiting (if applicable)

### 6. Authentication & Authorization Model
- Authentication method (JWT, OAuth2, session, API key)
- Token lifecycle (issuance, refresh, revocation)
- Authorization model (RBAC, ABAC, per-resource)
- Role definitions and permissions matrix

### 7. NFR Strategies
For each non-functional requirement from the PRD:
- Implementation strategy
- Technology/tool choices
- Measurable target
- Monitoring approach

### 8. Integration Points
- External APIs and services
- Message queues / event buses
- Third-party dependencies
- Data exchange formats

### 9. Technology Decisions
For significant technology choices, create Architecture Decision Records:
- Document decision, context, alternatives considered, and rationale
- Write to `_praxis-output/architecture/adrs/ADR-{NNN}.md`

### 10. Use Architecture Template
Write the full document using: @_praxis/templates/architecture.md
