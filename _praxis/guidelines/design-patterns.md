# Design Patterns

> Comprehensive catalog of software design patterns: GoF, architectural, infrastructure, and DDD tactical.
> GoF patterns get compact treatment (~20 lines); architectural and DDD patterns get full analysis (~50 lines).
> Referenced by: Architect, Code Reviewer agents (JIT via knowledge-base.md).

---

## §11.1: Creational Patterns

*How objects are created — decoupling instantiation from usage.*

---

### Singleton

**What It Is:** Ensures a class has exactly one instance and provides a global access point to it.

**When to Use:** Configuration objects, connection pools, logger instances — resources that must be shared and are expensive to create.

**When NOT to Use:** When testability matters — singletons create hidden global state that makes unit testing difficult. Prefer dependency injection (§6.4) in application code.

**Structure:** Private constructor, static instance field, static `getInstance()` method (or module-level instance in Python/JS).

**Trade-offs:** (+) Single instance, lazy initialization, global access. (-) Hidden dependency, hard to mock in tests, thread-safety complexity.

**Anti-pattern:** Using Singleton for convenience rather than necessity. If you need "just one," inject a single instance — don't enforce it architecturally.

---

### Factory Method

**What It Is:** Defines an interface for creating objects, but lets subclasses decide which class to instantiate. The creator class uses the factory method instead of calling constructors directly.

**When to Use:** When the exact type to create is determined at runtime, or when subclasses should control instantiation logic.

**Structure:** Abstract creator with `createProduct()` method → concrete creators override with specific product types.

**Trade-offs:** (+) Decouples creation from usage, supports OCP. (-) Each new product requires a new creator subclass.

**Related:** Often combined with Strategy (§11.3). Abstract Factory (below) is the "factory of factories."

---

### Abstract Factory

**What It Is:** Provides an interface for creating families of related objects without specifying concrete classes. Ensures related objects are used together.

**When to Use:** UI toolkit with themed components (DarkButton + DarkInput), cross-platform code (WindowsFileSystem + WindowsRegistry), database abstraction (PostgresConnection + PostgresQueryBuilder).

**Structure:** Abstract factory interface with create methods per product family → concrete factories implement for each variant.

**Trade-offs:** (+) Guarantees compatible families, isolates concrete classes. (-) Adding new product types requires modifying the factory interface and all implementations.

---

### Builder

**What It Is:** Separates the construction of a complex object from its representation. Allows constructing different representations using the same building process.

**When to Use:** Objects with many optional parameters (instead of a constructor with 10 parameters), objects that require step-by-step construction, or objects with multiple valid representations.

**Structure:** Builder interface with step methods (`.setName()`, `.setEmail()`, `.setRole()`) and a `.build()` method that returns the constructed object.

**Example:** `QueryBuilder().select("name", "email").from("users").where("active = true").limit(10).build()` — constructs a SQL query step by step.

**Trade-offs:** (+) Readable construction of complex objects, separates construction from representation. (-) Adds classes for simple objects that don't need it.

---

### Prototype

**What It Is:** Creates new objects by cloning existing instances rather than constructing from scratch.

**When to Use:** When object creation is expensive (complex initialization, database-loaded configuration), or when you need many instances similar to a template.

**Structure:** Prototype interface with `clone()` method → concrete prototypes implement deep copy.

**Trade-offs:** (+) Avoid expensive initialization, create variations from a template. (-) Deep copy of complex object graphs is tricky (circular references, shared resources).

---

## §11.2: Structural Patterns

*How objects and classes are composed into larger structures.*

---

### Adapter

**What It Is:** Converts the interface of a class into another interface that clients expect. Enables classes with incompatible interfaces to work together.

**When to Use:** Integrating third-party libraries, legacy code, or external APIs whose interface doesn't match your domain model.

**Structure:** Adapter wraps the adaptee and translates calls from the target interface to the adaptee's interface.

**Example:** Your app uses a `PaymentGateway` interface. Stripe's SDK has a different API. `StripeAdapter` implements `PaymentGateway` and translates calls to Stripe's SDK.

**Trade-offs:** (+) Reuse existing code without modification, isolate external dependencies. (-) Adds indirection layer.

**Related:** Anti-Corruption Layer (§11.4) is a strategic use of the Adapter pattern in DDD.

---

### Bridge

**What It Is:** Decouples an abstraction from its implementation so both can vary independently. The abstraction delegates work to an implementation object.

**When to Use:** When you have two dimensions of variation (e.g., shapes × renderers, notifications × channels) and don't want a class explosion from combining them.

**Structure:** Abstraction holds a reference to an implementor. Both hierarchies can extend independently.

**Trade-offs:** (+) Avoids class explosion from combining hierarchies. (-) Adds complexity for simple cases.

---

### Composite

**What It Is:** Composes objects into tree structures where individual objects and compositions are treated uniformly through a common interface.

**When to Use:** File systems (files and folders), UI component trees (components containing components), organizational hierarchies, expression trees.

**Structure:** Component interface → Leaf (individual object) + Composite (contains children of Component type).

**Trade-offs:** (+) Uniform treatment of simple and complex elements. (-) Can make the design overly general — hard to restrict what can be added where.

---

### Decorator

**What It Is:** Attaches additional responsibilities to an object dynamically. Provides a flexible alternative to subclassing for extending functionality.

**When to Use:** Adding logging, caching, authorization, or compression to services without modifying them. Middleware pipelines (§6.12) are Decorators in practice.

**Structure:** Decorator wraps the component, implements the same interface, and adds behavior before/after delegating to the wrapped component.

**Example:** `LoggingRepository(CachingRepository(PostgresRepository()))` — each layer adds behavior without modifying the inner layers.

**Trade-offs:** (+) Compose behaviors dynamically, follows OCP. (-) Many small objects in deep wrapping chains can be hard to debug.

---

### Facade

**What It Is:** Provides a simplified interface to a complex subsystem. Doesn't hide the subsystem — just provides an easier entry point for common use cases.

**When to Use:** Exposing a module's public API (§9.2 Modular Monolith), simplifying complex library interactions, providing a high-level API for common operations.

**Structure:** Facade class with simple methods that orchestrate calls to the subsystem's classes.

**Trade-offs:** (+) Reduces coupling between client and subsystem, simplifies usage. (-) Can become a "God class" if it grows to expose every subsystem feature.

---

### Flyweight

**What It Is:** Shares common state across many objects to reduce memory consumption. Separates intrinsic state (shared) from extrinsic state (context-specific).

**When to Use:** Large numbers of similar objects (text rendering — same character glyph, different positions; game development — same tree model, different locations).

**Trade-offs:** (+) Dramatic memory savings with many similar objects. (-) Adds complexity in separating shared and unique state.

---

### Proxy

**What It Is:** Provides a surrogate or placeholder for another object to control access to it.

**Types:**
- **Virtual Proxy:** Lazy initialization — creates the real object only when first accessed
- **Protection Proxy:** Controls access based on permissions
- **Remote Proxy:** Represents an object in a different address space (RPC)
- **Caching Proxy:** Caches results of expensive operations

**Trade-offs:** (+) Control access, add behavior, defer initialization. (-) Adds latency from indirection.

---

### Sidecar Pattern

**What It Is:** A helper component deployed alongside the main application to provide supporting functionality (logging, monitoring, networking, security) without modifying the main application.

**When to Use:** Adding cross-cutting concerns to services without modifying their code. The foundation of Service Mesh architecture (§12.3) — each service gets a sidecar proxy (e.g., Envoy) that handles mTLS, logging, circuit breaking.

**Structure:** Main container + sidecar container in the same pod/deployment unit, sharing network and storage.

**Example:** A sidecar proxy handles TLS termination, request logging, and circuit breaking. The main service only implements business logic.

**Trade-offs:** (+) Separation of concerns, language-agnostic cross-cutting functionality. (-) Additional resource consumption, latency from inter-process communication.

---

### Ambassador Pattern

**What It Is:** A specialized proxy that handles outbound network communication on behalf of a service. Manages retries, circuit breaking, routing, and monitoring for external calls.

**When to Use:** Centralizing network resilience logic (retries, circuit breaking, timeouts) outside the application code. Useful when multiple services need the same outbound communication patterns.

**Difference from Sidecar:** Sidecar handles inbound traffic; Ambassador handles outbound traffic. In practice, they're often the same proxy (Envoy).

**Trade-offs:** (+) Network resilience without modifying application code. (-) Additional hop, potential single point of failure.

---

## §11.3: Behavioral Patterns

*How objects communicate and distribute responsibility.*

---

### Chain of Responsibility

**What It Is:** Passes a request along a chain of handlers. Each handler decides either to process the request or pass it to the next handler.

**When to Use:** Middleware pipelines (§6.12) — each middleware handles a concern (auth, logging, CORS) or passes to the next. Validation chains, approval workflows.

**Trade-offs:** (+) Decouples sender from receiver, dynamically compose chain. (-) No guarantee any handler processes the request.

---

### Command

**What It Is:** Encapsulates a request as an object, allowing parameterization, queuing, logging, and undo of operations.

**When to Use:** Undo/redo functionality, task queues, transaction logging, CQRS commands (§9.14).

**Structure:** Command object with `execute()` and optionally `undo()`. Invoker triggers the command. Receiver performs the actual work.

**Trade-offs:** (+) Decouple invocation from execution, enables queueing and undo. (-) Class proliferation for many operations.

---

### Iterator

**What It Is:** Provides a way to access elements of a collection sequentially without exposing its underlying structure.

**When to Use:** Built into most modern languages (`for...of`, `__iter__`, `Iterator` interface). Implement custom iterators for non-standard traversals (tree traversal, paginated API results).

**Trade-offs:** (+) Uniform traversal interface regardless of collection type. (-) Rarely implemented manually in modern languages.

---

### Mediator

**What It Is:** Defines an object that encapsulates how a set of objects interact. Promotes loose coupling by preventing objects from referring to each other directly.

**When to Use:** Chat rooms (mediator routes messages), form validation (mediator coordinates field dependencies), UI component communication (mediator prevents direct coupling).

**Trade-offs:** (+) Reduces direct dependencies between communicating objects. (-) Mediator can become a God object.

---

### Memento

**What It Is:** Captures and externalizes an object's internal state so it can be restored later without violating encapsulation.

**When to Use:** Undo/redo, state snapshots, checkpoint/restart systems. Event Sourcing (§9.14) is Memento applied to the entire system.

**Trade-offs:** (+) Clean state save/restore without exposing internals. (-) Memory cost of storing state history.

---

### Observer

**What It Is:** Defines a one-to-many dependency so that when one object changes state, all dependents are notified and updated automatically.

**When to Use:** Event systems, pub/sub, reactive data binding (§10.3 MVVM), DOM event listeners, state management store subscriptions.

**Structure:** Subject maintains a list of observers. When state changes, subject calls `notify()` on all observers.

**Trade-offs:** (+) Loose coupling between subject and observers, dynamic subscription. (-) Unexpected updates, potential for memory leaks from forgotten subscriptions, debugging cascading notifications.

**Related:** Event-Driven Architecture (§9.8), Reactive Architecture (§9.7), Flux/Redux (§10.4).

---

### State

**What It Is:** Allows an object to alter its behavior when its internal state changes, appearing to change its class.

**When to Use:** Objects with behavior that varies by state (order processing: Draft → Submitted → Paid → Shipped; document workflow: Draft → Review → Published). Replaces complex `if/switch` blocks on state.

**Structure:** Context holds a reference to a State object. State subclasses implement behavior specific to each state. Context delegates behavior to the current State.

**Trade-offs:** (+) Clean state transitions, eliminates state-specific conditionals. (-) Class proliferation for many states.

---

### Strategy

**What It Is:** Defines a family of algorithms, encapsulates each one, and makes them interchangeable. The client selects the algorithm at runtime.

**When to Use:** Multiple algorithms for the same task (sorting, compression, pricing), configurable behavior, replacing `if/switch` blocks that select behavior.

**Structure:** Strategy interface → concrete strategies implement the algorithm → context uses the strategy through the interface.

**Example:** `PaymentProcessor(strategy: CreditCardStrategy | PayPalStrategy | CryptoStrategy)` — the processor doesn't know the specifics of each payment method.

**Trade-offs:** (+) Algorithms are independently testable and swappable, follows OCP. (-) Clients must know which strategy to select.

**Related:** This is OCP (§8.1) and DIP (§8.1) in action.

---

### Template Method

**What It Is:** Defines the skeleton of an algorithm in a base class, letting subclasses override specific steps without changing the overall structure.

**When to Use:** Frameworks with extension points, ETL processes with configurable steps, test fixtures with setup/teardown.

**Structure:** Abstract class defines the template method (algorithm skeleton) calling abstract step methods. Subclasses provide step implementations.

**Trade-offs:** (+) Code reuse for common algorithm structure. (-) Inheritance-based — inflexible compared to Strategy (composition-based).

---

### Visitor

**What It Is:** Represents an operation to be performed on elements of an object structure. Allows defining new operations without changing the classes they operate on.

**When to Use:** Compilers (AST traversal with different operations: type checking, code generation, optimization), serialization of complex object graphs.

**Trade-offs:** (+) Add new operations without modifying element classes. (-) Adding new element types requires updating all visitors. Breaks when element hierarchy changes frequently.

---

## §11.4: Architectural & Infrastructure Patterns

*Patterns that operate at the system level — data access, distributed systems, resilience, and deployment.*

---

### Repository Pattern

> See §6.2 for full implementation guidance.

**What It Is:** Mediates between the domain and data mapping layers, providing a collection-like interface for accessing domain objects.

**When to Use:** Standard pattern for all data access. The service layer interacts with repositories, never with the database directly.

**Cross-reference:** Implementation details including Python and TypeScript examples are in @_praxis/guidelines/backend-architecture.md§6.2.

---

### Unit of Work

**What It Is:** Maintains a list of objects affected by a business transaction and coordinates the writing out of changes and the resolution of concurrency problems. Tracks which objects were created, updated, or deleted during a business operation, and commits all changes as a single database transaction.

**When to Use:** When multiple repository operations must succeed or fail together (atomicity). When you need to batch database operations for performance.

**Structure:** UnitOfWork tracks dirty/new/deleted objects, provides a `commit()` method that wraps all changes in a single transaction, and a `rollback()` method for failure.

**How to Implement:**
```
# Conceptual flow
uow = UnitOfWork()
uow.users.add(new_user)           # Tracked, not yet committed
uow.orders.add(new_order)         # Tracked, not yet committed
uow.commit()                      # Single transaction: INSERT user + INSERT order
# If either fails → both roll back
```

**Trade-offs:**
- (+) Atomic business operations across multiple repositories
- (+) Batch database writes for performance
- (+) Clean transaction management — services don't manage connections
- (-) Adds complexity for single-repository operations
- (-) Can mask long-running transactions if not managed carefully

---

### Saga Pattern

**What It Is:** Manages distributed transactions across multiple services without global locks. A saga is a sequence of local transactions where each step publishes an event triggering the next step. If any step fails, compensating transactions undo the previous steps.

**Two approaches:**

| Approach | How | Pros | Cons |
|----------|-----|------|------|
| **Choreography** | Each service listens for events and acts | No central coordinator, loosely coupled | Hard to track overall progress, complex debugging |
| **Orchestration** | A central saga orchestrator directs each step | Clear flow, easy to monitor | Orchestrator is a single point of failure, more coupling |

**When to Use:** Microservices (§9.6) where a business operation spans multiple services, each with its own database. Classic example: Order → Payment → Inventory → Shipping.

**How It Works (Orchestration):**
```
1. Saga Orchestrator: Create Order (local TX) → Success
2. Saga Orchestrator: Reserve Inventory → Success
3. Saga Orchestrator: Charge Payment → FAILURE
4. Saga Orchestrator: Compensate → Release Inventory
5. Saga Orchestrator: Compensate → Cancel Order
```

**Trade-offs:**
- (+) Distributed transactions without global locks
- (+) Each service maintains its own data autonomy
- (-) Compensating transactions are hard to design correctly
- (-) Temporary inconsistency is visible to users (eventually consistent)
- (-) Debugging failures across services requires distributed tracing

**Anti-pattern:** Treating a saga as a distributed ACID transaction — it's not. Sagas provide eventual consistency, not strong consistency.

---

### Outbox Pattern

**What It Is:** Ensures atomicity between a database write and a message/event publication. Instead of publishing a message directly (which can fail independently of the database write), the service writes the message to an "outbox" table in the same database transaction. A separate process reads the outbox and publishes messages.

**When to Use:** Any time a service needs to both update its database AND publish an event reliably. Without this pattern, you risk: database updated but message lost (system crash after DB commit, before publish), or message published but database not updated.

**How It Works:**
```
1. Service: BEGIN TRANSACTION
2.   INSERT INTO orders (...) VALUES (...)
3.   INSERT INTO outbox (event_type, payload) VALUES ('OrderCreated', {...})
4. Service: COMMIT
5. Outbox Relay (separate process): Read outbox → Publish to message broker → Mark as published
```

**Trade-offs:**
- (+) Guaranteed consistency between DB state and published events
- (+) Simple to implement — just an additional table
- (-) Adds a relay process (polling or CDC-based)
- (-) Messages are delivered at-least-once (consumers must be idempotent)

**Related:** Inbox Pattern (below) for the consumer side.

---

### Inbox Pattern

**What It Is:** The consumer-side complement of the Outbox pattern. Ensures exactly-once processing of incoming messages by recording processed message IDs in an "inbox" table. Before handling a message, the consumer checks if it has already been processed.

**When to Use:** Whenever a consumer receives messages from a broker where at-least-once delivery is possible (most brokers). Prevents duplicate processing of the same event.

**How It Works:**
```
1. Message arrives: OrderCreated { messageId: "abc123", ... }
2. Consumer: BEGIN TRANSACTION
3.   SELECT FROM inbox WHERE message_id = 'abc123'
4.   If found → Skip (already processed)
5.   If not found →
6.     INSERT INTO inbox (message_id) VALUES ('abc123')
7.     Process the message (update local state)
8. Consumer: COMMIT
```

**Trade-offs:**
- (+) Guarantees exactly-once processing semantics
- (+) Simple implementation — just a table lookup
- (-) Additional database read per message
- (-) Inbox table grows and needs periodic cleanup

---

### Strangler Fig Pattern

**What It Is:** Incrementally migrates a legacy system to a new architecture by gradually replacing specific pieces of functionality. Named after the strangler fig tree that grows around a host tree, eventually replacing it entirely. Coined by Martin Fowler (2004).

**When to Use:** Migrating from a monolith to microservices, replacing a legacy system, or modernizing a codebase — without a risky full rewrite.

**How It Works:**
```
Phase 1: Route all traffic through a facade
Phase 2: Implement new feature X in the new system
Phase 3: Route feature X traffic to new system, everything else to legacy
Phase 4: Implement feature Y in new system, route Y traffic
...
Phase N: Legacy system handles nothing → decommission
```

**Trade-offs:**
- (+) Gradual migration reduces risk — no "big bang" rewrite
- (+) Each step is independently deployable and reversible
- (+) Legacy system continues working throughout migration
- (-) Running two systems in parallel has operational cost
- (-) Data synchronization between old and new systems during transition

**Anti-pattern:** Starting the migration but never finishing — running parallel systems indefinitely is expensive.

---

### Circuit Breaker

**What It Is:** Prevents cascading failures by wrapping calls to external services in a circuit breaker that monitors failures. After a threshold of failures, the circuit "opens" and immediately returns an error (or fallback) without attempting the call, giving the failing service time to recover.

**States:**

```
CLOSED ─(failures > threshold)──▶ OPEN ─(timeout expires)──▶ HALF-OPEN
  ▲                                                              │
  └────────────── (test call succeeds) ──────────────────────────┘
  OPEN ◀── (test call fails) ── HALF-OPEN
```

- **Closed:** Normal operation. Calls go through. Failure count tracked.
- **Open:** All calls fail immediately with fallback. No calls to the downstream service.
- **Half-Open:** One test call allowed. If it succeeds → Closed. If it fails → Open.

**When to Use:** Any call to an external service (API, database, third-party). Essential in microservices (§9.6).

**Trade-offs:**
- (+) Prevents cascading failures — one slow service doesn't take down the whole system
- (+) Gives failing services time to recover
- (+) Enables fallback behavior (serve cached data, degrade gracefully)
- (-) Configuration requires tuning (failure threshold, timeout, half-open behavior)
- (-) False positives: circuit opens due to temporary network blips

**Related:** Bulkhead (below) for isolation, Retry + Idempotency (below) for transient failures.

---

### Bulkhead

**What It Is:** Isolates elements of an application into pools so that if one fails, the others continue to function. Named after ship bulkheads that prevent water from flooding the entire vessel.

**When to Use:** When different features of an application call different external services, and a failure in one should not affect the others.

**How to Implement:**
- Separate thread/connection pools per external dependency
- Separate circuit breakers per dependency
- In microservices: separate instances or pods per critical path

**Example:** The recommendation service is slow. Without bulkhead: the shared connection pool is exhausted, and the checkout flow (which doesn't need recommendations) also fails. With bulkhead: recommendations have their own connection pool — checkout is unaffected.

**Trade-offs:**
- (+) Failure isolation — blast radius limited to the affected pool
- (-) Less efficient resource usage — idle pools don't share capacity

---

### Retry + Idempotency

**What It Is:** Automatically retry failed operations with an expectation that transient failures will resolve. Idempotency ensures retries don't cause duplicate side effects.

**How to Implement:**
- Exponential backoff: 1s → 2s → 4s → 8s (with jitter to prevent thundering herd)
- Maximum retry count (e.g., 3 attempts)
- Idempotency key: client-generated unique key per operation, server checks for duplicates
- Only retry on transient errors (5xx, timeout) — never on client errors (4xx)

**Trade-offs:**
- (+) Handles transient failures automatically
- (+) Idempotency keys prevent duplicate processing
- (-) Retries amplify load on an already-struggling service — combine with Circuit Breaker
- (-) Retries add latency for the user

**Related:** Idempotence principle (§8.3), Inbox Pattern (above).

---

### Anti-Corruption Layer (ACL)

**What It Is:** A translation layer that isolates your domain model from an external system's model. The ACL translates between the external model and your internal model, preventing the external system's concepts from "corrupting" your domain.

**When to Use:**
- Integrating with legacy systems whose model doesn't match your domain
- Consuming third-party APIs whose data structures differ from your internal model
- When two Bounded Contexts (§9.13) have different models for the same concept

**How to Implement:**
```
External System → [ACL: translate external model → internal model] → Your Domain
Your Domain → [ACL: translate internal model → external model] → External System
```

**Example:** A legacy ERP uses "Client" with fields `ClientNo`, `NamFirst`, `NamLast`. Your domain uses `Customer` with `id`, `firstName`, `lastName`. The ACL translates between them.

**Trade-offs:**
- (+) Domain model stays clean and independent of external systems
- (+) Changes to external system require updating only the ACL
- (-) Additional layer of mapping code to maintain

**Related:** Adapter pattern (§11.2) is the implementation mechanism. Bounded Context (§9.13) is the strategic concept.

---

### Feature Flags Pattern

**What It Is:** Controls the activation of features through configuration rather than deployment. Features are deployed to production but hidden behind flags that can be toggled on/off without redeploying code.

**Types:**

| Type | Purpose | Lifetime |
|------|---------|----------|
| **Release** | Decouple deployment from release — deploy code, enable later | Short (remove after rollout) |
| **Experiment** | A/B testing — show feature to subset of users | Medium (remove after experiment) |
| **Ops** | Kill switch — disable feature under load or failure | Permanent |
| **Permission** | Enable for specific users/roles (beta testers, premium) | Variable |

**When to Use:** Trunk-based development (avoiding long-lived branches), gradual rollouts, dark launching (deploy but don't enable), canary releases, A/B testing.

**Trade-offs:**
- (+) Decouple deployment from release — deploy anytime, enable when ready
- (+) Instant rollback — flip flag off instead of redeploying
- (+) A/B testing and gradual rollouts
- (-) Technical debt if flags are not cleaned up after rollout
- (-) Code complexity from branching logic (`if flag.enabled { ... } else { ... }`)
- (-) Testing must cover both flag states

**Anti-pattern — Permanent Flags:** Feature flags that are never removed, creating layers of dead branching logic throughout the codebase. Set a removal date when creating each flag.

---

### Competing Consumers Pattern

**What It Is:** Multiple instances of a service consume from the same message queue. The broker distributes messages across consumers, enabling horizontal scaling of message processing.

**When to Use:** When a single consumer can't keep up with message volume. Standard approach for scaling queue-based workloads.

**How It Works:** Multiple consumer instances connect to the same queue. The broker delivers each message to exactly one consumer (point-to-point, not pub/sub). If a consumer crashes before acknowledging, the message is redelivered to another consumer.

**Trade-offs:**
- (+) Horizontal scaling by adding consumer instances
- (+) Fault tolerance — if one consumer crashes, others continue
- (-) Message ordering is not guaranteed across consumers
- (-) Requires idempotent consumers (messages may be redelivered)

---

## §11.5: DDD Tactical Patterns

*Domain-Driven Design building blocks for modeling complex business domains.*

---

### Value Object

**What It Is:** An immutable object defined entirely by its attributes — not by identity. Two Value Objects with the same attributes are equal, regardless of how or when they were created.

**When to Use:** Monetary amounts (`Money(100, "USD")`), email addresses (`Email("user@example.com")`), date ranges, coordinates, measurements — any concept where identity doesn't matter, only the value.

**How to Implement:**

```python
# Python — Value Object using dataclass
@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str

    def add(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise CurrencyMismatchError()
        return Money(self.amount + other.amount, self.currency)
```

```typescript
// TypeScript — Value Object
class Money {
  constructor(
    readonly amount: number,
    readonly currency: string
  ) {}

  add(other: Money): Money {
    if (this.currency !== other.currency) throw new CurrencyMismatchError();
    return new Money(this.amount + other.amount, this.currency);
  }

  equals(other: Money): boolean {
    return this.amount === other.amount && this.currency === other.currency;
  }
}
```

**Key Properties:**
- **Immutable:** Once created, cannot be changed. Operations return new instances.
- **Equality by value:** `Money(100, "USD") == Money(100, "USD")` → true
- **Self-validating:** Constructor validates invariants (e.g., amount >= 0, valid currency code)
- **Behavior-rich:** Encapsulates operations relevant to the concept (add, subtract, convert)

**Trade-offs:**
- (+) Eliminates primitive obsession — `Money` is more meaningful and safer than `float`
- (+) Self-validating — invalid values can't exist
- (+) Immutable — thread-safe, no unintended side effects
- (-) More classes in the domain model
- (-) Mapping to/from database primitives requires conversion

**Anti-pattern — Primitive Obsession:** Using `price: float` and `currency: str` separately instead of `price: Money`. Validation and behavior are scattered across services instead of encapsulated.

---

### Entity

**What It Is:** An object defined by its identity, which persists across state changes. Two Entities are the same if they have the same identity, even if their attributes differ.

**When to Use:** Users, Orders, Products, Accounts — any domain object with a lifecycle where "which one" matters, not just "what values."

**Key Properties:**
- **Identity-based equality:** `User(id=1, name="Alice") == User(id=1, name="Alicia")` → true (same user, name changed)
- **Mutable:** State changes over time (order moves from Draft to Paid to Shipped)
- **Lifecycle:** Created, modified, potentially archived or deleted
- **Behavior-rich:** Encapsulates state transitions and business rules

```python
class Order:
    def __init__(self, order_id: str, items: list[OrderItem]):
        self.id = order_id
        self.items = items
        self.status = OrderStatus.DRAFT

    def submit(self) -> None:
        if not self.items:
            raise EmptyOrderError()
        self.status = OrderStatus.SUBMITTED
        self.submitted_at = datetime.utcnow()

    def __eq__(self, other) -> bool:
        return isinstance(other, Order) and self.id == other.id
```

**Trade-offs:**
- (+) Identity tracking enables change detection, auditing, and event publishing
- (+) State transitions are encapsulated within the entity
- (-) Identity management (ID generation strategy) must be decided early

---

### Aggregate

**What It Is:** A cluster of Entities and Value Objects that are treated as a single unit for data consistency purposes. The Aggregate Root is the only object through which external code can access the aggregate's internals. All modifications go through the root, which enforces invariants.

**When to Use:** Whenever a group of objects must be consistent together. An Order with its OrderItems is an aggregate — you can't modify items without going through the Order.

**Rules:**
1. Outside code references only the Aggregate Root (by ID)
2. All changes go through the Root — direct access to inner objects is forbidden
3. One transaction = one aggregate. Cross-aggregate consistency uses eventual consistency (Domain Events)
4. Aggregates reference other aggregates by ID, not by object reference
5. Keep aggregates small — the smaller the aggregate, the better the concurrency

**Structure:**
```
Order (Aggregate Root)
├── OrderItem (Entity — accessed only through Order)
├── ShippingAddress (Value Object)
└── OrderTotal (Value Object — calculated by Order)
```

**Trade-offs:**
- (+) Clear consistency boundary — invariants are guaranteed within the aggregate
- (+) Concurrency is simple within the aggregate (lock one aggregate at a time)
- (-) Cross-aggregate operations require eventual consistency patterns (Saga, Domain Events)
- (-) Finding the right aggregate boundary is the hardest part of DDD

**Anti-patterns:**
- **Giant aggregate:** Aggregate containing 20 entities — massive transaction scope, concurrency bottleneck
- **Cross-aggregate references:** Loading another aggregate as a child object instead of referencing by ID — breaks aggregate boundaries

---

### Bounded Context

**What It Is:** A linguistic and model boundary within which a particular domain model is defined and applicable. The same real-world concept (e.g., "Customer") can have different representations in different Bounded Contexts.

**When to Use:** Always in DDD. Every domain model lives within a Bounded Context. A system typically has multiple Bounded Contexts representing different subdomains.

**Example:**
- **Billing Context:** Customer has paymentMethods, billingAddress, invoiceHistory
- **Shipping Context:** Customer has shippingAddress, preferredCarrier, deliveryInstructions
- **Support Context:** Customer has ticketHistory, supportTier, preferredLanguage

Same real-world customer, three different models — each optimized for its subdomain.

**Context Relationships:**

| Relationship | Description |
|-------------|-------------|
| **Shared Kernel** | Two contexts share a small subset of the model — changes coordinated |
| **Customer-Supplier** | Upstream context provides what downstream needs |
| **Conformist** | Downstream adopts upstream's model as-is (no translation) |
| **Anti-Corruption Layer** | Downstream translates upstream's model to protect its own (§11.4) |
| **Separate Ways** | Contexts don't integrate — each solves the problem independently |

---

### Domain Event

**What It Is:** A record of something significant that happened in the domain. Domain Events are named in past tense using ubiquitous language: `OrderPlaced`, `PaymentReceived`, `InventoryReserved`.

**When to Use:** When one aggregate's action should trigger behavior in another aggregate or another Bounded Context. Events enable loose coupling between aggregates.

**Properties:**
- Immutable — once happened, cannot be changed
- Named in past tense — represents a fact
- Contains relevant data — enough for consumers to act without querying back
- Timestamped — when did this happen

```python
@dataclass(frozen=True)
class OrderPlaced:
    order_id: str
    customer_id: str
    total: Money
    occurred_at: datetime
    items: list[OrderItemSummary]
```

**Trade-offs:**
- (+) Loose coupling between aggregates and contexts
- (+) Natural audit trail
- (+) Enables CQRS and Event Sourcing (§9.14)
- (-) Eventual consistency — consumers act asynchronously
- (-) Event schema versioning is a long-term concern

---

### Specification Pattern

**What It Is:** Encapsulates a business rule as a reusable, composable object. A Specification answers a boolean question about a domain object: "does this object satisfy this business rule?"

**When to Use:** Complex filtering logic, business rule validation, query construction — whenever the same business rule is applied in multiple contexts (validation, querying, policy checks).

**How to Implement:**

```python
class Specification:
    def is_satisfied_by(self, candidate) -> bool: ...
    def and_(self, other): return AndSpecification(self, other)
    def or_(self, other): return OrSpecification(self, other)
    def not_(self): return NotSpecification(self)

class ActiveUser(Specification):
    def is_satisfied_by(self, user: User) -> bool:
        return user.status == "active" and user.email_verified

class PremiumUser(Specification):
    def is_satisfied_by(self, user: User) -> bool:
        return user.subscription_tier == "premium"

# Compose specifications
eligible = ActiveUser().and_(PremiumUser())
eligible_users = [u for u in users if eligible.is_satisfied_by(u)]
```

**Trade-offs:**
- (+) Business rules are named, reusable, and composable
- (+) Same specification used for validation, filtering, and queries
- (-) Adds classes for each business rule — overkill for simple conditions
- (-) Composing specifications into database queries (SQL) is non-trivial

---

## §11.6: Anti-Patterns Catalog

*Common architectural mistakes to recognize and avoid.*

---

### Big Ball of Mud

**What It Is:** A system with no perceivable architecture. Code is tangled, dependencies go in every direction, and changes in one area cause unpredictable failures elsewhere. The most common architecture in the real world — not by design, but by neglect.

**How to Recognize:** No clear module boundaries, everything depends on everything, new developers can't understand the system without extensive guidance, fear of changing anything.

**How to Fix:** Gradually introduce module boundaries (Modular Monolith §9.2), apply Strangler Fig (§11.4) to extract clean modules from the mess.

---

### God Object / God Service

**What It Is:** A single class or service that knows too much and does too much. Violates SRP (§8.1) at a massive scale.

**How to Recognize:** Class with 50+ methods, 2000+ lines, imports from every module in the system. Often named `AppManager`, `MainService`, `Utils`, or `Helper`.

**How to Fix:** Identify distinct responsibilities and extract them into focused services. Each extracted service should have a clear, single purpose.

---

### Distributed Monolith

**What It Is:** A system deployed as microservices but coupled like a monolith. Services must be deployed together, share a database, or make synchronous calls that form long chains.

**How to Recognize:** Deploying one service requires deploying three others. Services share database tables. A single user request triggers a chain of 10+ synchronous inter-service calls. "Microservices" but a single team owns them all.

**How to Fix:** Establish proper service boundaries (DDD Bounded Contexts §9.13), give each service its own database, use async communication where possible (§12.4), apply the Saga pattern (§11.4) for cross-service operations.

---

### Premature Optimization

**What It Is:** Adding complexity to optimize performance before measuring that performance is actually a problem. "Premature optimization is the root of all evil" — Donald Knuth.

**How to Recognize:** Caching layers before measuring latency, custom data structures before profiling, microservices "for scale" before having users.

**How to Fix:** Measure first. Profile. Identify actual bottlenecks. Then optimize the bottleneck — not everything else.

---

### Cargo Cult Architecture

**What It Is:** Adopting architectural patterns because "Netflix does it" or "Google uses this" without understanding why those companies chose them for their specific constraints.

**How to Recognize:** Kubernetes for 100 users, event sourcing for a blog, microservices for a team of 2, GraphQL for 3 endpoints.

**How to Fix:** Understand the problem each architecture solves. Match the architecture to your actual constraints (team size, load, domain complexity, operational maturity). See the decision matrices in §9.17 and §10.10.

---

### Leaky Abstraction

**What It Is:** When implementation details bleed through an abstraction layer, forcing consumers to understand the internals to use it correctly. Joel Spolsky's "Law of Leaky Abstractions" — all non-trivial abstractions leak to some degree, but good design minimizes the leaks.

**How to Recognize:** Consumers catch database-specific exceptions from a repository. API responses include ORM class names. Changing the underlying database requires updating service code.

**How to Fix:** Design abstractions to hide implementation-specific details. Translate errors at the boundary. Return domain types, not implementation types.

---

### Chatty Services

**What It Is:** Microservices that communicate excessively, making many fine-grained calls between services for a single business operation. The accumulated latency makes the system slower than a monolith.

**How to Recognize:** A single API request generates 20+ inter-service calls. P99 latency is dominated by network overhead, not computation. Distributed traces show cascading call chains.

**How to Fix:** Review service boundaries — too-granular services should be merged. Use batch/bulk APIs instead of individual calls. Apply BFF (§12.2) to aggregate calls at the edge. Use async communication (§12.4) where immediate response isn't needed.

---

### How to Recognize Architecture Decay

Signs that an architecture no longer fits the system:
- Every change takes longer than expected and affects unrelated features
- New developers take weeks to become productive (onboarding friction)
- Deployments are risky and frequently cause incidents
- The team stops refactoring because "it's too risky"
- Test suite takes hours, so people skip tests
- Performance degrades with each release despite no new load

**Response:** Architecture decay is not fixed with more patterns — it's fixed by reassessing whether the current architecture matches the current constraints. The decision matrices in §9.17 and §10.10 help choose the right next architecture.
