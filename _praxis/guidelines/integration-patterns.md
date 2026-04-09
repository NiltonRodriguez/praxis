# Integration & Communication Patterns

> Patterns for connecting systems, services, and data sources.
> Covers the "often forgotten" layer between services.
> Referenced by: Architect agent (JIT via knowledge-base.md).

---

## §12.1: API Gateway Pattern

**What It Is:** A single entry point for all client requests in a microservices architecture. The gateway routes requests to the appropriate backend service, handles cross-cutting concerns (authentication, rate limiting, SSL termination, response caching), and can aggregate responses from multiple services.

**Components & Structure:**

```
┌────────────┐     ┌──────────────┐     ┌──────────┐
│ Web Client  │────▶│              │────▶│ Service A │
└────────────┘     │              │     └──────────┘
┌────────────┐     │  API Gateway  │     ┌──────────┐
│ Mobile App  │────▶│              │────▶│ Service B │
└────────────┘     │              │     └──────────┘
┌────────────┐     │              │     ┌──────────┐
│ Third Party │────▶│              │────▶│ Service C │
└────────────┘     └──────────────┘     └──────────┘
```

**Responsibilities:**
- **Routing:** Direct requests to the correct backend service based on path/headers
- **Authentication:** Verify JWT/API keys before forwarding to services
- **Rate Limiting:** Enforce request limits per client/API key
- **Load Balancing:** Distribute requests across service instances
- **Response Aggregation:** Combine responses from multiple services into one
- **Protocol Translation:** Accept REST from clients, forward as gRPC to services
- **SSL Termination:** Handle TLS at the edge, internal traffic can be plaintext (within a trusted network)

**When to Use:** Microservices architectures where clients shouldn't know about individual service addresses. Any system with multiple backend services and multiple client types.

**When NOT to Use:** Monolithic applications (the monolith IS the gateway). Simple APIs with a single backend service.

**Trade-offs:**
- (+) Single point for cross-cutting concerns — DRY for auth, rate limiting, logging
- (+) Clients have a single address, regardless of backend topology changes
- (+) Can transform responses (aggregate, filter, rename fields) per client type
- (-) Single point of failure — if the gateway goes down, everything goes down
- (-) Additional network hop — adds latency
- (-) Can become a bottleneck if not scaled appropriately

**Anti-patterns:**
- **Business logic in the gateway:** The gateway should route and enforce policies, not contain domain logic
- **Gateway as monolith:** Over time, the gateway accumulates logic that should be in services

**Reference implementations (conceptual):** Kong, AWS API Gateway, Nginx, Traefik, Envoy.

---

## §12.2: Backend for Frontend (BFF)

**What It Is:** A specialized API layer tailored for each client type. Instead of one general-purpose API for all clients, each frontend (web, mobile, IoT) gets its own backend that serves exactly the data and format it needs.

**Components & Structure:**

```
┌──────────┐     ┌──────────┐
│ Web App   │────▶│ Web BFF   │──┐
└──────────┘     └──────────┘  │     ┌──────────┐
                                ├────▶│ Service A │
┌──────────┐     ┌──────────┐  │     └──────────┘
│ Mobile    │────▶│Mobile BFF│──┤     ┌──────────┐
└──────────┘     └──────────┘  ├────▶│ Service B │
                                │     └──────────┘
┌──────────┐     ┌──────────┐  │     ┌──────────┐
│ IoT       │────▶│ IoT BFF  │──┘    │ Service C │
└──────────┘     └──────────┘        └──────────┘
```

**When to Use:**
- Different clients need different data shapes (web shows full product details, mobile shows a summary)
- Different clients have different performance constraints (mobile needs smaller payloads, fewer round trips)
- Different teams own different client experiences

**When NOT to Use:**
- Single client type — a BFF for one client is just an API
- When the API already serves exactly what each client needs
- Small teams where maintaining multiple BFFs is more burden than benefit

**Trade-offs:**
- (+) Each client gets an optimized API — no over-fetching or under-fetching
- (+) Client-specific concerns (pagination styles, auth flows) don't pollute the general API
- (+) Teams can evolve their BFF independently
- (-) Code duplication across BFFs if not managed with shared libraries
- (-) More services to deploy, monitor, and maintain

**Anti-patterns:**
- **Duplicating business logic in BFFs:** BFFs should aggregate and transform, not implement business rules
- **Shared BFF:** One BFF serving multiple clients — defeats the purpose

---

## §12.3: Service Mesh

**What It Is:** A dedicated infrastructure layer for managing service-to-service communication in microservices. A sidecar proxy is deployed alongside each service, handling networking concerns (discovery, load balancing, encryption, observability, retries, circuit breaking) transparently — the application code doesn't know the mesh exists.

**Components & Structure:**

```
┌──────────────────────────┐     ┌──────────────────────────┐
│ Service A                │     │ Service B                │
│ ┌──────────┐ ┌─────────┐│     │┌─────────┐ ┌──────────┐ │
│ │App Logic │→│ Sidecar  ││─mTLS→││ Sidecar  │→│App Logic │ │
│ └──────────┘ │ Proxy    ││     ││ Proxy    │ └──────────┘ │
│              └─────────┘│     │└─────────┘               │
└──────────────────────────┘     └──────────────────────────┘
                     │                       │
                     ▼                       ▼
              ┌─────────────────────────────────┐
              │     Control Plane                │
              │  (config, policy, certificates)  │
              └─────────────────────────────────┘
```

**Key Capabilities:**
- **mTLS (mutual TLS):** Automatic encryption and mutual authentication between services
- **Traffic Management:** Canary deployments, blue-green routing, traffic splitting
- **Observability:** Distributed tracing, request metrics, access logs — without application code changes
- **Resilience:** Retries, timeouts, circuit breaking at the network level
- **Access Control:** Which service can call which service, enforced at the mesh level

**When to Use:** Medium to large microservices deployments (10+ services) where networking concerns are significant and consistent across all services.

**When NOT to Use:** Fewer than 5 services (operational overhead exceeds benefit). Monolithic or modular monolith architectures. Teams without Kubernetes/container orchestration experience.

**Trade-offs:**
- (+) Networking concerns handled uniformly without application code changes
- (+) Consistent security (mTLS everywhere), observability (tracing everywhere)
- (+) Language/framework agnostic — sidecar proxy works with any language
- (-) Significant operational complexity — another system to manage, debug, and upgrade
- (-) Latency overhead from sidecar proxies (typically 1-3ms per hop)
- (-) Debugging is harder — problems could be in the mesh, the proxy, or the application

**Reference implementations (conceptual):** Istio, Linkerd, Consul Connect.

**Related:** Sidecar Pattern (§11.2), Ambassador Pattern (§11.2).

---

## §12.4: Messaging & Queues

**What It Is:** Decoupling systems through asynchronous message passing. A message producer sends a message to a broker, which stores and delivers it to consumers. This decouples in time (producer and consumer don't need to be online simultaneously) and in knowledge (producer doesn't know which consumers exist).

**Two Models:**

| Model | Description | When to Use | Delivery |
|-------|-------------|-------------|----------|
| **Message Broker** (Queue) | Point-to-point: each message delivered to one consumer | Task distribution, work queues, command dispatching | One consumer per message |
| **Event Streaming** (Log) | Pub/sub: each message delivered to all subscribers, retained in order | Event sourcing, real-time analytics, audit logs, replay | All subscribers get every message |

**Key Concepts:**

| Concept | Message Broker | Event Streaming |
|---------|---------------|-----------------|
| **Persistence** | Message deleted after acknowledgment | Messages retained for a configurable period |
| **Replay** | Not possible — once consumed, gone | Consumers can replay from any point |
| **Ordering** | Per-queue FIFO (usually) | Per-partition ordering guaranteed |
| **Consumer Groups** | Competing Consumers (§11.4) | Consumer groups for parallel processing |
| **Use Case** | "Do this task" | "This happened" |

**Reference implementations (conceptual):** RabbitMQ, Amazon SQS (broker); Apache Kafka, Amazon Kinesis, Redpanda (streaming).

**When to Use:**
- Operations that don't need an immediate response (email sending, report generation)
- Decoupling services that shouldn't depend on each other's availability
- Spreading load from spiky traffic (queue absorbs bursts)
- Audit trails and event logs

**When NOT to Use:**
- Synchronous request-response where the client needs an immediate answer
- Simple applications where direct function calls suffice
- When the team lacks monitoring tools for async systems

**Trade-offs:**
- (+) Temporal decoupling — producer and consumer can be offline at different times
- (+) Load leveling — queues absorb traffic bursts
- (+) Natural scaling point — add consumers to process faster
- (-) Eventual consistency — consumer acts later, not immediately
- (-) Debugging asynchronous flows is harder than synchronous
- (-) At-least-once delivery means consumers must be idempotent (§11.4 Inbox Pattern)

**Anti-patterns:**
- **Async for everything:** Making synchronous operations async "because events" — adds latency and complexity for no benefit
- **Missing dead-letter queue:** Messages that fail processing repeatedly with no fallback — silently lost or infinitely retried
- **No monitoring:** Queues growing without alerts — consumers are down and nobody knows

---

## §12.5: Data Mesh

**What It Is:** An organizational and architectural paradigm where data is treated as a product, owned by domain teams, not centralized in a data warehouse team. Each domain publishes its data as a well-documented, discoverable, and reliable "data product" for other teams to consume.

**Four Pillars:**

| Pillar | Description |
|--------|-------------|
| **Domain Ownership** | Each domain team owns its analytical data as well as its operational data |
| **Data as a Product** | Data is treated with the same rigor as customer-facing products: SLAs, documentation, versioning |
| **Self-Serve Platform** | An internal platform provides tools for teams to publish and consume data products without central team involvement |
| **Federated Governance** | Cross-domain standards for interoperability, security, and quality — without centralized control |

**When to Use:**
- Large organizations with multiple domain teams generating and consuming analytical data
- When the centralized data team is a bottleneck — every new report requires a request to the data team
- When domain teams understand their data better than a central team

**When NOT to Use:**
- Small teams or single-domain organizations
- When data volume is manageable by a single team with a traditional data warehouse
- Organizations without the maturity for federated governance

**Data Mesh vs. Data Warehouse:**

| Aspect | Traditional Data Warehouse | Data Mesh |
|--------|---------------------------|-----------|
| **Ownership** | Centralized data team | Domain teams |
| **Architecture** | ETL → central warehouse | Domain publishes data products |
| **Bottleneck** | Central team prioritizes requests | Each team self-serves |
| **Consistency** | Enforced centrally | Federated governance |
| **Best for** | Small-medium organizations | Large, multi-team organizations |

**Trade-offs:**
- (+) Eliminates central data team as bottleneck
- (+) Domain expertise embedded in data products — higher quality data
- (+) Scales with organizational growth (add teams, add data products)
- (-) Requires organizational maturity and discipline
- (-) Federated governance is harder than centralized governance
- (-) Data discovery across many domain products needs tooling

---

## §12.6: Communication Mechanisms

**What It Is:** A decision framework for choosing the right real-time communication mechanism between client and server.

| Mechanism | Direction | Use Case | Connection | Overhead |
|-----------|-----------|----------|------------|----------|
| **Polling** | Client → Server | Infrequent updates, simple clients | New connection per poll | High (repeated connections) |
| **Long Polling** | Client → Server (held) | Moderate frequency, fallback support | Held connection | Medium |
| **WebSocket** | Bidirectional | Real-time chat, games, collaborative editing | Persistent | Low (full duplex) |
| **Server-Sent Events (SSE)** | Server → Client | Live feeds, notifications, dashboards | Persistent (HTTP/2) | Low (server push only) |
| **Webhook** | Server → Server | Event notifications between services | New connection per event | Lowest (fire-and-forget) |

**Decision Guidance:**

```
Does the client need real-time updates?
├── NO → Standard REST API (polling only if needed)
└── YES →
    Is communication bidirectional?
    ├── YES → WebSocket
    └── NO (server pushes only) →
        Is the client a browser?
        ├── YES → SSE (simpler than WebSocket for server-push)
        └── NO (server-to-server) → Webhook
```

**WebSocket Considerations:**
- Requires connection state management on the server (stateful)
- Load balancing requires sticky sessions or shared state
- Reconnection logic needed on the client (connections drop)
- Horizontal scaling is more complex than stateless HTTP

**SSE Advantages over WebSocket (when server-push-only):**
- Built on standard HTTP — works through all proxies and firewalls
- Automatic reconnection built into the browser API
- Simpler server implementation
- HTTP/2 multiplexing eliminates the old 6-connections-per-domain limitation

---

## §12.7: API Design — REST vs GraphQL vs gRPC

**What It Is:** A comparison of the three dominant API technologies, each with different trade-offs for different use cases.

| Aspect | REST | GraphQL | gRPC |
|--------|------|---------|------|
| **Protocol** | HTTP/1.1+ | HTTP/1.1+ (typically) | HTTP/2 |
| **Data Format** | JSON (typically) | JSON | Protocol Buffers (binary) |
| **Schema** | OpenAPI/Swagger (optional) | SDL (required, strongly typed) | .proto files (required) |
| **Over-fetching** | Common (fixed response shape) | Eliminated (client specifies fields) | Eliminated (typed messages) |
| **Under-fetching** | Common (multiple roundtrips) | Eliminated (nested queries) | Possible with nested messages |
| **Real-time** | SSE, WebSocket (separate) | Subscriptions (built-in) | Bidirectional streaming (built-in) |
| **Browser Support** | Native | Native | Requires grpc-web proxy |
| **Caching** | HTTP caching (excellent) | Complex (POST-based, no HTTP caching) | No HTTP caching |
| **File Upload** | Multipart form | Complex (requires additional handling) | Streaming support |
| **Learning Curve** | Low | Medium | High |
| **Tooling** | Mature, universal | Growing, specialized | Mature for backend-to-backend |

**When to Use:**

| Technology | Ideal For |
|-----------|-----------|
| **REST** | Public APIs, CRUD-heavy services, browser-first applications, simple integrations. The default safe choice. |
| **GraphQL** | Frontend-driven APIs with diverse client needs (mobile vs web), APIs with complex nested relationships, when over/under-fetching is a painful problem. |
| **gRPC** | Service-to-service communication in microservices, high-performance low-latency requirements, polyglot service environments, streaming workloads. |

**Hybrid Approach:** Many architectures use REST for external/public APIs, gRPC for internal service-to-service communication, and GraphQL for frontend-facing aggregation layers. These are not mutually exclusive.

**Anti-patterns:**
- **GraphQL for everything:** Using GraphQL for simple CRUD with one client type — REST is simpler
- **REST for service-to-service:** Using JSON/REST between internal services when gRPC's typing and performance would be better
- **gRPC to browsers:** Requiring grpc-web proxy for browser clients when REST/GraphQL would be direct

---

## §12.8: Platform Engineering & Internal Developer Platforms (IDP)

**What It Is:** The practice of building an internal platform that enables development teams to self-serve infrastructure, tooling, and deployment capabilities. The platform team operates as a product team, treating other developers as their customers.

**Key Concepts:**

- **Golden Paths:** Pre-configured, opinionated paths for common tasks (creating a new service, setting up CI/CD, deploying to production). The right thing is the easy thing.
- **Self-Service:** Developers provision resources, deploy services, and observe systems without filing tickets or waiting for an ops team.
- **Platform as Product:** The platform has a backlog, user research (developer surveys), SLOs, and iterates based on customer (developer) feedback.

**Components of an IDP:**

| Component | Purpose | Examples (conceptual) |
|-----------|---------|----------------------|
| **Service Catalog** | Registry of all services, ownership, documentation | Backstage, Port |
| **CI/CD** | Automated build, test, deploy pipelines | GitHub Actions, GitLab CI, Jenkins |
| **Infrastructure as Code** | Provision infrastructure through code | Terraform, Pulumi, CDK |
| **Observability** | Metrics, logs, traces in one place | Grafana, Datadog, New Relic |
| **Developer Portal** | Entry point for documentation, APIs, onboarding | Backstage |

**When to Use:**
- Organizations with 5+ development teams where infrastructure provisioning is a repeated task
- When "time to first deploy" for new services exceeds 1 week
- When developers spend significant time on infrastructure instead of features

**When NOT to Use:**
- Small teams (1-3) where everyone understands the infrastructure
- When cloud-native managed services already provide sufficient self-service
- Organizations where platform investment competes with critical product features

**Trade-offs:**
- (+) Faster developer onboarding and productivity
- (+) Consistent infrastructure across teams (security, observability, deployment)
- (+) Reduced operational toil — developers focus on product code
- (-) Platform team is a significant investment (typically 2-5 engineers)
- (-) Platform must evolve or it becomes a constraint rather than an enabler
- (-) Risk of becoming an ivory tower that builds tooling nobody uses

**Relevance to PRAXIS:** PRAXIS itself is a form of IDP for AI-driven development — it provides Golden Paths (workflows), a Service Catalog (agents), and self-service tooling (commands) for consistent, governed software delivery.
