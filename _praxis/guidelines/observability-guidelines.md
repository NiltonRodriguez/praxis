# Observability Guidelines

> Three-pillar observability reference for backend, frontend, and agentic systems.
> Referenced by: Architect, Backend Developer, Frontend Developer, Code Reviewer agents (JIT-loaded via Knowledge Base router).
> Enforcement: Configurable via `config.yaml → observability_enforcement`. Advisory for brownfield; enforce for projects with existing telemetry infrastructure.
> Complementary: `_praxis/guidelines/agentic-architecture.md` §13.11 (LLMOps & Observability) for AI-specific monitoring.

---

## §15.1: Three Pillars of Observability

### What is observability?

Observability is the ability to understand a system's internal state from its external outputs. It answers: "What is happening, where, why, and how do I fix it?"

### What are the three pillars?

| Pillar | What it captures | Primary question answered | Unit of data |
|--------|-----------------|--------------------------|-------------|
| **Metrics** | Numerical measurements over time | "How is the system performing?" | Counter, gauge, histogram |
| **Logs** | Discrete events with structured context | "What happened at this moment?" | Log entry (structured JSON) |
| **Traces** | Request flow across service boundaries | "How does a request propagate through the system?" | Span within a trace |

### Why do all three matter?

| Scenario | Metrics alone | + Logs | + Traces |
|----------|--------------|--------|----------|
| "API is slow" | Shows P95 latency spike ✅ | Shows specific error messages ✅ | Shows which downstream service caused delay ✅ |
| "Error rate increased" | Shows error count ✅ | Shows error details and stack traces ✅ | Shows which request path fails ✅ |
| "Database overloaded" | Shows connection pool saturation ✅ | Shows specific slow queries ✅ | Shows which upstream requests trigger the queries ✅ |

### What are the trade-offs?

| Pillar | Cost profile | Storage impact | When to prioritize |
|--------|-------------|----------------|-------------------|
| **Metrics** | Low — numeric aggregates are cheap | Minimal — counters and histograms are compact | Always — foundation of alerting |
| **Logs** | Medium — volume scales with traffic | High — full-text storage at scale | When debugging specific events |
| **Traces** | High — per-request context propagation | Medium — sampling reduces volume | When understanding request flow across services |

### Where should each pillar be applied?

| System type | Metrics focus | Logs focus | Traces focus |
|------------|---------------|------------|-------------|
| **Monolith** | Response time, error rate, throughput | Application errors, business events | Request lifecycle within the app |
| **Microservices** | Per-service latency, inter-service error rate | Per-service errors with correlation IDs | Cross-service request propagation |
| **Frontend** | Core Web Vitals, JS errors, API latency | User interaction events, navigation errors | Frontend-to-backend request correlation |
| **Agentic / AI** | Token cost, LLM latency, eval scores | Agent reasoning steps, tool calls, decisions | Agent-to-tool-to-LLM execution chain |

---

## §15.2: Metrics

### What types of metrics exist?

| Metric type | What it measures | When to use | Example |
|------------|-----------------|-------------|---------|
| **Counter** | Cumulative count that only increases | Events that happen (requests, errors, retries) | `http_requests_total` |
| **Gauge** | Point-in-time value that goes up and down | Current state (queue depth, active connections, memory) | `active_connections` |
| **Histogram** | Distribution of values in buckets | Latency, response sizes, batch processing times | `http_request_duration_seconds` |
| **Summary** | Pre-calculated percentiles (P50, P95, P99) | When you need specific percentiles without bucket configuration | `request_latency_p99` |

### What metrics should every system collect?

#### Backend Metrics (RED Method)

| Category | Metric | What it answers | Alerting threshold |
|----------|--------|----------------|-------------------|
| **Rate** | `http_requests_per_second` | "How much traffic?" | Anomaly detection: ±2σ from baseline |
| **Errors** | `http_errors_total` by status code | "How many failures?" | >1% of total requests |
| **Duration** | `http_request_duration_seconds` (P50, P95, P99) | "How fast?" | P95 > SLA target |
| **Saturation** | `db_connection_pool_usage` | "How full?" | >80% pool utilization |
| **Saturation** | `memory_usage_bytes` | "How much memory?" | >85% of allocated |

#### Frontend Metrics (Core Web Vitals + Custom)

| Category | Metric | What it answers | Target |
|----------|--------|----------------|--------|
| **LCP** | Largest Contentful Paint | "How fast does the page appear loaded?" | <2.5s |
| **INP** | Interaction to Next Paint | "How responsive are interactions?" | <200ms |
| **CLS** | Cumulative Layout Shift | "How stable is the visual layout?" | <0.1 |
| **TTFB** | Time to First Byte | "How fast does the server respond?" | <800ms |
| **JS errors** | `frontend_js_errors_total` | "How many client-side errors?" | <0.1% of sessions |
| **API latency** | `frontend_api_call_duration_ms` | "How fast are API calls from the client?" | P95 < 2s |

#### Agentic / AI Metrics

| Category | Metric | What it answers | Why it matters |
|----------|--------|----------------|----------------|
| **Cost** | `llm_tokens_total` by model, feature | "How much are we spending?" | Budget control per feature |
| **Latency** | `llm_call_duration_seconds` | "How fast is the LLM?" | User experience |
| **Quality** | `agent_eval_score` | "How good are agent outputs?" | Regression detection |
| **Reliability** | `llm_error_rate` | "How often do LLM calls fail?" | Availability monitoring |
| **Throughput** | `agent_tasks_completed_total` | "How many tasks succeed?" | Capacity planning |

### How to implement metrics?

| Approach | When | Example |
|----------|------|---------|
| **OpenTelemetry SDK** | Preferred standard — vendor-neutral | `meter.create_counter("http.requests")` |
| **Framework middleware** | Automatic instrumentation for HTTP/gRPC | Express middleware, FastAPI middleware |
| **Custom business metrics** | Domain-specific events | `orders_placed_total`, `payments_failed_total` |
| **Infrastructure metrics** | Host/container level | Prometheus node_exporter, cAdvisor |

### How to name metrics?

Follow the OpenTelemetry naming conventions:

```
{namespace}.{noun}.{unit}

Examples:
  http.server.request.duration        (seconds)
  http.server.request.body.size       (bytes)
  db.client.connections.usage         (count)
  messaging.consumer.duration         (seconds)
```

**Rules**: snake_case, dot-separated namespaces, unit as suffix, no verbs in metric names.

---

## §15.3: Logs

### What makes a good log?

| Quality | What it means | Why it matters |
|---------|--------------|---------------|
| **Structured** | JSON key-value format, not free-text | Machine-parseable, searchable, aggregatable |
| **Contextual** | Includes correlation ID, user ID (hashed), operation name | Connects logs to requests, traces, and users |
| **Leveled** | Uses correct severity level | Enables filtering and alerting by importance |
| **Safe** | No PII, credentials, tokens, or sensitive data | Security compliance (OWASP A09: Logging Failures) |
| **Actionable** | Contains enough information to diagnose without additional lookups | Reduces mean time to resolution (MTTR) |

### What log levels should be used?

| Level | When to use | Examples | Volume expectation |
|-------|-------------|---------|-------------------|
| **ERROR** | Operation failed, requires attention | Unhandled exception, external service unavailable, data corruption | Low — each is an incident |
| **WARN** | Degraded but operational, may become error | Retry succeeded, cache miss fallback, approaching rate limit | Low-medium |
| **INFO** | Significant business events | Request completed, order placed, user authenticated, deployment started | Medium — key operations |
| **DEBUG** | Detailed diagnostic information | Function entry/exit, variable values, query parameters | High — development only |

### What should every log entry contain?

```json
{
  "timestamp": "2026-04-12T10:30:00.123Z",
  "level": "INFO",
  "message": "Order placed successfully",
  "service": "order-service",
  "trace_id": "abc123def456",
  "span_id": "789ghi",
  "correlation_id": "req-001",
  "operation": "placeOrder",
  "user_id_hash": "sha256:a1b2c3...",
  "duration_ms": 142,
  "metadata": {
    "order_id": "ORD-2024-001",
    "item_count": 3,
    "total_amount_cents": 4999
  }
}
```

### What are the three-focus logging approaches?

#### Backend Logging

| What to log | Where | Why |
|------------|-------|-----|
| Request start/end with duration | Middleware/interceptor | Performance monitoring |
| Business events (created, updated, deleted) | Service layer | Audit and debugging |
| External service calls with latency | HTTP client wrapper | Dependency monitoring |
| Database query performance (slow queries) | Repository/ORM layer | Performance tuning |
| Authentication events (login, logout, failures) | Auth middleware | Security monitoring |
| Error details with stack trace | Global error handler | Incident response |

#### Frontend Logging

| What to log | Where | Why |
|------------|-------|-----|
| Page navigation events | Router/navigation hook | User flow analysis |
| API call failures with status codes | HTTP client interceptor | Error monitoring |
| JavaScript errors (caught and uncaught) | Global error boundary | Reliability tracking |
| Core Web Vital measurements | Performance observer | UX quality monitoring |
| User interaction events (clicks, form submissions) | Event handlers (sampled) | Behavior analysis |

#### Agentic / AI Logging

| What to log | Where | Why |
|------------|-------|-----|
| Agent reasoning steps (chain of thought summary) | Agent executor | Debugging and evaluation |
| Tool calls with inputs/outputs | Tool execution wrapper | Behavior verification |
| LLM request/response (sanitized — no user PII) | LLM client wrapper | Cost and quality analysis |
| Decision points and selected actions | Agent decision loop | Audit trail |
| Guardrail triggers (content filtering, safety) | Safety middleware | Compliance monitoring |
| Token usage per call | LLM client wrapper | Cost tracking |

### How to handle log retention?

| Log type | Retention | Rationale |
|----------|----------|-----------|
| **Error/Warn** | 90 days minimum | Incident investigation window |
| **Info** | 30 days | Operational visibility |
| **Debug** | 7 days (production) | Short-term diagnostics only |
| **Security events** | 1 year minimum | Compliance requirements |
| **Audit logs** | Per regulatory requirement | Legal obligation |

---

## §15.4: Traces

### What is a trace?

A trace represents the full journey of a request through the system — from the initial user action to the final response. A trace consists of **spans**, where each span represents a unit of work.

### What is a span?

```
Trace: user-action-to-response
├── Span: HTTP GET /api/orders (frontend → backend)
│   ├── Span: authenticate (auth middleware)
│   ├── Span: getOrders (order service)
│   │   ├── Span: db.query (database access)
│   │   └── Span: cache.get (cache lookup)
│   └── Span: serialize (response formatting)
```

### When should tracing be used?

| Context | Value of tracing | Recommendation |
|---------|-----------------|----------------|
| **Single service/monolith** | Low — request is local | Optional; logs + metrics sufficient |
| **2-3 services** | Medium — some cross-service calls | Recommended for cross-service calls |
| **Microservices (4+)** | High — complex request paths | Essential for debugging and performance |
| **Agentic systems** | High — multi-step, multi-tool chains | Essential for understanding agent behavior |

### What should spans capture?

| Span attribute | What it provides | Example |
|---------------|-----------------|---------|
| `service.name` | Which service processed this step | `"order-service"` |
| `operation.name` | What operation was performed | `"getOrders"` |
| `http.method` + `http.route` | The API endpoint | `"GET /api/orders"` |
| `http.status_code` | Result status | `200`, `500` |
| `duration` | How long this step took | `142ms` |
| `error` (boolean) | Whether this step failed | `true` / `false` |
| `error.message` | Error description (if failed) | `"Connection timeout"` |
| `db.system` + `db.statement` | Database operation (sanitized) | `"postgresql"`, `"SELECT ... FROM orders"` |

### How to implement context propagation?

| Pattern | Mechanism | Standard header |
|---------|-----------|-----------------|
| **HTTP** | Inject trace context in request headers | `traceparent: 00-{trace_id}-{span_id}-{flags}` (W3C) |
| **Message queues** | Embed trace context in message metadata | Message attribute: `traceparent` |
| **Frontend → Backend** | Browser sends trace context with API calls | Same W3C `traceparent` header |
| **Agent → Tool** | Pass trace context to tool execution | Custom metadata field or environment variable |

### What sampling strategies exist?

| Strategy | How it works | When to use | Trade-off |
|----------|-------------|-------------|-----------|
| **Always-on** | Trace every request | Development, low-traffic | Full visibility / high cost |
| **Probabilistic** | Trace N% of requests | Medium traffic | Balanced cost / may miss rare errors |
| **Rate-limited** | Trace up to N requests/second | High traffic | Controlled cost / gaps in peak traffic |
| **Tail-based** | Decide after request completes (trace errors, slow requests) | Production | Best signal / requires buffering infrastructure |

---

## §15.5: Backend Observability Patterns

### What does a well-instrumented backend look like?

```
┌──────────────────────────────────────────────────────────────┐
│  ENTRY LAYER (Router/Controller)                              │
│  ├── Middleware: request metrics (counter, histogram)         │
│  ├── Middleware: trace context extraction/creation            │
│  ├── Middleware: structured request logging (INFO)            │
│  └── Middleware: correlation ID assignment                    │
├──────────────────────────────────────────────────────────────┤
│  SERVICE LAYER                                                │
│  ├── Business event logging (INFO)                           │
│  ├── Custom business metrics (counters, gauges)              │
│  └── Error logging with context (ERROR)                      │
├──────────────────────────────────────────────────────────────┤
│  REPOSITORY/DATA ACCESS LAYER                                │
│  ├── Query duration spans                                    │
│  ├── Slow query logging (WARN: >100ms)                       │
│  └── Connection pool metrics (gauge)                         │
├──────────────────────────────────────────────────────────────┤
│  EXTERNAL SERVICE CALLS                                       │
│  ├── Outbound call spans with trace propagation              │
│  ├── Latency histograms per dependency                       │
│  └── Circuit breaker state metrics (gauge)                   │
└──────────────────────────────────────────────────────────────┘
```

### How to implement the Correlation ID pattern?

| Step | Action | Where |
|------|--------|-------|
| 1 | Extract `X-Correlation-ID` from incoming request headers (or generate UUID if missing) | Entry middleware |
| 2 | Store in request-scoped context (e.g., `asyncio.TaskGroup` context, `cls` thread-local, `AsyncLocalStorage`) | Entry middleware |
| 3 | Include in all log entries automatically | Logger configuration |
| 4 | Propagate to outbound service calls | HTTP client interceptor |
| 5 | Return in response headers | Exit middleware |

---

## §15.6: Frontend Observability Patterns

### What does a well-instrumented frontend look like?

```
┌──────────────────────────────────────────────────────────────┐
│  PERFORMANCE OBSERVER                                         │
│  ├── Core Web Vitals (LCP, INP, CLS)                        │
│  ├── Navigation timing                                       │
│  └── Resource loading (bundle sizes, lazy chunks)            │
├──────────────────────────────────────────────────────────────┤
│  ERROR BOUNDARY (React/Vue error boundary, global handler)   │
│  ├── Unhandled JS errors with stack traces                   │
│  ├── Promise rejection handling                              │
│  └── Component-level error isolation                         │
├──────────────────────────────────────────────────────────────┤
│  API CLIENT INTERCEPTOR                                       │
│  ├── Request/response logging with latency                   │
│  ├── Trace context injection (W3C traceparent)               │
│  └── Error status code tracking                              │
├──────────────────────────────────────────────────────────────┤
│  USER INTERACTION TRACKING (sampled)                          │
│  ├── Navigation events (page transitions)                    │
│  ├── Form submission outcomes                                │
│  └── Feature usage counters                                  │
└──────────────────────────────────────────────────────────────┘
```

### What are the trade-offs of frontend observability?

| Concern | Risk | Mitigation |
|---------|------|-----------|
| **Bundle size** | Telemetry SDK increases JS bundle | Use lightweight SDKs; lazy-load telemetry after initial paint |
| **Performance** | Instrumentation adds overhead | Sample non-critical events; batch beacon calls |
| **Privacy** | User behavior tracking has legal implications | No PII in telemetry; comply with GDPR/CCPA; anonymize user IDs |
| **Noise** | High-volume client errors from bots/extensions | Filter known bot user agents; deduplicate by fingerprint |

---

## §15.7: Agentic Observability Patterns

### What does a well-instrumented agentic system look like?

```
┌──────────────────────────────────────────────────────────────┐
│  AGENT ORCHESTRATOR                                           │
│  ├── Task start/end spans with agent identity                │
│  ├── Goal tracking metrics (tasks completed, failed, retried)│
│  └── Cost accumulation (tokens consumed per task)            │
├──────────────────────────────────────────────────────────────┤
│  LLM CLIENT                                                  │
│  ├── Request/response spans (model, tokens, latency)         │
│  ├── Prompt template versioning in span metadata             │
│  └── Guardrail trigger events (safety, content filtering)    │
├──────────────────────────────────────────────────────────────┤
│  TOOL EXECUTION                                               │
│  ├── Tool call spans (name, args sanitized, result summary)  │
│  ├── Tool error handling with retry metrics                  │
│  └── External dependency tracing (API, DB via tools)         │
├──────────────────────────────────────────────────────────────┤
│  EVAL & QUALITY                                               │
│  ├── Output quality scores (automated evals)                 │
│  ├── Regression detection (score trending over time)         │
│  └── User feedback metrics (thumbs up/down, corrections)     │
└──────────────────────────────────────────────────────────────┘
```

### What tools support agentic observability?

| Tool | Focus | Integration approach |
|------|-------|---------------------|
| **OpenTelemetry** | Standard traces + metrics | SDK integration |
| **LangSmith** | LLM chain debugging and evaluation | LangChain integration |
| **Langfuse** | Open-source LLM observability | API or SDK |
| **Arize Phoenix** | LLM trace visualization and evaluation | OpenTelemetry-compatible |
| **Helicone** | LLM cost and latency monitoring | Proxy or SDK |

---

## §15.8: Implementation Decision Guide

### When should a project adopt observability?

| Project stage | Metrics | Logs | Traces | Rationale |
|--------------|---------|------|--------|-----------|
| **Prototype / MVP** | Basic (request count, error rate) | Structured (INFO + ERROR) | No | Low overhead; enough for debugging |
| **Early production** | RED metrics + business metrics | Full structured logging | Optional (single service) | Alerting foundation |
| **Growth** | Full instrumentation | Full + retention policies | Yes (2+ services) | Cross-service debugging essential |
| **Enterprise** | Full + SLO-based alerting | Full + compliance retention | Yes + tail-based sampling | Reliability engineering practices |

### How does observability enforcement work?

Similar to Green by Design, observability has a configurable enforcement mode:

```yaml
# config.yaml
observability_enforcement: advise  # or: enforce
```

| Mode | Behavior | When to use |
|------|----------|-------------|
| **enforce** | Observability findings are High severity (blocking). Code Reviewer flags missing instrumentation. Architect readiness scores observability with full weight. | Projects with existing telemetry infrastructure (OpenTelemetry, Datadog, etc.) or greenfield projects where observability is a stated requirement. |
| **advise** | Observability findings are Medium severity (advisory). Code Reviewer reports but does not block. Architect readiness treats observability as weighted but not gating. | Brownfield projects without telemetry infrastructure, or projects where observability decisions are pending team/infrastructure approval. |
| **off** | Observability checks are skipped entirely. No findings generated. | Projects where observability is explicitly out of scope (prototypes, POCs, internal tools). |

### What questions should the Architect ask about observability?

| Question | If yes | If no |
|----------|--------|-------|
| Does the project have existing telemetry infrastructure? | `enforce` — integrate fully | `advise` — recommend infrastructure |
| Are there SLAs/SLOs defined in the NFRs? | Mandatory metrics + alerting | Advisory metrics only |
| Is the system distributed (2+ services)? | Tracing is essential | Tracing is optional |
| Does the project include AI/LLM features? | Agentic observability required | Standard backend/frontend only |
| Are there regulatory compliance requirements? | Audit-grade logging with retention | Standard logging |

---

## §15.9: Observability and Green by Design Alignment

Observability itself consumes resources. Applying Green by Design principles:

| Green Principle | Observability Application |
|----------------|--------------------------|
| **JIT loading** | Don't instrument everything — instrument what matters based on risk and SLOs |
| **Batch limits** | Batch log and metric submissions — don't fire-and-forget per event |
| **Sampling** | Use probabilistic or tail-based sampling for traces instead of tracing every request |
| **Retention policies** | Expire old data — don't store debug logs for 1 year |
| **Lazy initialization** | Initialize telemetry SDKs lazily — don't load until first use |
| **Right-sizing** | Match instrumentation depth to project tier — Tier 0 needs almost nothing |

### Observability by Tier

| Tier | Metrics | Logs | Traces | Reasoning |
|------|---------|------|--------|-----------|
| **Tier 0** | None | Console output | None | Quick fix — no observability overhead |
| **Tier 1** | Basic (if tests include perf assertion) | Structured (if project uses logging) | None | Small scope — instrument if project already has it |
| **Tier 2** | Backend RED metrics | Full structured logging | Optional (if multi-service) | Architecture phase should define observability strategy |
| **Tier 3** | Full (backend + frontend) | Full with retention | Yes (if distributed) | Full pipeline — observability is part of NFR strategies |
| **Tier 4** | Full + SLO-based alerting | Full + compliance retention | Yes + sampling strategy | Enterprise — observability is mandatory infrastructure |

---

## §15.10: OpenTelemetry Quick Reference

OpenTelemetry (OTel) is the vendor-neutral standard for observability instrumentation.

### What are the key components?

| Component | Purpose | When to use |
|-----------|---------|-------------|
| **SDK** | Generates telemetry data (metrics, logs, traces) | Application code |
| **API** | Stable interface for instrumentation | Always use API; swap SDK implementations |
| **Collector** | Receives, processes, exports telemetry | Between app and backend (Prometheus, Jaeger, etc.) |
| **Exporters** | Send data to specific backends | Configure per deployment |

### How to structure OTel integration?

```
Application Code
  └── OTel API (instrument)
       └── OTel SDK (process)
            └── OTel Collector (optional pipeline)
                 ├── → Prometheus (metrics)
                 ├── → Jaeger/Tempo (traces)
                 └── → Loki/Elasticsearch (logs)
```

**Key rule**: Instrument with the **OTel API**, not vendor-specific SDKs. This keeps the application vendor-neutral — swap backends without code changes.
