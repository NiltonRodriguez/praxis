# Software Principles

> Comprehensive principle reference for architecture and design decisions.
> Expands the brief summaries in dev-guidelines.md with depth, examples, and anti-patterns.
> Referenced by: Architect, Code Reviewer agents (JIT via knowledge-base.md).

---

## §8.1: Code-Level Principles

*Apply when writing functions, methods, and classes.*

---

### Single Responsibility Principle (SRP)

**What It Is:** A class or module should have one, and only one, reason to change. Each unit of code should own a single part of the system's functionality and encapsulate it entirely.

**Why It Matters:** When a class has multiple responsibilities, a change to one responsibility risks breaking the other. This increases the blast radius of every change and makes the class harder to test, name, and reason about.

**How to Apply:**
- If you struggle to name a class without "And" or "Manager," it likely has multiple responsibilities
- Each class should be describable in a single sentence without conjunctions
- Services orchestrate; repositories persist; validators validate — don't mix these

**Example:** A `UserService` that creates users, sends welcome emails, and generates analytics events has three reasons to change. Split into `UserService` (creation logic), `WelcomeEmailService` (email delivery), and event publishing via domain events.

**Anti-pattern:** The "God Class" — a single class that handles user CRUD, email notifications, permission checks, report generation, and caching. Any change requires understanding all five concerns.

---

### Open/Closed Principle (OCP)

**What It Is:** Software entities should be open for extension but closed for modification. You should be able to add new behavior without changing existing, tested code.

**Why It Matters:** Modifying existing code risks introducing regressions in already-working functionality. Extension points allow new features to be added safely alongside proven code.

**How to Apply:**
- Use the Strategy pattern: define an interface, implement variants, select at runtime
- Use composition: inject behavior through dependencies rather than hardcoding it
- Use polymorphism: subclasses add behavior without modifying the parent

**Example:** A payment processor that handles credit cards. When adding PayPal support, don't add `if paypal` branches to the existing code. Define a `PaymentGateway` interface, implement `CreditCardGateway` and `PayPalGateway`, and inject the appropriate one.

**Anti-pattern:** Giant `if/elif/else` or `switch` blocks that grow with every new feature. Each new case modifies the existing function, increasing risk with every addition.

---

### Liskov Substitution Principle (LSP)

**What It Is:** Subtypes must be substitutable for their base types without altering the correctness of the program. If `S` is a subtype of `T`, objects of type `T` can be replaced with objects of type `S` without breaking behavior.

**Why It Matters:** Violations create hidden traps — code that works with the base type silently breaks with a subtype, often detected only at runtime in production.

**How to Apply:**
- Subtypes must honor the contract of the parent: same preconditions (or weaker), same postconditions (or stronger)
- If a subtype needs to throw an exception where the parent doesn't, the hierarchy is wrong
- The classic violation: `Square extends Rectangle` — setting width on a Square changes height, violating Rectangle's contract

**Example:** A `ReadOnlyRepository` that extends `Repository` but throws `NotImplementedError` on `save()` and `delete()` violates LSP. Any code expecting a `Repository` will break. Use interface segregation instead: separate `Readable` and `Writable` interfaces.

**Anti-pattern:** Subclasses that override parent methods to do nothing, throw exceptions, or return unexpected results. If you need to "turn off" inherited behavior, the hierarchy is wrong.

---

### Interface Segregation Principle (ISP)

**What It Is:** No client should be forced to depend on methods it does not use. Prefer many small, specific interfaces over one large general-purpose interface.

**Why It Matters:** Fat interfaces force implementors to provide methods they don't need, leading to dummy implementations, `NotImplementedError` throws, or silently unused code paths.

**How to Apply:**
- Split large interfaces by client need: `Readable`, `Writable`, `Deletable` instead of `CRUDRepository`
- Each interface should represent a cohesive set of operations from the consumer's perspective
- A class can implement multiple small interfaces — this is expected and correct

**Example:** A `Printer` interface with `print()`, `scan()`, `fax()`, `staple()`. A basic printer that can only print is forced to implement `scan()`, `fax()`, and `staple()` as no-ops. Split into `Printable`, `Scannable`, `Faxable`.

**Anti-pattern:** The "Swiss Army Interface" — one interface with 15+ methods where every implementor stubs out half of them.

---

### Dependency Inversion Principle (DIP)

**What It Is:** High-level modules should not depend on low-level modules. Both should depend on abstractions. Abstractions should not depend on details; details should depend on abstractions.

**Why It Matters:** Without DIP, high-level business logic is tightly coupled to infrastructure details (specific databases, email providers, file systems). This makes the business logic untestable in isolation and impossible to swap implementations.

**How to Apply:**
- Define interfaces in the high-level module (the service layer owns the `Repository` interface)
- Low-level modules implement those interfaces (the database layer provides `SQLRepository`)
- Wire at the composition root (application entry point)
- This is the theoretical foundation for Dependency Injection (§6.4)

**Example:** `OrderService` defines `OrderRepository` interface. `PostgresOrderRepository` implements it. `OrderService` never imports `psycopg2` or `pg` — it only knows about the `OrderRepository` abstraction.

**Anti-pattern:** A service that imports `from app.database.postgres import PostgresConnection` — now the business logic layer depends on a specific database technology.

---

### DRY (Don't Repeat Yourself)

**What It Is:** Every piece of *knowledge* should have a single, authoritative representation in the system. DRY is about knowledge duplication, not code duplication.

**Why It Matters:** When the same business rule exists in two places, one will inevitably be updated while the other is forgotten, creating inconsistency.

**How to Apply:**
- Extract shared *business rules* into a single location (constant, function, configuration)
- Distinguish between knowledge duplication (bad — same rule in two places) and coincidental code duplication (acceptable — two functions that happen to look similar but represent different concepts)
- Two microservices with similar validation logic are NOT violating DRY if they represent different bounded contexts

**Anti-pattern — Premature Abstraction:** Extracting a shared function from two pieces of code that happen to look similar but evolve independently. When their requirements diverge, the "shared" function becomes a mess of conditional logic. Sometimes duplication is the lesser evil.

---

### KISS (Keep It Simple, Stupid)

**What It Is:** Solutions should be as simple as possible but not simpler. Complexity should be *essential* (inherent to the problem) not *accidental* (introduced by the implementation).

**Why It Matters:** Accidental complexity is the primary cause of bugs, maintenance burden, and onboarding difficulty. Every unnecessary abstraction, framework, or indirection is a tax on every future developer.

**How to Apply:**
- Before adding an abstraction, ask: "What concrete problem does this solve today?"
- Prefer standard library solutions over third-party dependencies for simple tasks
- A 20-line function is simpler than 5 classes implementing a design pattern for a problem that doesn't need it

**Anti-pattern — Astronaut Architecture:** Building a plugin system, event bus, and microservice mesh for a CRUD application with 3 entities and 1 user. The infrastructure outweighs the problem by 10:1.

---

### YAGNI (You Aren't Gonna Need It)

**What It Is:** Don't build functionality until it is actually needed. Feature work that anticipates future requirements almost always turns out to be wrong.

**Why It Matters:** Speculative features cost in three ways: the time to build them, the time to maintain them, and the opportunity cost of what you could have built instead. Studies show ~65% of speculative features are never used.

**How to Apply:**
- Build the simplest thing that solves today's requirement
- Accept that you'll refactor when requirements change — this is cheaper than guessing wrong
- "But what if we need to scale?" is not a reason to add microservices to a prototype

**Anti-pattern — Speculative Generality:** Building configurable, plugin-based, multi-tenant support for a single-user side project. The flexibility is never used, but the complexity is paid for daily.

---

### Separation of Concerns (SoC)

**What It Is:** Organize code so that each section addresses a separate concern — a distinct aspect of the system's functionality. Concerns should be isolated so changes to one don't ripple through others.

**Why It Matters:** When concerns are mixed, a change to the UI requires modifying business logic, or a change to the database schema breaks the API contract. SoC enables independent evolution of each part.

**How to Apply:**
- Layered architecture (§6.1) is SoC applied structurally: routing, business logic, data access, and data structure are separate concerns
- Frontend component architecture (§7.1) separates presentation, state, and data fetching
- MVC, MVVM (§10) are SoC patterns applied to UI

**Anti-pattern:** A route handler that validates input, applies business rules, constructs SQL queries, sends emails, and formats the HTTP response — six concerns in one function.

---

### Law of Demeter (Principle of Least Knowledge)

**What It Is:** A method should only talk to its immediate neighbors: its own class, its parameters, objects it creates, and its direct component objects. Don't "reach through" objects to get to their internals.

**Why It Matters:** Long chains like `order.getCustomer().getAddress().getCity()` create deep coupling. If any intermediate object changes its structure, all callers break.

**How to Apply:**
- If you need data from a nested object, ask the parent for it: `order.getShippingCity()` — the parent knows how to access its own internals
- Limit the "dots" — more than one dot in a chain (excluding fluent APIs) is a code smell
- Applies especially at service boundaries: services should not reach into other services' internal data structures

**Anti-pattern — Train Wreck:** `company.getDepartment("HR").getManager().getEmail().toLowerCase()` — four levels of coupling. If Department restructures how it tracks managers, this breaks.

---

### Tell, Don't Ask

**What It Is:** Instead of asking an object for its data and then making a decision based on that data, tell the object what to do and let it make the decision internally.

**Why It Matters:** When you ask an object for its state and then decide externally, you're pulling responsibility out of the object and duplicating decision logic across callers.

**How to Apply:**
- Instead of `if order.getStatus() == 'paid': order.setStatus('shipped')` → `order.ship()` — the order knows its own rules for when shipping is valid
- Objects should encapsulate both data and the behavior that operates on that data
- This reinforces encapsulation and SRP: the object owns its own state transitions

**Anti-pattern — Anemic Domain Model:** Objects that are just data holders (getters/setters) with all logic living in external services. The service "asks" the object for all its fields, makes decisions, then "tells" the object to update its fields. The object has no behavior.

---

## §8.2: Design-Level Principles

*Apply when designing the relationships between modules, components, and services.*

---

### Fail Fast

**What It Is:** When something goes wrong, fail immediately and visibly rather than continuing with corrupted state. Detect errors as early as possible in the processing flow.

**Why It Matters:** Late failures are harder to diagnose because the cause and the symptom are separated by time and code. A null reference that causes a crash 10 function calls later is much harder to debug than a validation error at the entry point.

**How to Apply:**
- Validate input at the boundary (router/controller layer) — reject invalid data before it enters the system
- Use assertions for invariants that should never be violated
- Fail at startup if configuration is missing, not on first use minutes later
- Prefer exceptions over error codes — exceptions are impossible to accidentally ignore

**Anti-pattern — Defensive Ignored Errors:** `try: ... except: pass` — silently swallowing errors leads to data corruption discovered days or weeks later.

---

### High Cohesion / Low Coupling

**What It Is:** Cohesion measures how closely related the elements within a module are. Coupling measures how dependent modules are on each other. Good design maximizes cohesion and minimizes coupling.

**Why It Matters:** High cohesion means each module does one thing well. Low coupling means modules can be changed, tested, and deployed independently. Together, they make systems maintainable.

**How to Apply:**
- Group related functions and data together (high cohesion) — a `UserRepository` that handles all user data access is cohesive
- Connect modules through narrow interfaces (low coupling) — a service depends on a repository interface, not on its SQL implementation
- Measure: if changing one module forces you to change three others, coupling is too high

**Anti-pattern:** A "utilities" module with 50 unrelated functions — low cohesion. A service that directly accesses another service's database tables — high coupling.

---

### Composition over Inheritance

**What It Is:** Prefer assembling behavior by combining objects (composition) rather than inheriting behavior from parent classes. Inheritance creates a rigid hierarchy; composition creates flexible assembly.

**Why It Matters:** Class hierarchies over 2-3 levels deep become fragile — changes to a base class cascade through all descendants. Inheritance couples subclasses to the parent's implementation, not just its interface.

**How to Apply:**
- Use inheritance for true "is-a" relationships (a Dog is an Animal) with stable base classes
- Use composition for "has-a" and "uses-a" relationships (a Car has an Engine, a Service uses a Repository)
- The Strategy pattern (§11.3) is composition in action: inject the behavior you need

**Anti-pattern — Deep Inheritance Trees:** `AdminUser extends PremiumUser extends VerifiedUser extends RegisteredUser extends User extends BaseModel extends AbstractEntity` — 7 levels. A change to BaseModel risks breaking everything above it.

---

### Program to Interfaces, Not Implementations

**What It Is:** Depend on abstractions (interfaces, abstract classes, protocols) rather than concrete implementations. This is DIP (§8.1) applied at the design level.

**Why It Matters:** When code depends on a concrete class, it's locked to that specific implementation. Swapping it out — for testing, for a different provider, for scaling — requires modifying every consumer.

**How to Apply:**
- Define interfaces in the layer that consumes them (service layer defines `Repository` interface)
- Inject implementations through constructors (§6.4)
- Type hints and function signatures reference the interface, not the implementation

**Anti-pattern:** Importing `PostgresUserRepository` directly in `UserService` instead of depending on a `UserRepository` interface.

---

### Hollywood Principle (Inversion of Control)

**What It Is:** "Don't call us, we'll call you." High-level components define the workflow; low-level components provide behavior that is called at the right time. Control flows from framework to application, not the other way around.

**Why It Matters:** It inverts the traditional flow where application code orchestrates everything. Frameworks, middleware pipelines, and event systems all implement this principle, making application code simpler and more focused.

**How to Apply:**
- Middleware pipelines: your middleware defines `handle(request)`, the framework calls it at the right time
- Dependency injection containers: you register implementations, the container calls you when instances are needed
- Event-driven architecture: you register listeners, the event bus calls them when events fire

**Related:** This is the conceptual foundation for IoC containers, framework hooks, and event-driven architecture (§9.8).

---

### Encapsulation

**What It Is:** Hide the internal implementation details of a module and expose only what is necessary through a well-defined public interface. Protect invariants by controlling how state is accessed and modified.

**Why It Matters:** When internals are exposed, every consumer becomes coupled to implementation details. Changing how a class stores its data breaks every caller that accesses that data directly.

**How to Apply:**
- Make fields private; expose behavior through methods
- Control state transitions through methods that enforce invariants: `account.withdraw(amount)` validates the balance, `account.balance -= amount` does not
- Module APIs should be narrow: only export what consumers need

**Anti-pattern — Public Fields with External Logic:** A `BankAccount` with a public `balance` field. Callers set `account.balance = -1000` — no invariant check. The account should expose `withdraw()` and `deposit()` that enforce rules internally.

---

### Postel's Law (Robustness Principle)

**What It Is:** "Be conservative in what you send, be liberal in what you accept." When producing output, be strict and well-formed. When consuming input, be tolerant of minor variations.

**Why It Matters:** In distributed systems and APIs, strict output ensures consumers can rely on your format. Tolerant input prevents unnecessary failures when callers have minor format differences.

**How to Apply:**
- API responses should follow a consistent, documented schema exactly (conservative output)
- API inputs should accept reasonable variations: trim whitespace, handle optional fields gracefully, accept both upper and lowercase where reasonable (liberal input)
- Balance: don't be *too* liberal — accepting malformed data silently can hide bugs

**Anti-pattern — Strict Both Ways:** An API that rejects requests with trailing whitespace in a string field, or fails because a date uses `YYYY-MM-DD` instead of `YYYY/MM/DD`. Minor format differences should not cause failures.

**Anti-pattern — Liberal Both Ways:** An API that accepts anything and also returns inconsistent formats. Consumers can never rely on the response shape.

---

## §8.3: Architecture-Level Principles

*Apply when making decisions about the structure of the overall system.*

---

### Conway's Law

**What It Is:** "Organizations which design systems are constrained to produce designs which are copies of the communication structures of these organizations." Software architecture mirrors team structure.

**Why It Matters:** If you want microservices but have a single team, you'll get a distributed monolith. If you want a monolith but have four autonomous teams, you'll get four loosely integrated services. Conway's Law is descriptive, not prescriptive — fight it at your peril.

**How to Apply:**
- Align team boundaries with system boundaries (the "Inverse Conway Maneuver")
- If a single developer builds the full stack, a monolith/modular monolith (§9.1-9.2) is the natural architecture
- For personal projects: you are one team — design accordingly

---

### CAP Theorem

**What It Is:** In a distributed data system, you can guarantee at most two of three properties: **Consistency** (every read returns the most recent write), **Availability** (every request receives a response), and **Partition Tolerance** (the system continues despite network failures between nodes).

**Why It Matters:** Network partitions will happen. When they do, you must choose between consistency (reject requests until partition heals) and availability (serve potentially stale data). This choice shapes your entire data architecture.

**How to Apply:**
- CP systems (Consistency + Partition Tolerance): banking, inventory — correctness over availability
- AP systems (Availability + Partition Tolerance): social media feeds, product catalogs — availability over perfect consistency
- CA systems effectively don't exist in distributed environments — partitions are inevitable

---

### PACELC Theorem

**What It Is:** Extends CAP by adding: even when there is no partition (the normal case), there is still a trade-off between **Latency** and **Consistency**. Full statement: if Partition, choose Availability or Consistency; Else, choose Latency or Consistency.

**Why It Matters:** CAP only applies during failures. PACELC acknowledges that even in normal operation, replicating data for consistency adds latency. This is the everyday version of the trade-off.

**How to Apply:**
- PACELC helps choose between strongly consistent databases (high latency for writes) and eventually consistent databases (low latency, but reads may be stale)
- Most web applications choose PA/EL: available during partitions, low latency normally — accept eventual consistency

---

### Idempotence

**What It Is:** An operation is idempotent if performing it multiple times has the same effect as performing it once. `f(f(x)) = f(x)`.

**Why It Matters:** In distributed systems, messages can be delivered multiple times (network retry, consumer crash mid-processing). Idempotent operations handle this safely without creating duplicate records or double-charging customers.

**How to Apply:**
- Use idempotency keys for payment and mutation APIs: `PUT /orders/{id}` is naturally idempotent; `POST /orders` needs a client-generated idempotency key
- Design database operations as upserts where appropriate
- Event handlers should check "has this event already been processed?" before acting

**Related:** Retry + Idempotency pattern (§11.4), Inbox Pattern (§11.4).

---

### Event-Driven Thinking

**What It Is:** Model the system as a flow of events (things that happened) rather than a sequence of synchronous request-response calls. Events are facts about the past; commands are requests for the future.

**Why It Matters:** Synchronous calls create temporal coupling — if the downstream service is slow or down, the caller is blocked. Events decouple producers from consumers in both time and knowledge.

**How to Apply:**
- Instead of "UserService calls EmailService.sendWelcome()" → "UserService publishes UserCreated event, EmailService subscribes and sends welcome email"
- Events enable adding new consumers without modifying the producer
- Use when: the producer doesn't need the consumer's result, OR multiple consumers need the same trigger

**Related:** Event-Driven Architecture (§9.8), Observer pattern (§11.3), Messaging (§12.4).

---

### Design for Failure

**What It Is:** Assume that every external call, database query, and network hop can fail, and design the system to degrade gracefully rather than crash catastrophically.

**Why It Matters:** In production, failures are not exceptional — they are routine. Hardware fails, networks partition, services deploy, databases restart. Systems that don't plan for failure give users a white screen instead of a degraded experience.

**How to Apply:**
- Implement timeouts on all external calls — never wait indefinitely
- Use Circuit Breaker (§11.4) to fail fast when a downstream service is consistently failing
- Design fallback behavior: show cached data, queue the request for retry, or show a degraded UI
- Use Bulkhead (§11.4) to isolate failures — a slow recommendation engine shouldn't crash the checkout flow

---

### The Twelve-Factor App

**What It Is:** Twelve principles for building cloud-native applications that are deployable, scalable, and maintainable. Originally from Heroku (2011), still foundational.

| # | Factor | Principle |
|---|--------|-----------|
| I | Codebase | One codebase tracked in version control, many deploys |
| II | Dependencies | Explicitly declare and isolate dependencies |
| III | Config | Store config in environment variables |
| IV | Backing Services | Treat databases, queues, caches as attached resources |
| V | Build, Release, Run | Strictly separate build and run stages |
| VI | Processes | Execute the app as stateless processes |
| VII | Port Binding | Export services via port binding |
| VIII | Concurrency | Scale out via the process model |
| IX | Disposability | Fast startup, graceful shutdown |
| X | Dev/Prod Parity | Keep development, staging, and production as similar as possible |
| XI | Logs | Treat logs as event streams |
| XII | Admin Processes | Run admin tasks as one-off processes |

**Related:** Configuration Management (§6.11) implements Factors III and IV.

---

### CQRS as Principle

**What It Is:** Separate the model for reading data from the model for writing data. Queries (reads) and Commands (writes) have fundamentally different requirements and should be optimized independently.

**Why It Matters:** Read operations typically need denormalized, pre-computed views for performance. Write operations need normalized, validated data for consistency. Forcing both through the same model creates compromises in both directions.

**How to Apply:**
- At the simplest level: separate read DTOs from write DTOs, even using the same database
- At full CQRS: separate read and write databases, with event-based synchronization
- See §6.9 for implementation-level CQRS vs CRUD decision, §9.14 for CQRS + Event Sourcing as architecture

---

## §8.4: Responsible Design Principles

*Apply as cross-cutting constraints at any level of the system.*

---

### Privacy by Design

**What It Is:** Privacy is a requirement of the architecture, not a compliance patch applied after launch. Data minimization, consent management, and PII protection are designed into the system from day one.

**How to Apply:**
- Collect only the data you need (data minimization)
- Encrypt PII at rest and in transit
- Implement right-to-deletion: design data models so user data can be fully purged
- Log events, not user data — `"user logged in"` not `"john@email.com logged in"`
- Audit access to sensitive data

**Regulatory context:** GDPR (EU), CCPA (California), Ley 1581 (Colombia), LGPD (Brazil) — all require privacy by design. Retroactive compliance is vastly more expensive than upfront design.

---

### Security by Design

**What It Is:** Security is an architectural layer from the initial design, not an audit performed after implementation. Threat modeling happens alongside architecture design, not after.

**How to Apply:**
- Perform threat modeling during architecture phase (§4): identify assets, entry points, and potential attack surfaces
- Apply defense in depth: authentication, authorization, input validation, output encoding, encryption — multiple layers, not one
- Follow OWASP guidelines: Web Top 10 (§3), LLM Top 10 (§1), Agentic Top 10 (§2)
- Assume breach: design monitoring, alerting, and incident response into the system

**Related:** Security-Reviewer agent, web-security-guidelines.md, llm-security-guidelines.md.

---

### Accessibility by Design

**What It Is:** Inclusion is a functional requirement, not an optional "nice to have." WCAG 2.2 AA compliance is a baseline, not a stretch goal.

**How to Apply:**
- Semantic HTML first — accessibility is built into the platform when used correctly
- Keyboard navigation for all interactive elements
- Color contrast ratios (4.5:1 minimum for text)
- Screen reader testing as part of the QA process
- See §7.7 for implementation checklist

---

### Green Software / Sustainable Architecture — *Green by Design*

**What It Is:** Designing software with awareness of its energy consumption, computational waste, and long-term resource efficiency. Efficiency is not just performance — it is environmental responsibility.

**Why It Matters:** Every unnecessary computation, redundant query, and unbounded data transfer consumes energy across the full stack — from client devices to cloud data centers. Software that wastes resources at scale contributes meaningfully to carbon emissions. By enforcing efficient patterns at design time, the vast majority of waste can be eliminated *before it reaches production*.

**How to Apply:**
- Right-size infrastructure: don't run 4 replicas when 1 handles the load
- Optimize query patterns: N+1 queries don't just waste time, they waste energy
- Use caching effectively to avoid redundant computation
- Choose serverless for sporadic workloads — pay (and consume energy) only for what you use
- Minimize data transfer: compress API responses, paginate results, avoid fetching unnecessary fields
- Prefer event-driven and reactive patterns over polling loops
- Enforce batch limits (≤500 lines) to prevent runaway generation and review cycles
- Use lazy / JIT loading — load knowledge, assets, and data only when needed
- Avoid O(n²+) algorithms on user-scaled data without documented justification
- Process work asynchronously when the caller does not need an immediate response

**Anti-Patterns (Red Flags):**
- Polling an API every N seconds when webhooks / Server-Sent Events are available
- Fetching all records (`SELECT *` without pagination) when only a subset is needed
- Running full model inference when a rules-based check would suffice
- Keeping idle connections, threads, or containers alive "just in case"
- Duplicating computation across services instead of caching shared results

> **PRAXIS alignment:** Batch limits (§2.2), JIT knowledge loading (§3.1), artifact-chain (§4.1), phase skipping (Tier 0/1), and CC ≤ 10 already enforce green patterns structurally. This section codifies the *intent* behind those mechanisms.
> PRAXIS treats sustainability as a *built-in quality attribute*, not an afterthought.

---

### Safe by Design

**What It Is:** When AI agents participate in software development, safety is a structural property of the workflow — not an opt-in behavior or post-incident patch. Every AI-driven change, regardless of perceived size, must pass through human confirmation, be traceable and be validated before completion.

**Why It Matters:** Autonomous AI agents that execute changes without human awareness or traceability create catastrophic risk. Even a single-file bug fix can cascade through dependencies, introduce regressions, or violate architectural contracts. The cost of a 30-second confirmation step is negligible compared to the cost of an unreviewed autonomous change in production. As AI-assisted development scales, the blast radius of unchecked agent actions grows proportionally.

**How to Apply:**
- Require human-in-the-loop (HITL) confirmation before any AI-generated code is applied — the human confirms *what will change* before implementation begins
- Maintain traceability: every change, including micro-fixes, should be traceable to a documented spec or change request — not just a verbal description
- Perform blast radius analysis before implementation: identify affected files, dependencies, and downstream consumers before modifying code
- Run the full test suite, not just affected scope — regressions frequently appear in modules the change did not directly touch
- Preserve human repository ownership: AI agents recommend commits and changes; humans manage the repository, branches, and deployments
- Implement escalation triggers: detect when a change exceeds its initial scope (e.g., a "one-file fix" that touches five modules) and escalate to a more thorough workflow
- Use quality gates as blocking checkpoints — progression requires meeting defined criteria, not just completion
- Design for rollback: failed changes should revert to the last known-good state without manual intervention

**Anti-Patterns (Red Flags):**
- AI agent implements a "simple fix" that breaks downstream modules because no dependency analysis was performed
- Agent autonomously pushes code that the developer never reviewed or approved
- A quick fix has no record — impossible to trace what changed, why, or who approved it
- Agent runs only directly affected tests — misses regressions in unrelated modules caused by shared state or transitive dependencies
- AI agent delegated with full autonomy causes cascading failures across services without any escalation mechanism
- "Maximum autonomy" mode for AI agents with no confirmation step — treating speed as more important than safety

> **PRAXIS alignment:** The Plan step at every tier (including Tier 0) with mandatory HITL confirmation, combined with full test suite anti-regression, spec traceability (story-lite / story), blast radius analysis, and escalation triggers, makes safety a structural property of every workflow — not an afterthought or optional configuration.

---

### Ethical Design

**What It Is:** Considerations of bias, fairness, transparency, and societal impact as constraints on design decisions. Especially critical in systems that use AI for decision-making.

**How to Apply:**
- Evaluate training data for bias when using ML/AI features
- Provide transparency: if an AI makes a decision that affects users, explain why
- Design opt-out mechanisms for AI-driven personalization
- Consider the "worst-case user": how could this feature harm the most vulnerable user?
- See §13.12 for Responsible AI architectural constraints

---

## §8.5: When Principles Conflict

*No principle is absolute. All are contextual. When principles contradict, the following heuristics help navigate the decision.*

---

### YAGNI vs Extensibility

**Conflict:** YAGNI says don't build what you don't need. OCP says design for extension. When do you add extension points?

**Resolution:** Build for today's requirements. Add extension points only when:
1. The next iteration is planned and funded (not hypothetical)
2. The cost of adding the extension point now is significantly less than retrofitting later
3. You have concrete evidence (not speculation) that the extension will be needed

**Default:** Favor YAGNI. Refactoring working code is usually cheaper than maintaining unused abstractions.

---

### DRY vs Coupling

**Conflict:** DRY says don't repeat knowledge. But extracting a shared module between two services creates coupling between them.

**Resolution:** If the duplicated code represents the same business rule, extract it. If it's coincidentally similar code that could diverge, let it duplicate. Two independent modules with similar code is better than one shared module that couples them.

**Litmus test:** If one module changes the shared code and the other must update to match, it was truly the same knowledge — DRY was right to extract. If one module changes the code and the other is unaffected, it was coincidental duplication — coupling would have been worse.

---

### KISS vs Correctness

**Conflict:** The simple solution is a shortcut that may produce incorrect results in edge cases. The correct solution is complex.

**Resolution:** Accept complexity when it prevents:
- Data corruption or loss
- Security vulnerabilities
- Financial miscalculations
- Safety-critical errors

For non-critical features, the simpler approximation may be acceptable. Document the trade-off in an ADR.

---

### Privacy vs Observability

**Conflict:** You need logs to debug production issues. But logging user data creates privacy risk.

**Resolution:** Log events and context, not user data. `"Payment failed — orderId: X, gateway: stripe, errorCode: insufficient_funds"` is debuggable without PII. `"Payment failed — user: john@email.com, card: 4111..."` is a liability.

**Rule:** When in doubt, log less. Redact PII by default. Use correlation IDs to trace requests without logging user identity.

---

### Abstraction vs Simplicity

**Conflict:** An abstraction layer would make the code extensible, but adds indirection for a single implementation.

**Resolution:** Introduce abstractions when you have 3+ concrete cases, not before (the "Rule of Three"). One implementation behind an interface is speculative abstraction — it adds complexity without proven benefit.

**Exception:** When the abstraction is needed for testability (mocking a database or external service), a single-implementation interface is justified.

---

### The Meta-Principle

**No principle is absolute. All are contextual.** The mark of a mature engineer is not knowing the principles — it's knowing when to deviate from them and documenting why (ADR).

When uncertain, favor the option that is **easiest to change later**. Reversible decisions don't need perfection; irreversible decisions deserve deliberation.
