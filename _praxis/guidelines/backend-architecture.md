# Backend Architecture Guidelines

> Comprehensive patterns and principles for backend development.
> Referenced by: Architect, Backend Developer, Code Reviewer agents.
> Stack-agnostic patterns with Python and TypeScript examples where helpful.
> Deep-dive references: @_praxis/guidelines/architecture-styles-backend.md (16 architecture styles + decision matrix) | @_praxis/guidelines/design-patterns.md (GoF + DDD + architectural patterns) | @_praxis/guidelines/integration-patterns.md (API Gateway, BFF, Service Mesh, Messaging)

---

## §6.1: Layered Architecture

**What It Is:** Organizing code into horizontal layers with strict dependency rules. Each layer has a single responsibility, and dependencies only flow downward (upper layers depend on lower layers, never the reverse).

**Standard Layers:**

```
┌─────────────────────────┐
│  Router / Controller    │  ← Entry point: HTTP handling, input validation, auth
├─────────────────────────┤
│  Service                │  ← Business logic, orchestration, transaction boundaries
├─────────────────────────┤
│  Repository / DAO       │  ← Data access, query construction, persistence
├─────────────────────────┤
│  Model / Entity         │  ← Data structure definitions, schema, types
└─────────────────────────┘
```

**Responsibilities per Layer:**

| Layer | Responsibilities | Must NOT Do |
|-------|-----------------|-------------|
| **Router** | Parse HTTP requests, validate input schema, authenticate, route to service, format HTTP response | Contain business logic, call repository directly, access database |
| **Service** | Execute business rules, orchestrate repository calls, enforce invariants, manage transactions | Parse HTTP, format HTTP responses, construct SQL/queries |
| **Repository** | Construct queries, map database rows to entities, handle connection pooling | Contain business rules, validate input, know about HTTP |
| **Model** | Define data structures, field types, constraints, relationships | Contain behavior, access database, import from upper layers |

**When to Use:** The recommended starting point for small-to-medium applications with a single team, MVPs, and projects without complex domain logic. For mature projects or complex domains, evaluate alternative architecture styles using the Architecture Style Decision Tree in @_praxis/guidelines/knowledge-base.md. Document the architecture choice in an ADR.

**Trade-offs:**
- (+) Clear separation of concerns makes code testable, maintainable, and understandable
- (+) Each layer can be tested independently by mocking the layer below
- (+) Developers can work on different layers in parallel
- (-) Simple CRUD operations require touching 4 files — can feel like boilerplate for trivial features
- (-) Over-layering: adding unnecessary abstraction layers that don't carry their weight

**Anti-patterns:**
- **Fat Controller**: putting business logic in the router/controller instead of the service
- **Layer Skipping**: router calls repository directly, bypassing the service layer
- **Upward Dependency**: model or repository importing from router or service
- **Anemic Service**: service that just passes data through without business logic (if the service adds no value, the feature may not need a service layer)
- **God Service**: one service containing all business logic for multiple domains

---

## §6.2: Repository Pattern

**What It Is:** An abstraction layer between the service (business logic) and the data source (database). The repository encapsulates all data access logic, providing a collection-like interface to the service layer.

**How to Implement:**

```python
# Python — Repository interface
class UserRepository:
    def find_by_id(self, user_id: int) -> User | None: ...
    def find_by_email(self, email: str) -> User | None: ...
    def create(self, user: User) -> User: ...
    def update(self, user: User) -> User: ...
    def delete(self, user_id: int) -> None: ...
    def list_all(self, offset: int, limit: int) -> list[User]: ...
```

```typescript
// TypeScript — Repository interface
interface UserRepository {
  findById(userId: number): Promise<User | null>;
  findByEmail(email: string): Promise<User | null>;
  create(user: CreateUserDTO): Promise<User>;
  update(userId: number, data: UpdateUserDTO): Promise<User>;
  delete(userId: number): Promise<void>;
  listAll(offset: number, limit: number): Promise<User[]>;
}
```

**When to Use:** Whenever business logic needs to be tested independently of the database. This is the standard pattern — use it by default.

**Trade-offs:**
- (+) Services can be tested with mock repositories — no database needed for unit tests
- (+) Database technology can be changed without modifying business logic
- (+) Query logic consolidated in one place per entity — easy to optimize
- (-) Adds a layer of indirection for simple CRUD operations
- (-) Can lead to repository bloat if every possible query gets its own method

**Anti-patterns:**
- **Leaking ORM into Services**: returning ORM query builders from the repository — the service should receive plain entities, not query objects
- **Generic Repository**: implementing `Repository<T>` with only CRUD operations — loses domain expressiveness (e.g., `findActiveUsersByTeam` is more meaningful than `find({active: true, teamId})`)
- **Repository as Query Dumping Ground**: adding dozens of single-use query methods instead of composing filters

---

## §6.3: Service Layer Pattern

**What It Is:** The service layer encapsulates all business logic, orchestrates repository calls, enforces business invariants, and manages transaction boundaries. It is the "brain" of the application.

**How to Implement:**

```python
# Python — Service with business logic
class UserService:
    def __init__(self, user_repo: UserRepository, email_service: EmailService):
        self._user_repo = user_repo
        self._email_service = email_service

    def register_user(self, name: str, email: str) -> User:
        # 1. Validate business rules
        existing = self._user_repo.find_by_email(email)
        if existing:
            raise DuplicateEmailError(email)
        # 2. Execute business logic
        user = User(name=name, email=email, status="active")
        created = self._user_repo.create(user)
        # 3. Side effects
        self._email_service.send_welcome(created.email)
        return created
```

**Key Principles:**
- Services receive dependencies through constructor injection — never import repositories at module level
- One public method per business operation — keep methods focused on a single business action
- Business rules live in the service, not in the router or repository
- Transaction boundaries are managed at the service level (one service method = one transaction)
- Services can call other services when orchestration crosses domain boundaries

**When to Use:** Always for operations that involve business rules, multiple repository calls, or side effects. For pure pass-through CRUD with no business logic, evaluate whether the service adds value.

**Trade-offs:**
- (+) Business logic is centralized, testable, and reusable across different entry points (API, CLI, background jobs)
- (+) Transaction management is explicit and controlled
- (-) Simple CRUD pass-through services add boilerplate without business value
- (-) Cross-service calls can create hidden coupling

**Anti-patterns:**
- **Transaction Script in Router**: putting the business logic sequence directly in the route handler
- **Service calling Service calling Service**: deep service chains create coupling and make transactions hard to reason about — prefer 2 levels maximum
- **Side Effects in Repository**: sending emails, publishing events, or logging business actions in the repository layer
- **Implicit Transactions**: relying on ORM auto-commit instead of explicitly managing transaction boundaries

---

## §6.4: Dependency Injection

**What It Is:** A technique where a component receives its dependencies from the outside (constructor, parameter) rather than creating them internally. This enables testability, swappability, and loose coupling.

**How to Implement:**

```python
# Python — Constructor injection (preferred)
class OrderService:
    def __init__(
        self,
        order_repo: OrderRepository,
        product_repo: ProductRepository,
        payment_gateway: PaymentGateway,
    ):
        self._order_repo = order_repo
        self._product_repo = product_repo
        self._payment = payment_gateway
```

```typescript
// TypeScript — Constructor injection
class OrderService {
  constructor(
    private readonly orderRepo: OrderRepository,
    private readonly productRepo: ProductRepository,
    private readonly paymentGateway: PaymentGateway,
  ) {}
}
```

**Composition Root:** Wire dependencies together at the application entry point — not scattered throughout the codebase.

```python
# Python — Composition root (main.py or dependency container)
user_repo = SqlUserRepository(db_session)
email_service = SmtpEmailService(smtp_config)
user_service = UserService(user_repo, email_service)
```

**When to Use:** Always for services, repositories, and any component with external dependencies. Skip for pure utility functions with no dependencies.

**Trade-offs:**
- (+) Components can be tested with mock dependencies — no database, no external services
- (+) Swapping implementations (SQL → NoSQL, SMTP → SendGrid) requires changing only the composition root
- (+) Dependencies are explicit — easy to see what a component needs
- (-) More boilerplate for wiring — mitigated by DI containers in larger projects
- (-) Can be over-applied to simple functions that don't need it

**Anti-patterns:**
- **Service Locator**: components fetch dependencies from a global registry instead of receiving them — hides dependencies, hard to test
- **Import-time Coupling**: `from app.repositories import user_repo` at module level — creates global state and prevents testing with different implementations
- **Over-Injection**: injecting 10+ dependencies into one constructor — signals the class has too many responsibilities (violates SRP)

---

## §6.5: Error Handling Architecture

**What It Is:** A structured approach to errors that distinguishes between client errors (invalid input, not found, unauthorized), business rule violations, and system errors (database down, network timeout) — each handled differently.

**Error Hierarchy:**

```
AppError (base)
├── ValidationError (400)     ← Invalid input, schema violation
├── NotFoundError (404)       ← Resource does not exist
├── ConflictError (409)       ← Duplicate, state conflict
├── UnauthorizedError (401)   ← Not authenticated
├── ForbiddenError (403)      ← Not authorized for this action
├── BusinessRuleError (422)   ← Domain invariant violation
└── ExternalServiceError (502) ← Upstream service failure
```

**Structured Error Response:**

```json
{
  "error": {
    "code": "DUPLICATE_EMAIL",
    "message": "A user with this email already exists.",
    "field": "email",
    "details": {}
  }
}
```

**How to Implement:**
- Define a base error class with code, message, and HTTP status — all application errors extend it
- Throw domain-specific errors from the service layer — never throw generic exceptions
- Catch and translate errors at the router layer — map error types to HTTP responses
- Never expose stack traces, SQL errors, or internal paths to clients
- Log full error context server-side (operation, input, stack trace) while returning sanitized messages to clients
- Use a global error handler middleware to catch unhandled errors and return 500 with generic message

**When to Use:** Always. Every backend needs a consistent error handling strategy.

**Trade-offs:**
- (+) Consistent error responses across all endpoints — clients can reliably parse errors
- (+) Error types guide the developer: "is this a client error or a server error?"
- (+) Logging full context server-side while protecting clients from internal details
- (-) Requires upfront investment in defining the error hierarchy
- (-) Error codes need documentation and maintenance

**Anti-patterns:**
- **Bare Catch-All**: `except Exception: return 500` — loses all error context and returns unhelpful responses
- **Inconsistent Formats**: some endpoints return `{error: "..."}`, others return `{message: "..."}`, others return plain strings
- **Leaking Internals**: returning database error messages, file paths, or stack traces to clients
- **Error Swallowing**: catching errors and silently continuing — hides bugs and data corruption
- **HTTP Status Abuse**: returning 200 for everything with error details in the body

---

## §6.6: Authentication & Authorization Patterns

**What It Is:** Authentication verifies identity ("who are you?"), authorization verifies permissions ("what can you do?"). These are separate concerns that should be implemented as separate middleware.

**JWT Authentication Flow:**

```
Client → POST /auth/login (email, password)
Server → Validate credentials → Issue JWT (short-lived, 15-60min) + Refresh Token (long-lived)
Client → Include JWT in Authorization: Bearer {token} header on subsequent requests
Server → Verify JWT signature + expiry → Extract user identity → Proceed to authorization
```

**Authorization Patterns:**

| Pattern | When to Use | Implementation |
|---------|-------------|----------------|
| **RBAC (Role-Based)** | Simple apps with few roles (admin, user, viewer) | Check `user.role` against required role per endpoint |
| **ABAC (Attribute-Based)** | Complex rules based on user attributes, resource attributes, or context | Policy engine evaluating conditions (e.g., "user.department == resource.department") |
| **Resource-Based** | Users own resources and can only access their own | Check `resource.owner_id == authenticated_user.id` at the repository/service level |

**How to Implement:**
- Authentication as middleware: runs before the route handler, attaches `user` to the request context
- Authorization as middleware or decorator: checks permissions after authentication, before business logic
- Never implement auth checks inside business logic — keep it at the entry layer
- Deny by default: if no permission is explicitly granted, deny access
- Use constant-time comparison for credential and token validation to prevent timing attacks

**When to Use:** Any application with user accounts or multi-user access. Even single-user apps need auth if exposed to a network.

**Trade-offs:**
- JWT (+): stateless, scalable, no server-side session storage needed; (-): cannot revoke without a blocklist, size grows with claims
- Session (+): easily revocable, server controls lifecycle; (-): requires server-side storage, scaling complexity
- RBAC (+): simple to implement and understand; (-): cannot handle fine-grained rules
- ABAC (+): handles complex policies; (-): harder to audit, policy engine adds complexity

**Anti-patterns:**
- **Client-Side Auth Only**: relying on frontend route guards without server-side verification
- **Auth in Business Logic**: scattering authorization checks throughout services instead of centralizing in middleware
- **Long-Lived JWTs**: tokens valid for days or weeks without refresh mechanism — increases compromise window
- **Shared Secrets**: using the same JWT signing key across environments or services
- **Missing Token Revocation**: no way to invalidate compromised tokens before expiry

---

## §6.7: Database Patterns

**What It Is:** Patterns for reliable, performant, and maintainable data access including migrations, connection management, query optimization, and data integrity.

**Migration Strategy:**
- Use forward-only migrations with descriptive names: `001_create_users_table`, `002_add_email_index`
- Every migration must be reversible (include both up and down/rollback)
- Never modify a published migration — create a new one
- Test migrations against production-like data volumes before deploying

**Connection Pooling:**
- Use connection pools for all database access — never open/close connections per request
- Configure pool size based on expected concurrency (typically CPU cores * 2 + disk spindles)
- Set connection timeouts to prevent leaked connections from exhausting the pool

**Query Optimization:**
- Create indexes for all columns used in WHERE clauses, JOINs, and ORDER BY
- Use `EXPLAIN/ANALYZE` to verify query plans for queries touching large tables
- Implement pagination (OFFSET/LIMIT or cursor-based) for all list endpoints — never return unbounded results
- Select only needed columns — avoid `SELECT *` in production queries

**N+1 Query Prevention:**
- Use eager loading (JOIN or subquery) when you know you'll need related data
- Use lazy loading only when related data is rarely accessed
- Monitor query counts per request — alert when a single request generates more than a threshold (e.g., 10 queries)

**When to Use:** These patterns apply to every project with a database.

**Anti-patterns:**
- **No Migrations**: modifying schema directly in production — no history, no rollback
- **SELECT * Everywhere**: fetching all columns when only 2 are needed — wasted bandwidth and memory
- **Missing Indexes**: full table scans on frequently queried columns — degrades with data growth
- **Connection Leak**: opening connections without closing them — eventually exhausts the pool
- **Raw Queries with Concatenation**: `f"SELECT * FROM users WHERE name = '{name}'"` — SQL injection vulnerability

---

## §6.8: API Design Patterns

**What It Is:** Conventions for designing consistent, predictable, and developer-friendly REST APIs.

**URL Conventions:**

```
GET    /api/v1/users           → List users (paginated)
POST   /api/v1/users           → Create user
GET    /api/v1/users/{id}      → Get single user
PUT    /api/v1/users/{id}      → Full update user
PATCH  /api/v1/users/{id}      → Partial update user
DELETE /api/v1/users/{id}      → Delete user
GET    /api/v1/users/{id}/orders → List user's orders (nested resource)
```

**Pagination:**

```json
{
  "data": [...],
  "pagination": {
    "total": 150,
    "page": 2,
    "per_page": 20,
    "total_pages": 8
  }
}
```

- Default page size: 20, maximum: 100
- Use cursor-based pagination for large datasets or real-time data
- Always return pagination metadata in list responses

**Filtering and Sorting:**

```
GET /api/v1/users?status=active&sort=-created_at&fields=id,name,email
```

- Filter by query parameters — validate against allowed fields
- Sort with `-` prefix for descending: `sort=name` (ASC), `sort=-name` (DESC)
- Field selection with `fields` parameter for sparse responses

**Versioning:**
- Use URL path versioning: `/api/v1/`, `/api/v2/`
- Maintain backward compatibility within a version — breaking changes require a new version
- Document deprecation timelines when retiring old versions

**When to Use:** Any backend exposing HTTP endpoints. These conventions reduce decision fatigue and create consistency across endpoints.

**Trade-offs:**
- URL versioning (+): explicit, cacheable, easy to route; (-): URL proliferation
- Header versioning (+): clean URLs; (-): less visible, harder to test in browser
- Cursor pagination (+): stable under concurrent writes; (-): cannot jump to arbitrary page

**Anti-patterns:**
- **Inconsistent URL Patterns**: mixing `/getUsers`, `/users/list`, `/api-users` in the same API
- **No Versioning**: breaking changes applied to existing endpoints — breaks all clients simultaneously
- **Unbounded Lists**: returning all records without pagination — crashes on large datasets
- **Verb in URL**: `/api/v1/getUser/123` instead of `GET /api/v1/users/123`
- **Inconsistent Response Shapes**: different endpoints returning data in different wrapper structures

---

## §6.9: CQRS vs. CRUD

**What It Is:** CQRS (Command Query Responsibility Segregation) separates read operations (queries) from write operations (commands) into different models. CRUD (Create, Read, Update, Delete) uses a single model for both.

**When to Use CRUD:**
- Standard business applications with balanced read/write ratios
- Simple domain models without complex read requirements
- Small to medium data volumes
- Team familiarity with traditional patterns

**When to Use CQRS:**
- Read-heavy applications (dashboards, reporting) where read models differ significantly from write models
- Complex domains where the write model needs to enforce invariants that the read model doesn't need
- Systems requiring different scaling for reads vs. writes
- Event-sourced systems where command processing and query processing naturally differ

**How to Implement (Lightweight CQRS):**
- Separate read DTOs from write DTOs — even without separate databases
- Use different repository methods for commands vs. queries (e.g., `save()` vs. `findDashboardSummary()`)
- Consider read-optimized views or materialized views for complex query patterns

**Trade-offs:**
- CRUD (+): simple, well-understood, less code; (-): complex reads force awkward transformations
- CQRS (+): optimized reads and writes independently, better for complex domains; (-): more code, eventual consistency complexity, harder to debug

**Anti-patterns:**
- **CQRS Everywhere**: applying CQRS to simple CRUD entities that don't benefit from it — unnecessary complexity
- **Write Model for Reads**: forcing read consumers to use the write model's structure — inefficient and leaky
- **Ignoring Consistency**: CQRS with separate stores but no handling of eventual consistency — leads to stale reads without awareness

---

## §6.10: Caching Strategies

**What It Is:** Storing frequently accessed data in fast storage (memory, Redis) to reduce database load and improve response times.

**Patterns:**

| Pattern | Description | When to Use |
|---------|-------------|-------------|
| **Cache-Aside** | Application checks cache first, loads from DB on miss, writes to cache | Default pattern for most read-heavy scenarios |
| **Write-Through** | Application writes to cache and DB simultaneously | When stale reads are unacceptable |
| **Write-Behind** | Application writes to cache, asynchronously syncs to DB | High write throughput, eventual consistency acceptable |
| **Read-Through** | Cache itself loads data from DB on miss | When using a caching framework with loader support |

**TTL (Time-To-Live) Guidelines:**
- Highly dynamic data (user sessions, real-time prices): 1-5 minutes
- Moderately dynamic data (product listings, user profiles): 5-30 minutes
- Rarely changing data (configuration, static content): 1-24 hours
- Never cache without a TTL — stale cache without expiry is a bug source

**Cache Invalidation:**
- Invalidate on write: when data is updated, explicitly remove or update the cache entry
- Event-based invalidation: invalidate cache when domain events are published
- Do not cache user-specific data in shared caches without proper key isolation

**When to Use:** When you have data that is read frequently, changes infrequently, and database query time is a bottleneck. Do not pre-optimize — measure first, cache where needed.

**Anti-patterns:**
- **Cache Without Invalidation**: caching data that changes but never invalidating — users see stale data indefinitely
- **Caching Everything**: caching data that changes on every request — cache management overhead exceeds the benefit
- **No TTL**: cache entries that live forever — memory grows unbounded, stale data accumulates
- **Cache Stampede**: many concurrent requests miss the cache simultaneously and all query the DB — use locking or request coalescing

---

## §6.11: Configuration Management

**What It Is:** Managing application settings, secrets, and environment-specific values through a structured hierarchy that separates code from configuration.

**12-Factor App Principles:**
- Store configuration in environment variables — never in source code
- One codebase, many deploys — configuration makes each deploy unique
- No distinction between "environments" in code — only in configuration

**Configuration Hierarchy:**

```
1. Default values (in code — non-sensitive defaults only)
2. Configuration files (per environment — committed to version control for non-secrets)
3. Environment variables (override file-based config — primary for deployment)
4. Secrets manager (for sensitive values — never in env vars in production)
```

**How to Implement:**
- Use a configuration module that loads from env vars with validated defaults
- Validate all configuration at startup — fail fast if required values are missing
- Use typed configuration (Pydantic Settings, typed env parsers) — avoid stringly-typed config
- Document all configuration variables in `.env.example` with descriptions

**Anti-patterns:**
- **Hardcoded Secrets**: API keys, database passwords, or tokens in source code
- **Env Vars for Complex Config**: serializing JSON or multiline values into environment variables — use config files
- **No Validation**: application starts with missing config and fails later on first use — hard to debug
- **Shared Secrets Across Environments**: using production database credentials in development

---

## §6.12: Middleware & Cross-Cutting Concerns

**What It Is:** Functionality that applies across all or most requests — authentication, logging, error handling, rate limiting, CORS — implemented as middleware that wraps route handlers.

**Standard Middleware Stack (order matters):**

```
1. Request ID / Correlation ID  ← Assign unique ID for request tracing
2. Logging                      ← Log request start (method, path, source IP)
3. CORS                         ← Handle Cross-Origin Resource Sharing headers
4. Rate Limiting                ← Reject requests exceeding rate limits
5. Authentication               ← Verify JWT/session, attach user to context
6. Authorization                ← Check permissions for the requested resource
7. Input Validation             ← Validate request body/params against schema
8. Route Handler                ← Execute business logic
9. Error Handler                ← Catch errors, format response, log details
10. Response Logging            ← Log response status, duration
```

**How to Implement:**
- Each middleware does one thing and passes control to the next
- Middleware should be composable — easy to add, remove, or reorder
- Request-scoped data (user, correlation ID) passed via request context, not global state
- Error-handling middleware is the outermost wrapper — catches everything

**When to Use:** Any multi-endpoint backend. Even small APIs benefit from consistent logging, error handling, and CORS configuration.

**Anti-patterns:**
- **Global State for Request Data**: storing request-specific data in module-level variables — breaks under concurrency
- **Auth in Route Handlers**: duplicating authentication checks in every handler instead of using middleware
- **Missing Correlation ID**: no way to trace a request through logs across services — critical for debugging
- **Order-Independent Thinking**: putting authentication after route handling, or rate limiting after expensive business logic

This compendium provides the architectural foundation for backend development within the PRAXIS framework, ensuring implementing agents make consistent, well-reasoned architectural decisions aligned with industry best practices.
