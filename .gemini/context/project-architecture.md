# Project Architecture

> Fill this template with your project's architecture decisions.
> Referenced by: Architect agent, Backend/Frontend Developer agents, Code Reviewer

---

## Architecture Pattern

{Describe the architecture pattern used: layered, hexagonal, microservices, serverless, etc.}

### Backend Architecture

```
{Layer diagram — example:}

Router/Controller → Service → Repository → Model
       ↓                ↓           ↓          ↓
  Input validation  Business    Data access  Entity
  + routing         logic       + queries    definitions
```

**Rules**:
- Dependencies flow downward — never upward
- Each layer has a single responsibility
- Dependency injection wired at the entry layer (router/controller)
- No cross-layer shortcuts (e.g., router calling repository directly)

### Frontend Architecture

```
{Layer diagram — example:}

Pages → Components → Hooks → Services
  ↓         ↓          ↓        ↓
 Routes   Reusable   State    API calls
 + layout  UI units  + logic  + data
```

**Rules**:
- Pages compose components — they don't contain business logic
- Components are presentational where possible
- Hooks encapsulate state management and side effects
- Services handle API communication

## Data Model

{List key entities and their relationships}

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
