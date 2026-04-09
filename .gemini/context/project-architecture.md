# Project Architecture

> Referenced by: Architect agent, Backend/Frontend Developer agents, Code Reviewer
> Run `/project:setup` to fill this interactively, or complete manually before first use.

---

## Architecture Pattern

{REQUIRED — Describe the architecture pattern: layered, hexagonal, microservices, serverless, etc.}

### Backend Architecture

```
{REQUIRED — Architecture diagram. Choose the style that matches your project:}

Example (Layered):    Router/Controller → Service → Repository → Model
Example (Hexagonal):  Adapter → Port → Use Case → Domain Model
Example (Clean):      Controller → Use Case → Entity (with Gateways as outer ring)
Example (DDD):        Application Service → Domain Service → Aggregate → Entity/VO
```

**Rules**:
- Dependencies flow per your chosen architecture style (layered: downward, hexagonal/clean: inward)
- Each component has a single responsibility
- Dependency injection wired at the entry/outer layer
- No architectural boundary violations

### Frontend Architecture

```
{REQUIRED_IF_FRONTEND — Architecture diagram. Choose the style that matches your project:}

Example (Component-based):  Pages → Features → Components → Hooks → Services
Example (MVVM):             View → ViewModel → Model → Service
Example (Micro-Frontend):   Shell → Remote Module → Feature → Component
```

**Rules**:
- Follow the dependency rules of your chosen frontend architecture style
- Pages/views compose components — they don't contain business logic
- Presentational and container/feature components have clear separation
- State management and side effects are encapsulated (hooks, ViewModels, stores)
- API communication is abstracted behind a service layer

## Data Model

{REQUIRED — List key entities and their relationships}

| Entity | Description | Key Fields |
|--------|-------------|------------|
| {Entity} | {Description} | {Fields} |

## API Design

- **Style**: {REST / GraphQL / gRPC}
- **Versioning**: {URL path (/v1/) / Header / None}
- **Authentication**: {JWT / OAuth2 / API Key / Session}
- **Error format**: {Standardized error response structure}

## Non-Functional Requirements Strategy

| NFR | Strategy | Target |
|-----|----------|--------|
| Performance | {Caching, CDN, query optimization} | {Response time < Xms} |
| Scalability | {Horizontal scaling, load balancing} | {N concurrent users} |
| Security | {Auth, encryption, input validation} | {OWASP compliance} |
| Observability | {Logging, metrics, tracing} | {Centralized dashboard} |
| Availability | {Redundancy, failover, backups} | {X% uptime SLA} |
