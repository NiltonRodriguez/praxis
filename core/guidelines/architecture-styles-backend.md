# Backend Architecture Styles

> Comprehensive catalog of backend architecture styles with consistent analysis.
> Ordered by historical evolution to show why each style emerged.
> Referenced by: Architect agent (JIT via knowledge-base.md).

---

## Analysis Template

Each style follows this structure:
- **What It Is & Origin** — definition and historical context
- **Components & Structure** — key parts and their relationships
- **How It Works** — typical request/data flow
- **Ideal Use Cases** — when this style shines
- **When NOT to Use** — cases where this style creates more problems than it solves
- **Trade-offs** — advantages and disadvantages
- **Anti-patterns** — common implementation mistakes
- **Related** — cross-references to patterns and other styles

---

## §9.1: Monolithic Layered Architecture (N-Tier)

**What It Is:** The traditional architecture where the entire application is a single deployable unit organized into horizontal layers (Presentation → Business Logic → Data Access → Database). Originated in enterprise computing in the 1990s as a response to spaghetti code.

**Components & Structure:**

```
┌─────────────────────────────────┐
│  Presentation Layer             │  ← UI or API endpoints
├─────────────────────────────────┤
│  Business Logic Layer           │  ← Rules, validation, orchestration
├─────────────────────────────────┤
│  Data Access Layer              │  ← ORM, repositories, queries
├─────────────────────────────────┤
│  Database                       │  ← Single shared database
└─────────────────────────────────┘
```

**How It Works:** Request enters through the presentation layer, flows down through business logic to data access, queries the database, and returns up through the same layers. Each layer only calls the layer directly below it.

**Ideal Use Cases:**
- Small to medium applications with a single team
- Rapid prototyping and MVPs
- Applications with low deployment complexity requirements
- Personal projects and side projects

**When NOT to Use:**
- Teams of 10+ needing independent deployment
- Systems requiring independent scaling of specific components
- Applications where failure isolation between features is critical

**Trade-offs:**
- (+) Simple to understand, develop, test, and deploy
- (+) Single codebase, single deployment, single database — minimal operational overhead
- (+) Excellent for getting started quickly
- (-) Scaling means scaling the entire application, even if only one feature is overloaded
- (-) A bug in one feature can crash the entire application
- (-) As the codebase grows, builds slow down and changes become riskier

**Anti-patterns:**
- **Layer skipping:** presentation calling data access directly, bypassing business logic
- **Upward dependencies:** data access importing from business logic layer
- **The Big Ball of Mud:** over time, layers dissolve as shortcuts accumulate

**Related:** Backend implementation patterns (§6.1-6.12) describe how to build inside this style. Modular Monolith (§9.2) is the modern evolution.

---

## §9.2: Modular Monolith

**What It Is:** A single deployable unit — like a traditional monolith — but internally organized into well-defined, loosely coupled modules with explicit boundaries. Each module owns its domain, data, and internal structure. The "renaissance" of the monolith, addressing the monolith's weaknesses without microservices' complexity.

**Components & Structure:**

```
┌──────────────────────────────────────────────┐
│  Single Deployment Unit                       │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ Module A  │  │ Module B  │  │ Module C  │  │
│  │ ┌──────┐  │  │ ┌──────┐  │  │ ┌──────┐  │  │
│  │ │Routes│  │  │ │Routes│  │  │ │Routes│  │  │
│  │ │Service│ │  │ │Service│ │  │ │Service│ │  │
│  │ │Repo  │  │  │ │Repo  │  │  │ │Repo  │  │  │
│  │ │Model │  │  │ │Model │  │  │ │Model │  │  │
│  │ └──────┘  │  │ └──────┘  │  │ └──────┘  │  │
│  └──────────┘  └──────────┘  └──────────┘   │
│                Shared Kernel                  │
└──────────────────────────────────────────────┘
```

**How It Works:** Modules communicate through well-defined public APIs (function calls, not HTTP). Each module has its own layered structure internally. The Shared Kernel contains cross-cutting types that multiple modules need. Modules can be extracted into separate services later via the Strangler Fig pattern (§11.4).

**Ideal Use Cases:**
- Teams that want structure but not distributed system complexity
- Greenfield projects that might evolve toward microservices later
- Single-team projects that value clean boundaries
- The default "good" architecture choice for most new projects

**When NOT to Use:**
- Multiple teams needing independent deployment cycles
- Systems with dramatically different scaling requirements per module
- Polyglot teams needing different tech stacks per module

**Trade-offs:**
- (+) Simplicity of single deployment with the structure of well-defined boundaries
- (+) Modules can be extracted into services if needed — low future investment
- (+) In-process communication is faster and simpler than inter-service communication
- (+) Single database transaction across modules is possible
- (-) Requires discipline to maintain module boundaries — no compile-time enforcement in most languages
- (-) Still scales as a single unit

**Anti-patterns:**
- **Shared database tables across modules:** each module should own its tables exclusively
- **Reaching into another module's internals:** only use the module's public API
- **Monolith in disguise:** calling it "modular" but having no actual boundaries

**Related:** Strangler Fig Pattern (§11.4) for extracting modules into services. Facade (§11.2) for defining module public APIs.

---

## §9.3: Pipe and Filter Architecture

**What It Is:** Processing is organized as a chain of independent filters connected by pipes. Each filter performs a single transformation on the data, then passes the result to the next filter. Originated in Unix (1970s) where shell commands like `cat file | grep "error" | sort | uniq -c` embody this pattern.

**Components & Structure:**

```
Input → [Filter A] → pipe → [Filter B] → pipe → [Filter C] → Output
```

- **Filter:** An independent processing step that transforms data. Stateless, no knowledge of other filters
- **Pipe:** The connector that passes output of one filter as input to the next

**How It Works:** Data enters the pipeline, flows through filters sequentially (or in parallel branches), and exits as the final output. Each filter can be replaced, reordered, or parallelized independently.

**Ideal Use Cases:**
- Data processing pipelines (ETL, data migration)
- Compiler design (lexer → parser → AST → optimizer → code generator)
- Media processing (decode → resize → watermark → encode)
- Log processing and analytics pipelines

**When NOT to Use:**
- Interactive applications requiring real-time user feedback
- Systems where processing steps need to share state
- Applications where the processing order changes dynamically per request

**Trade-offs:**
- (+) Each filter is independently testable, replaceable, and reusable
- (+) Easy to add new processing steps without modifying existing filters
- (+) Naturally parallelizable — filters can run on different threads/processes
- (-) Not suitable for interactive systems — designed for batch/stream processing
- (-) Error handling across filters is complex — where does a failed filter report?
- (-) Each pipe introduces serialization/deserialization overhead

**Anti-patterns:**
- **Stateful filters:** filters that depend on processing history — breaks independence
- **Mega-filter:** one filter doing all the work, making the pipeline pointless

---

## §9.4: Microkernel Architecture (Plugin Architecture)

**What It Is:** A minimal core system provides essential functionality, extended by independently developed plugins that add features without modifying the core. The core defines extension points; plugins implement them.

**Components & Structure:**

```
┌──────────────────────────────────────┐
│  Plugin A  │  Plugin B  │  Plugin C  │
├──────────────────────────────────────┤
│          Core System                  │
│    (routing, plugin loading,          │
│     base functionality)               │
└──────────────────────────────────────┘
```

**How It Works:** The core provides a registry and lifecycle management for plugins. Plugins register capabilities at startup. The core routes requests to the appropriate plugin. Plugins extend the system without modifying core code.

**Ideal Use Cases:**
- IDEs and text editors (VS Code extensions, IntelliJ plugins)
- Payment platforms (add new payment gateways as plugins)
- CMS systems (WordPress, Drupal plugin model)
- Systems where third parties extend functionality

**When NOT to Use:**
- Systems where the "core" is the bulk of the logic
- Applications with tightly integrated features that can't be meaningfully separated
- Performance-critical systems where plugin loading overhead is unacceptable

**Trade-offs:**
- (+) Core is stable and minimal — most changes happen in plugins
- (+) Third parties can extend without access to core code
- (+) Plugins can be deployed and updated independently
- (-) Plugin API design is critical — a poor API constrains all future plugins
- (-) Plugin interactions can create unexpected conflicts
- (-) Testing all plugin combinations is combinatorially complex

**Anti-patterns:**
- **Unstable plugin API:** breaking plugin contracts with core updates
- **Core bloat:** moving plugin logic into the core "for convenience"

---

## §9.5: Service-Oriented Architecture (SOA)

**What It Is:** Application built as a collection of services that communicate over a network using standardized protocols. Emerged in the early 2000s in enterprise contexts, typically with an Enterprise Service Bus (ESB) as the communication backbone.

**Components & Structure:**

```
┌──────────┐  ┌──────────┐  ┌──────────┐
│ Service A │  │ Service B │  │ Service C │
└─────┬─────┘  └─────┬─────┘  └─────┬─────┘
      │               │               │
┌─────┴───────────────┴───────────────┴─────┐
│         Enterprise Service Bus (ESB)        │
│   (routing, transformation, orchestration)  │
└─────────────────────────────────────────────┘
```

**Lessons from SOA that survived:**
- Service contracts and well-defined interfaces
- Loose coupling between services
- Service reusability across applications
- The idea that services should be independently deployable

**What failed:**
- ESB became a centralized bottleneck ("smart pipes, dumb endpoints")
- Heavy XML/SOAP standards created integration overhead
- Governance bureaucracy slowed development

**Why It Matters Today:** SOA's failures directly led to microservices. Understanding SOA helps avoid repeating its mistakes — particularly putting too much logic in the communication layer.

**Anti-patterns:**
- **Smart Pipes:** putting business logic in the ESB — the opposite of microservices' "smart endpoints, dumb pipes"
- **Vendor Lock-in:** SOA tools and ESBs were typically proprietary and expensive

---

## §9.6: Microservices Architecture

**What It Is:** Application structured as a collection of small, independently deployable services, each owning a bounded context and its own data store. Services communicate via lightweight protocols (HTTP/REST, gRPC, messaging). Term popularized by Martin Fowler and James Lewis (2014).

**Components & Structure:**

```
┌──────────┐  ┌──────────┐  ┌──────────┐
│ Service A │  │ Service B │  │ Service C │
│  ┌────┐   │  │  ┌────┐   │  │  ┌────┐   │
│  │ DB │   │  │  │ DB │   │  │  │ DB │   │
│  └────┘   │  │  └────┘   │  │  └────┘   │
└──────────┘  └──────────┘  └──────────┘
       │              │              │
       └──── API Gateway / Mesh ─────┘
```

**How It Works:** Each service is a mini-application with its own data store, deployed independently. Services communicate through APIs (synchronous) or messages (asynchronous). An API Gateway (§12.1) routes external requests. A Service Mesh (§12.3) handles inter-service communication.

**Ideal Use Cases:**
- Large teams (3+ teams) needing independent deployment
- Systems with dramatically different scaling requirements per feature
- Polyglot environments where different services benefit from different tech stacks
- Organizations with mature DevOps practices (CI/CD, monitoring, container orchestration)

**When NOT to Use:**
- Small teams (1-3 developers) — operational overhead outweighs benefits
- Greenfield projects without clear domain boundaries
- Teams without container/orchestration experience
- When you can't afford the operational complexity (monitoring, distributed tracing, service mesh)

**Trade-offs:**
- (+) Independent deployment, scaling, and technology selection per service
- (+) Failure isolation — one service crash doesn't take down the system
- (+) Teams own their services end-to-end
- (-) Distributed system complexity: network failures, eventual consistency, distributed transactions
- (-) Operational overhead: monitoring, tracing, deployment pipelines per service
- (-) Data consistency across services requires patterns like Saga (§11.4) and Outbox (§11.4)

**Anti-patterns:**
- **Distributed Monolith:** microservices that must be deployed together — all the complexity, none of the benefits
- **Shared database:** services accessing the same database tables — breaks data ownership
- **Chatty services:** services making dozens of synchronous calls per request — cascading latency

**Related:** API Gateway (§12.1), Service Mesh (§12.3), Saga (§11.4), Circuit Breaker (§11.4), BFF (§12.2).

---

## §9.7: Reactive Architecture

**What It Is:** Systems designed around the four principles of the Reactive Manifesto (2014): Responsive, Resilient, Elastic, and Message-Driven. Backpressure — managing the flow rate of data to prevent overwhelming consumers — is a central concept.

**Components & Structure:**

```
┌─────────────────────────────────────────────┐
│              Responsive                      │
│  (consistent response times under load)      │
├──────────────────┬──────────────────────────┤
│    Resilient      │       Elastic            │
│  (self-healing)   │  (scales up/down)        │
├──────────────────┴──────────────────────────┤
│           Message-Driven                     │
│  (async messaging, backpressure)             │
└─────────────────────────────────────────────┘
```

**How It Works:** Components communicate through asynchronous messages. When a consumer can't keep up, backpressure signals the producer to slow down (instead of dropping messages or crashing). The system self-heals by restarting failed components and scales by adding/removing processing instances.

**Ideal Use Cases:**
- High-concurrency systems (thousands of concurrent users/connections)
- Real-time data processing and streaming
- IoT platforms handling continuous sensor data
- Chat/collaboration systems with persistent connections

**When NOT to Use:**
- Simple CRUD applications with low concurrency
- Teams unfamiliar with asynchronous programming paradigms
- Applications where synchronous request-response is perfectly adequate

**Trade-offs:**
- (+) Handles massive concurrency efficiently (non-blocking I/O)
- (+) Self-healing and elastic by design
- (+) Backpressure prevents cascading failures under load
- (-) Steep learning curve — async programming is harder to reason about and debug
- (-) Testing asynchronous flows is more complex than synchronous ones
- (-) Stack traces are often unhelpful in async systems

**Anti-patterns:**
- **Blocking inside reactive flows:** one synchronous database call blocks the entire event loop
- **Ignoring backpressure:** producing faster than consumers can process — leads to OOM or dropped messages

---

## §9.8: Event-Driven Architecture (EDA)

**What It Is:** System designed around the production, detection, and reaction to events. Events are immutable facts about something that happened. Components are loosely coupled: producers emit events without knowing who consumes them.

**Components & Structure:**

```
┌──────────┐     ┌─────────────┐     ┌──────────┐
│ Producer  │────▶│ Event Broker │────▶│ Consumer  │
│ (emits)   │     │ (routes)     │     │ (reacts)  │
└──────────┘     └─────────────┘     └──────────┘
                        │
                        ▼
                 ┌──────────┐
                 │ Consumer  │
                 │ (reacts)  │
                 └──────────┘
```

**How It Works:** A producer publishes an event to a broker (message queue, event stream). The broker delivers it to all registered consumers. Consumers act independently and asynchronously. New consumers can be added without modifying producers.

**Ideal Use Cases:**
- Systems with complex workflows spanning multiple services
- Real-time notifications and activity feeds
- Audit trail requirements (events are a natural audit log)
- Systems where new features often react to existing business events

**When NOT to Use:**
- Simple synchronous request-response applications
- When strong consistency is required across all operations
- When the team lacks monitoring tools for asynchronous flows

**Trade-offs:**
- (+) Loose coupling — producers and consumers are independent
- (+) Natural audit trail — events record everything that happened
- (+) Easy to add new consumers (new features) without changing existing code
- (-) Eventual consistency — consumers react asynchronously, so state may be temporarily stale
- (-) Debugging is harder — a single business operation spans multiple asynchronous handlers
- (-) Event ordering and exactly-once delivery are hard problems

**Anti-patterns:**
- **Event-driven CRUD:** wrapping basic CRUD operations in events adds complexity without benefit
- **Missing event schema evolution:** changing event formats without backward compatibility breaks consumers
- **Event storms:** one event triggers cascading events that overwhelm the system

**Related:** Event Sourcing (§9.14), Observer (§11.3), Messaging (§12.4), Outbox/Inbox (§11.4).

---

## §9.9: Space-Based Architecture

**What It Is:** Designed for extreme scale by eliminating the database as the central bottleneck. Data lives in distributed in-memory data grids replicated across processing units. The database becomes a background persistence mechanism, not the system of record.

**Components & Structure:**

```
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ Processing   │  │ Processing   │  │ Processing   │
│ Unit A       │  │ Unit B       │  │ Unit C       │
│ ┌──────────┐ │  │ ┌──────────┐ │  │ ┌──────────┐ │
│ │ In-Memory│ │  │ │ In-Memory│ │  │ │ In-Memory│ │
│ │ Data Grid│◄├──┤►│ Data Grid│◄├──┤►│ Data Grid│ │
│ └──────────┘ │  │ └──────────┘ │  │ └──────────┘ │
│ ┌──────────┐ │  │ ┌──────────┐ │  │ ┌──────────┐ │
│ │App Logic │ │  │ │App Logic │ │  │ │App Logic │ │
│ └──────────┘ │  │ └──────────┘ │  │ └──────────┘ │
└──────────────┘  └──────────────┘  └──────────────┘
        │                                    │
        └──── Async DB Write (background) ────┘
```

**Ideal Use Cases:**
- High-frequency trading systems
- Real-time auction platforms
- Ticket reservation systems with flash sales
- Any system where database I/O is the bottleneck at scale

**When NOT to Use:**
- Standard CRUD applications
- Systems where strong consistency with the database is required
- Small-scale systems — the complexity isn't justified

**Trade-offs:**
- (+) Near-unlimited scalability by adding processing units
- (+) Eliminates database as bottleneck
- (+) Very low latency (in-memory data access)
- (-) Complex data consistency — in-memory grids must stay synchronized
- (-) Recovery from crashes is harder (data in memory must be reconstructed)
- (-) Expensive — requires significant memory resources

---

## §9.10: Hexagonal Architecture (Ports & Adapters)

**What It Is:** Architecture where the domain core is isolated from all external concerns (databases, UIs, APIs, frameworks) through ports (interfaces) and adapters (implementations). Proposed by Alistair Cockburn (2005). The domain knows nothing about how it's called or where it stores data.

**Components & Structure:**

```
              ┌─────────────────────┐
    Driving   │                     │   Driven
    Adapters  │    Domain Core      │   Adapters
              │                     │
  ┌────────┐  │  ┌───────────────┐  │  ┌────────┐
  │REST API│──┤──│ Ports (in)    │  │  │SQL DB  │
  └────────┘  │  └───────────────┘  │  └────────┘
  ┌────────┐  │  ┌───────────────┐  │  ┌────────┐
  │  CLI   │──┤──│ Use Cases     │──┤──│Email   │
  └────────┘  │  └───────────────┘  │  └────────┘
  ┌────────┐  │  ┌───────────────┐  │  ┌────────┐
  │GraphQL │──┤──│ Ports (out)   │──┤──│Cache   │
  └────────┘  │  └───────────────┘  │  └────────┘
              └─────────────────────┘
```

- **Driving adapters** (left): how the world calls the application (REST, CLI, GraphQL, tests)
- **Ports:** interfaces defined by the domain core
- **Driven adapters** (right): how the application calls the world (database, email, cache)

**How It Works:** The domain core defines input ports (use case interfaces) and output ports (repository interfaces). Driving adapters translate external calls into port calls. Driven adapters implement output ports with specific technology. The domain never depends on adapters — only the reverse.

**Ideal Use Cases:**
- Complex domains benefiting from technology-independent business logic
- Systems that need to support multiple interfaces (API, CLI, message consumer)
- Projects that prioritize testability (domain tested without any infrastructure)
- Greenfield projects with anticipated technology changes

**When NOT to Use:**
- Simple CRUD applications where the domain logic is trivial
- Prototypes and MVPs where speed of delivery matters more than structure
- Very small projects where the abstraction overhead exceeds the benefit

**Trade-offs:**
- (+) Domain logic completely testable without infrastructure (databases, APIs)
- (+) Technology changes (swap PostgreSQL for MongoDB) only affect adapters
- (+) Multiple interfaces (REST API, CLI, event consumer) share the same domain core
- (-) More boilerplate — interfaces and adapters for every external interaction
- (-) Over-engineering for simple CRUD applications
- (-) Requires discipline to keep domain dependencies pure

**Anti-patterns:**
- **Framework in the domain:** importing ORM decorators or HTTP types in domain entities
- **Anemic ports:** ports that are just CRUD operations — loses the domain expressiveness

**Related:** Clean Architecture (§9.11) and Onion Architecture (§9.12) are related approaches. DDD (§9.13) provides the domain modeling methodology.

---

## §9.11: Clean Architecture

**What It Is:** Architecture with concentric dependency layers where source code dependencies point inward. Inner layers (business rules) know nothing about outer layers (frameworks, databases, UI). Proposed by Robert C. Martin (2012).

**Components & Structure:**

```
┌─────────────────────────────────────┐
│  Frameworks & Drivers (outermost)   │  ← Web, DB, external services
│  ┌─────────────────────────────┐    │
│  │  Interface Adapters          │    │  ← Controllers, Presenters, Gateways
│  │  ┌─────────────────────┐    │    │
│  │  │  Use Cases           │    │    │  ← Application-specific business rules
│  │  │  ┌─────────────┐    │    │    │
│  │  │  │  Entities    │    │    │    │  ← Enterprise-wide business rules
│  │  │  └─────────────┘    │    │    │
│  │  └─────────────────────┘    │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

**The Dependency Rule:** Source code dependencies can only point inward. Nothing in an inner circle can know anything about an outer circle. This is the defining rule.

**Ideal Use Cases:** Same as Hexagonal (§9.10) — complex domains, multiple interfaces, testability priority.

**When NOT to Use:** Same as Hexagonal — trivial domains, pure CRUD, tight deadlines.

**Trade-offs:** Same profile as Hexagonal with slightly different structural emphasis.

**Relationship to Hexagonal:** Clean Architecture and Hexagonal Architecture solve the same problem with different vocabulary. Hexagonal uses ports/adapters; Clean uses dependency layers. In practice, most implementations blend both.

---

## §9.12: Onion Architecture

**What It Is:** Layered architecture where all dependencies flow inward toward the domain model at the center. Proposed by Jeffrey Palermo (2008). Very similar to Clean and Hexagonal, with emphasis on the onion metaphor of peeling away outer layers to reach the stable core.

**Layers (inside out):** Domain Model → Domain Services → Application Services → Infrastructure & UI

**Relationship to Clean and Hexagonal:**

| Aspect | Hexagonal | Clean | Onion |
|--------|-----------|-------|-------|
| Core metaphor | Ports & Adapters | Dependency layers | Concentric rings |
| Key innovation | Named ports for clarity | The Dependency Rule | Domain Model at center |
| Typical layers | Domain, Ports, Adapters | Entities, Use Cases, Adapters, Frameworks | Domain, Domain Services, App Services, Infrastructure |
| Practical difference | Minimal | Minimal | Minimal |

**When to choose between them:** In practice, they're interchangeable. Pick the vocabulary your team understands best. The principle — domain independence from infrastructure — is identical.

---

## §9.13: Domain-Driven Design (DDD)

**What It Is:** An approach to software development that centers the design on the business domain and its logic. Introduced by Eric Evans (2003). DDD provides both strategic patterns (how to structure the system) and tactical patterns (how to model the domain).

**Strategic DDD:**

- **Bounded Context:** A boundary within which a particular domain model is defined and applicable. "Customer" in Billing means something different than "Customer" in Shipping — each has its own Bounded Context with its own model.
- **Ubiquitous Language:** The shared vocabulary between developers and domain experts within a Bounded Context. If the business says "Order," the code has an `Order` class — not `PurchaseRequest` or `Transaction`.
- **Context Map:** The relationships between Bounded Contexts: Shared Kernel (shared model), Customer-Supplier (upstream/downstream), ACL (translation layer), Conformist (adopt upstream model).

**Tactical DDD:**

- **Entity:** Object with identity that persists across state changes. An `Order` is still the same order after items are added.
- **Value Object:** Immutable object defined by its attributes, not identity. `Money(100, "USD")` — two Money objects with the same amount and currency are equal.
- **Aggregate:** Cluster of entities and value objects treated as a single unit for data consistency. The aggregate root (e.g., `Order`) is the only entry point — you can't modify `OrderItems` without going through `Order`.
- **Domain Event:** Something significant that happened in the domain: `OrderPlaced`, `PaymentReceived`, `ShipmentDispatched`.
- **Repository:** Provides access to aggregates as if they were a collection in memory (see §6.2, §11.5).

See §11.5 for full tactical pattern analysis.

**Ideal Use Cases:**
- Complex domains with rich business rules
- Long-lived projects where the domain model evolves significantly
- Teams that work closely with domain experts

**When NOT to Use:**
- Simple CRUD applications with trivial business logic
- Projects where the domain is well-understood and stable
- Short-lived projects or prototypes

**Trade-offs:**
- (+) The model reflects the business, making code intuitive for domain experts
- (+) Bounded Contexts prevent one team's model changes from breaking another's
- (+) Ubiquitous Language reduces miscommunication between business and tech
- (-) Significant upfront investment in domain modeling
- (-) Requires domain expert access and collaboration
- (-) Over-engineered for simple domains

**Anti-patterns:**
- **DDD everywhere:** applying Aggregates and Value Objects to a simple settings CRUD — massive overhead for no benefit
- **Anemic Domain Model:** entities that are just data holders with no behavior — all logic in services
- **Aggregate too large:** an aggregate containing 20 entities with complex rules — transaction scope and memory footprint become problems

---

## §9.14: CQRS + Event Sourcing

**What It Is:** CQRS separates the read model from the write model entirely — different data structures, potentially different databases. Event Sourcing stores every state change as an immutable event rather than storing current state. The event log is the source of truth; current state is derived by replaying events.

**Components & Structure:**

```
Commands ─→ [Command Handler] ─→ [Event Store (append-only log)]
                                        │
                                        ▼ (project events)
Queries ─→ [Query Handler] ─→ [Read Model (denormalized views)]
```

**How It Works:**
1. A command arrives (e.g., `PlaceOrder`)
2. The command handler validates and produces events (e.g., `OrderPlaced`)
3. Events are appended to the event store (never modified, never deleted)
4. Projectors listen to events and update denormalized read models
5. Queries read from the optimized read models

**Ideal Use Cases:**
- Audit-critical domains (finance, healthcare, legal) where every state change must be traceable
- Complex domains where understanding "how we got here" is as important as "where we are"
- Systems with very different read and write performance requirements

**When NOT to Use:**
- Simple CRUD applications — massive over-engineering
- Teams without experience in eventual consistency
- Projects where strong consistency (read-after-write) is a hard requirement
- When the event schema evolution strategy is unclear

**Trade-offs:**
- (+) Complete audit trail — every change is recorded forever
- (+) Time travel — reconstruct state at any point in history
- (+) Read models can be optimized independently (different databases, different schemas)
- (-) Eventual consistency between write (event store) and read (projections)
- (-) Event schema evolution is complex — events are forever, but business rules change
- (-) Replaying millions of events to rebuild state can be slow without snapshots

**Anti-patterns:**
- **CRUD events:** `UserUpdated { fields: {...} }` — this is just a changelog, not meaningful domain events. Events should be `UserEmailChanged`, `UserDeactivated`.
- **Missing snapshots:** replaying thousands of events per aggregate on every read

**Related:** CQRS vs CRUD implementation (§6.9), Event-Driven Architecture (§9.8), Domain Events (§11.5).

---

## §9.15: Serverless Architecture

**What It Is:** Application logic runs in stateless, ephemeral compute containers (Functions as a Service — FaaS) that are provisioned and scaled automatically by the cloud provider. You deploy functions, not servers. Billing is per-invocation, not per-hour.

**Components & Structure:**

```
┌─── Event Sources ────┐     ┌────────────┐     ┌──────────┐
│ HTTP (API Gateway)    │────▶│  Function   │────▶│ Database  │
│ Queue (SQS/SNS)      │────▶│  Function   │────▶│ (managed) │
│ Schedule (cron)       │────▶│  Function   │     └──────────┘
│ Storage (S3 event)    │────▶│  Function   │
└───────────────────────┘     └────────────┘
```

**How It Works:** An event (HTTP request, queue message, cron trigger) invokes a function. The cloud provider provisions a container, runs the function, and tears it down. You pay only for execution time and invocations.

**Ideal Use Cases:**
- Event-driven workloads with sporadic traffic (webhooks, file processing, scheduled tasks)
- APIs with highly variable load (0 requests/hour to 10,000 requests/minute)
- Backend for mobile apps with unpredictable usage patterns
- Prototypes and MVPs where operational simplicity is critical

**When NOT to Use:**
- Long-running processes (>15 minutes typically)
- Latency-sensitive applications (cold start adds 100ms-2s)
- High-throughput, steady-load applications (always-on servers are cheaper)
- Applications requiring complex state management or local file system

**Trade-offs:**
- (+) Zero infrastructure management — no servers to patch, scale, or monitor
- (+) Pay per use — no cost when idle
- (+) Automatic scaling from 0 to thousands of concurrent executions
- (-) Cold start latency — first invocation is slow after idle period
- (-) Vendor lock-in — each cloud provider has different APIs, limits, and behaviors
- (-) Debugging and local development are harder than traditional applications
- (-) 15-minute maximum execution time (most providers)

**Anti-patterns:**
- **Serverless monolith:** one function with all the application logic — loses all benefits
- **Function-per-endpoint without shared logic:** duplicating business logic across functions

---

## §9.16: Cell-Based Architecture

**What It Is:** The system is partitioned into independent "cells," each containing a full copy of the application stack (compute, storage, networking). Cells are completely isolated — a failure in one cell cannot affect another. Used at hyperscaler scale (AWS, Uber, LinkedIn, Slack).

**Components & Structure:**

```
┌──── Cell Router ────────────────────────┐
│  (routes requests to the correct cell)  │
├──────────┬──────────┬──────────────────┤
│  Cell A  │  Cell B  │  Cell C          │
│ ┌──────┐ │ ┌──────┐ │ ┌──────┐        │
│ │App   │ │ │App   │ │ │App   │        │
│ │DB    │ │ │DB    │ │ │DB    │        │
│ │Cache │ │ │Cache │ │ │Cache │        │
│ └──────┘ │ └──────┘ │ └──────┘        │
└──────────┴──────────┴──────────────────┘
```

**How It Works:** A cell router assigns each user/tenant/shard to a specific cell. All that user's data and processing happen within that cell. If Cell A fails, only users assigned to Cell A are affected — the blast radius is limited to one cell.

**Ideal Use Cases:**
- Systems operating at massive scale (millions of users)
- Multi-tenant SaaS where tenant isolation is critical
- Systems where blast radius limitation is a hard requirement
- Global applications needing regional data residency

**When NOT to Use:**
- Small to medium applications — the operational overhead is enormous
- Systems where cross-cell queries are frequent (cells should be self-contained)
- Teams without mature infrastructure automation

**Trade-offs:**
- (+) Maximum failure isolation — blast radius limited to a single cell
- (+) Horizontal scaling by adding cells
- (+) Data residency compliance — cells can be region-specific
- (-) Enormous operational complexity — managing dozens or hundreds of independent stacks
- (-) Cross-cell operations (e.g., admin dashboard aggregating all cells) require special handling
- (-) Data migration between cells is complex

---

## §9.17: Architecture Selection Decision Matrix

> Use this matrix during `/architect:design` to select the appropriate architecture style.

| Characteristic | Recommended Style | Reference |
|---------------|-------------------|-----------|
| Solo developer, single project | Monolithic Layered or Modular Monolith | §9.1, §9.2 |
| Small team (2-4), growing codebase | Modular Monolith | §9.2 |
| Complex business domain, domain experts available | DDD + Hexagonal/Clean | §9.13, §9.10, §9.11 |
| Multiple teams, independent deployment needed | Microservices | §9.6 |
| High-concurrency, real-time streaming | Reactive Architecture | §9.7 |
| Event-heavy workflows, audit requirements | Event-Driven + Event Sourcing | §9.8, §9.14 |
| Extreme scale, massive user base | Cell-Based or Space-Based | §9.16, §9.9 |
| Sporadic workloads, zero-ops priority | Serverless | §9.15 |
| Data processing pipeline | Pipe & Filter | §9.3 |
| Extensible platform with third-party plugins | Microkernel | §9.4 |
| AI/LLM-powered application | See Agentic Architecture §13 | §13 |
| Unsure / no strong signal | Start with Modular Monolith | §9.2 |

**Default recommendation:** When in doubt, start with a Modular Monolith (§9.2). It provides clean structure without distributed complexity. If scaling needs emerge, modules can be extracted into services via Strangler Fig (§11.4).
