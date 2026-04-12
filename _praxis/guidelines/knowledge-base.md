# PRAXIS Knowledge Base — Router & Index

> **Purpose:** Central index that maps agent roles to specialized knowledge files.
> Always loaded by Architect, Backend Developer, Frontend Developer, and Code Reviewer agents.
> Agents use `@` references to load specific catalog files JIT — never load all catalogs at once.

---

## How This Knowledge Base Works

```
┌────────────────────────────────────────────────────────────────┐
│  THIS FILE (Router) — loaded by all build/review agents        │
│  Contains: role→file map, decision trees, pattern index        │
├────────────────────────────────────────────────────────────────┤
│  TIER 1: Implementation Guidelines (always loaded per role)    │
│  ├── dev-guidelines.md          — coding standards & gates     │
│  ├── backend-architecture.md    — §6: backend impl patterns   │
│  └── frontend-architecture.md   — §7: frontend impl patterns  │
├────────────────────────────────────────────────────────────────┤
│  TIER 2: Knowledge Catalogs (loaded JIT via this router)       │
│  ├── principles.md              — §8: software principles     │
│  ├── architecture-styles-backend.md  — §9: backend styles     │
│  ├── architecture-styles-frontend.md — §10: frontend styles   │
│  ├── design-patterns.md         — §11: GoF + arch + DDD       │
│  ├── integration-patterns.md    — §12: comms & integration    │
│  ├── agentic-architecture.md    — §13: AI agent architecture  │
│  ├── refactoring-guidelines.md  — §14: code smells & refactoring │
│  └── observability-guidelines.md — §15: metrics, logs, traces │
├────────────────────────────────────────────────────────────────┤
│  TIER 3: Security & Governance (loaded by security agents)     │
│  ├── llm-security-guidelines.md      — §1: OWASP LLM Top 10  │
│  ├── agentic-security-guidelines.md  — §2: OWASP Agentic 10  │
│  ├── web-security-guidelines.md      — §3: OWASP Web Top 10  │
│  ├── nist-ai-rmf-guidelines.md       — §4: NIST AI RMF       │
│  └── dora-ai-guidelines.md           — §5: DORA AI            │
└────────────────────────────────────────────────────────────────┘
```

---

## Agent → File Loading Map

| Agent | Always Load | Load JIT When Needed |
|-------|------------|----------------------|
| **Architect** | dev-guidelines, backend-architecture, frontend-architecture | principles, architecture-styles-backend, architecture-styles-frontend, design-patterns, integration-patterns, agentic-architecture, observability-guidelines (if NFRs include observability) |
| **Backend Developer** | dev-guidelines, backend-architecture | principles (for principle questions), design-patterns (for unfamiliar patterns), refactoring-guidelines (for `/refactor:*` commands), observability-guidelines (if implementing instrumentation) |
| **Frontend Developer** | dev-guidelines, frontend-architecture | principles (for principle questions), design-patterns (for unfamiliar patterns), refactoring-guidelines (for `/refactor:*` commands), observability-guidelines (if implementing instrumentation) |
| **Code Reviewer** | dev-guidelines, backend-architecture OR frontend-architecture | principles (to validate principle adherence), design-patterns (to validate pattern usage), refactoring-guidelines (for smell detection during review), observability-guidelines (for observability review) |
| **Security Reviewer** | Tier 3 security files | — |

**Rule:** Load a Tier 2 catalog only when the current task requires knowledge from that catalog. Use the indexes below to find the right file and section.

---

## Architecture Style Decision Tree

> Use when selecting the system architecture during `/architect:design`.

```
Is this a personal/small project with a single deployment target?
├── YES → §9.1 Monolithic Layered or §9.2 Modular Monolith
│         (start simple, split later if needed)
└── NO →
    Does the project need independently deployable services?
    ├── YES →
    │   Is the team experienced with distributed systems?
    │   ├── YES → §9.6 Microservices
    │   └── NO → §9.2 Modular Monolith (prepare for future split)
    └── NO →
        Is the domain complex with rich business rules?
        ├── YES → §9.13 DDD + §9.10 Hexagonal or §9.11 Clean Architecture
        └── NO →
            Is it event-heavy (notifications, workflows, async)?
            ├── YES → §9.8 Event-Driven Architecture
            └── NO →
                Is it AI/LLM-powered?
                ├── YES → §13 Agentic Architecture
                └── NO → §9.1 Monolithic Layered (default safe choice)
```

**Frontend style selection:** See §10.10 in @_praxis/guidelines/architecture-styles-frontend.md

---

## Pattern Quick Index

> Alphabetical index of all patterns, principles, and styles. Use `@_praxis/guidelines/{file}` to load the relevant file.

### Principles (§8) → @_praxis/guidelines/principles.md

| Entry | Section | Summary |
|-------|---------|---------|
| Accessibility by Design | §8.4 | Inclusion as functional requirement, not optional enhancement |
| CAP Theorem | §8.3 | Consistency, Availability, Partition Tolerance — pick two |
| Composition over Inheritance | §8.2 | Prefer composition; deep inheritance hierarchies are anti-patterns |
| Conway's Law | §8.3 | Organization structure shapes software architecture |
| CQRS as Principle | §8.3 | Separate reads from writes as architectural decision |
| Design for Failure | §8.3 | Assume everything fails; build resilience from day one |
| DRY | §8.1 | Knowledge duplication vs code duplication distinction |
| Encapsulation | §8.2 | Hide implementation, expose only intent |
| Ethical Design | §8.4 | Bias, fairness, transparency as design constraints |
| Event-Driven Thinking | §8.3 | Reason in events, not synchronous calls |
| Fail Fast | §8.2 | Detect errors early in the flow, don't hide them |
| Green Software / Green by Design | §8.4 | Energy efficiency, resource sustainability, computational waste prevention — PRAXIS "Green by Design" principle |
| High Cohesion / Low Coupling | §8.2 | Fundamental balance of modular design |
| Hollywood Principle | §8.2 | Don't call us, we'll call you — IoC as concept |
| Idempotence | §8.3 | Operations repeatable without side effects |
| Interface Segregation | §8.1 | Cohesive, specialized interfaces |
| KISS | §8.1 | Accidental vs essential complexity |
| Law of Demeter | §8.1 | Talk only to direct neighbors |
| Liskov Substitution | §8.1 | Correct inheritance vs abused inheritance |
| Open/Closed | §8.1 | Extensible without modification |
| PACELC Theorem | §8.3 | Extends CAP with latency as trade-off variable |
| Postel's Law | §8.2 | Conservative in output, liberal in input |
| Privacy by Design | §8.4 | Privacy as architecture requirement, not afterthought |
| Program to Interfaces | §8.2 | Depend on abstractions, not implementations |
| Security by Design | §8.4 | Security as architectural layer from day one |
| Separation of Concerns | §8.1 | Divide responsibilities to reduce coupling |
| Single Responsibility | §8.1 | One reason to change per class/module |
| SOLID (complete) | §8.1 | All five principles with depth |
| Tell, Don't Ask | §8.1 | Instruct objects, don't interrogate them |
| Twelve-Factor App | §8.3 | Cloud-native application principles |
| YAGNI | §8.1 | Cost of building what's not needed yet |

### Backend Architecture Styles (§9) → @_praxis/guidelines/architecture-styles-backend.md

| Entry | Section | Summary |
|-------|---------|---------|
| Cell-Based Architecture | §9.16 | Independent cells with own resources — hyperscaler scale |
| Clean Architecture | §9.11 | Dependency layers: Entities → Use Cases → Adapters → Frameworks |
| CQRS + Event Sourcing | §9.14 | Event log as source of truth, full command/query separation |
| Domain-Driven Design | §9.13 | Bounded Contexts, Aggregates, Ubiquitous Language |
| Event-Driven Architecture | §9.8 | Events as first-class citizens, producers/consumers/brokers |
| Hexagonal (Ports & Adapters) | §9.10 | Domain core isolated from infrastructure |
| Microkernel / Plugin | §9.4 | Minimal core extensible via plugins |
| Microservices | §9.6 | Bounded contexts as deployment units |
| Modular Monolith | §9.2 | Well-structured monolith with module boundaries |
| Monolithic Layered (N-Tier) | §9.1 | Traditional layered architecture |
| Onion Architecture | §9.12 | Similar to Clean/Hexagonal — comparison provided |
| Pipe & Filter | §9.3 | Chain of independent transformations |
| Reactive Architecture | §9.7 | Responsive, resilient, elastic, message-oriented |
| Serverless (FaaS) | §9.15 | Functions as a Service — event-driven execution model |
| SOA | §9.5 | Service-Oriented Architecture — lessons learned |
| Space-Based Architecture | §9.9 | Eliminate DB bottleneck for extreme scale |

### Frontend Architecture Styles (§10) → @_praxis/guidelines/architecture-styles-frontend.md

| Entry | Section | Summary |
|-------|---------|---------|
| Atomic Design | §10.5 | Atoms → Molecules → Organisms → Templates → Pages |
| Flux / Redux | §10.4 | Unidirectional data flow as state architecture |
| Islands Architecture | §10.7 | Selective rendering, partial hydration |
| Micro-Frontends | §10.6 | Frontend as distributed system |
| MVC | §10.1 | Model-View-Controller — origin and modern relevance |
| MVP | §10.2 | Model-View-Presenter — key differences from MVC |
| MVVM | §10.3 | Model-View-ViewModel — reactive model |
| PWA | §10.9 | Service Workers, offline-first, native capabilities |
| SSR vs CSR vs SSG | §10.8 | Rendering strategy as architectural decision |

### Design Patterns (§11) → @_praxis/guidelines/design-patterns.md

| Entry | Section | Summary |
|-------|---------|---------|
| Abstract Factory | §11.1 | Create families of related objects |
| Adapter | §11.2 | Convert interface to expected interface |
| Aggregate (DDD) | §11.5 | Consistency boundary with root entity |
| Ambassador | §11.2 | Proxy for service network communication |
| Anti-Corruption Layer | §11.4 | Translation layer protecting domain from external models |
| Bounded Context (DDD) | §11.5 | Linguistic and model boundary |
| Bridge | §11.2 | Decouple abstraction from implementation |
| Builder | §11.1 | Construct complex objects step by step |
| Bulkhead | §11.4 | Failure isolation to protect the whole system |
| Chain of Responsibility | §11.3 | Pass request along handler chain |
| Circuit Breaker | §11.4 | Resilience against external service failures |
| Command | §11.3 | Encapsulate request as object |
| Competing Consumers | §11.4 | Multiple instances consuming from queue for scale |
| Composite | §11.2 | Tree structure of objects treated uniformly |
| Decorator | §11.2 | Add behavior dynamically without subclassing |
| Domain Event (DDD) | §11.5 | Significant business occurrence as first-class object |
| Entity (DDD) | §11.5 | Identity-based, mutable, lifecycle-tracked object |
| Facade | §11.2 | Simplified interface to complex subsystem |
| Factory Method | §11.1 | Delegate instantiation to subclasses |
| Feature Flags | §11.4 | Toggle features without deployment |
| Flyweight | §11.2 | Share fine-grained objects efficiently |
| Inbox Pattern | §11.4 | Exactly-once processing of incoming messages |
| Iterator | §11.3 | Sequential access without exposing structure |
| Mediator | §11.3 | Reduce direct dependencies between objects |
| Memento | §11.3 | Capture and restore object state |
| Observer | §11.3 | Notify dependents of state changes |
| Outbox Pattern | §11.4 | Consistency between DB and messaging |
| Prototype | §11.1 | Clone existing objects |
| Proxy | §11.2 | Surrogate controlling access to another object |
| Repository | §11.4 | Data access abstraction (cross-ref §6.2) |
| Retry + Idempotency | §11.4 | Safe retries without side effects |
| Saga Pattern | §11.4 | Distributed transactions — choreography vs orchestration |
| Sidecar | §11.2 | Auxiliary component extending functionality |
| Singleton | §11.1 | Single instance with global access |
| Specification (DDD) | §11.5 | Business rule as composable, reusable object |
| State | §11.3 | Alter behavior when internal state changes |
| Strangler Fig | §11.4 | Gradual monolith migration |
| Strategy | §11.3 | Interchangeable algorithms |
| Template Method | §11.3 | Define skeleton, defer steps to subclasses |
| Unit of Work | §11.4 | Transactional management of repositories |
| Value Object (DDD) | §11.5 | Immutable, equality by value |
| Visitor | §11.3 | Add operations without modifying classes |

### Integration Patterns (§12) → @_praxis/guidelines/integration-patterns.md

| Entry | Section | Summary |
|-------|---------|---------|
| API Design (REST/GraphQL/gRPC) | §12.7 | Trade-offs comparison for API technology selection |
| API Gateway | §12.1 | Unified entry point to services |
| Backend for Frontend (BFF) | §12.2 | Channel-specialized APIs |
| Communication Mechanisms | §12.6 | Webhook vs Polling vs WebSocket vs SSE |
| Data Mesh | §12.5 | Domain-owned data as product |
| Messaging & Queues | §12.4 | Broker vs Streaming (RabbitMQ vs Kafka concepts) |
| Platform Engineering & IDP | §12.8 | Internal Developer Platforms, Golden Paths |
| Service Mesh | §12.3 | Infrastructure for inter-service communication |

### Agentic AI Architecture (§13) → @_praxis/guidelines/agentic-architecture.md

| Entry | Section | Summary |
|-------|---------|---------|
| Agent Fundamentals | §13.1 | Model, Memory, Tools, Planning components |
| Agent Memory Architecture | §13.2 | In-context, external, episodic, semantic, Graph Memory |
| Dry-Run Harness | §13.6 | Sandbox simulation before production execution |
| Ensemble Decision-Making | §13.6 | Multi-agent voting to reduce bias |
| GenAI Design Patterns | §13.9 | Guardrails, Fallback, HITL, Routing, Context Window |
| Grounding & RAG | §13.3 | RAG pipeline, advanced RAG, GraphRAG |
| Interoperability Protocols | §13.8 | MCP, A2A, emerging standards |
| LLMOps & Observability | §13.11 | Traces, evals, prompt versioning, monitoring |
| Multi-Agent Architectures | §13.7 | Orchestrator-Worker, P2P, Hierarchical, Meta-Controller |
| NFRs for AI Systems | §13.10 | Latency, cost, non-determinism, hallucinations, Edge AI |
| Planning & Execution | §13.5 | Plan-and-Execute, ReWOO, Tool Use patterns |
| Reasoning Patterns | §13.4 | ReAct, CoT, Tree of Thoughts, Reflection |
| Responsible AI | §13.12 | FATE, PII, model portability, regulation |

---

## Principle Conflicts — Quick Reference

> When principles contradict, context determines which takes priority. These are the most common conflicts.

| Conflict | Resolution Heuristic |
|----------|---------------------|
| **YAGNI vs Extensibility** | Build for today's requirements. Add extension points only when the next iteration is planned and likely. Speculative generality is a known anti-pattern. |
| **DRY vs Coupling** | Duplicating code across modules is acceptable if the alternative creates cross-module coupling. Two independent modules with similar code is better than one shared module that couples them. |
| **KISS vs Correctness** | Accept complexity when it prevents data corruption, security vulnerabilities, or correctness bugs. Complexity must earn its place through a concrete risk it mitigates. |
| **Privacy vs Observability** | When in doubt, log less. Redact PII by default. Observability should capture what happened, not who did it with what data. |
| **Performance vs Readability** | Write readable code first. Optimize only after measuring. The exception: known O(n²) algorithms on large datasets — fix those proactively. |
| **Abstraction vs Simplicity** | Introduce abstractions when you have 3+ concrete cases, not before. One implementation behind an interface is speculative abstraction. |

**The meta-principle:** No principle is absolute. All are contextual. When unsure, favor the option that is easiest to change later.

---

## Cross-Reference Matrix

> Which patterns relate to which architecture styles.

| Architecture Style | Key Patterns Used |
|-------------------|-------------------|
| Hexagonal / Clean / Onion (§9.10-9.12) | Repository (§6.2, §11.4), DI (§6.4), Value Object + Entity + Aggregate (§11.5), ACL (§11.4) |
| Microservices (§9.6) | API Gateway (§12.1), BFF (§12.2), Circuit Breaker (§11.4), Saga (§11.4), Outbox (§11.4), Service Mesh (§12.3) |
| Event-Driven (§9.8) | Observer (§11.3), CQRS (§6.9, §9.14), Event Sourcing (§9.14), Competing Consumers (§11.4) |
| DDD (§9.13) | Aggregate (§11.5), Value Object (§11.5), Bounded Context (§11.5), ACL (§11.4), Domain Event (§11.5) |
| Modular Monolith (§9.2) | Facade (§11.2), Feature Flags (§11.4), Strangler Fig (§11.4) |
| Multi-Agent (§13.7) | Guardrails (§13.9), HITL (§13.9), Routing (§13.9), MCP (§13.8), Dry-Run (§13.6) |
