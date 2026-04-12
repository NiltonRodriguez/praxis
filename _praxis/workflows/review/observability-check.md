# Workflow: Observability Check

**Phase**: Architect (Phase 4) / Build (Phase 7) / Review (Phase 9)
**Agent**: Any agent needing observability skills (Architect, Backend Developer, Frontend Developer, Code Reviewer)
**Command**: `/review:observability {scope}`

## Purpose
Evaluate the observability posture of a codebase or architecture — verifying that metrics, logs, and traces are properly implemented following the three-pillar model, and producing actionable findings to improve system visibility.

## Input
- Source code files specified in `{scope}` (file paths, directory, or "all")
- `_praxis-output/architecture/architecture.md` (for NFR strategies and system topology)
- `_praxis/guidelines/observability-guidelines.md` (JIT — three-pillar reference)
- `_praxis/guidelines/agentic-architecture.md` §13.11 (if agentic components detected)
- `config.yaml → observability_enforcement` (determines finding severity)

## Output
- `_praxis-output/reviews/observability-review-{YYYY-MM-DD}.md`

## Steps

### 1. Detect Existing Observability

Before recommending additions, discover what the project already has:

| Check | How to detect | What it indicates |
|-------|--------------|-------------------|
| OpenTelemetry SDK | Import/dependency scan for `@opentelemetry/*` or `opentelemetry-*` | Standard instrumentation present |
| Logging framework | Import scan for `winston`, `pino`, `logging`, `structlog`, `loguru` | Structured logging likely |
| Metrics library | Import scan for `prom-client`, `prometheus_client`, `micrometer` | Metrics collection present |
| Tracing | Import scan for tracing SDKs, `traceparent` header handling | Distributed tracing active |
| Monitoring config | Files: `docker-compose.yml` (Prometheus/Grafana), `otel-collector-config.yaml` | Infrastructure present |
| LLM observability | Import scan for `langsmith`, `langfuse`, `arize`, `helicone` | AI-specific monitoring present |

**Key rule**: If the project already has telemetry infrastructure, the framework should **enhance** it (enforce mode). If it doesn't, the framework should **recommend** it (advise mode).

### 2. Evaluate Metrics Coverage

Using `@_praxis/guidelines/observability-guidelines.md` §15.2:

#### Backend Metrics Check

| Metric | Present? | Implementation quality |
|--------|----------|----------------------|
| Request rate (counter) | YES/NO | Per-endpoint or global? |
| Error rate (counter by status code) | YES/NO | Differentiated by error type? |
| Latency (histogram with P50/P95/P99) | YES/NO | Meaningful buckets? |
| Saturation (connection pools, memory) | YES/NO | With alerting thresholds? |
| Business metrics (domain-specific counters) | YES/NO | Key operations instrumented? |

#### Frontend Metrics Check (if frontend exists)

| Metric | Present? | Implementation quality |
|--------|----------|----------------------|
| Core Web Vitals (LCP, INP, CLS) | YES/NO | Reported to backend? |
| JS error tracking | YES/NO | With stack traces? |
| API call latency | YES/NO | Per-endpoint? |

#### Agentic Metrics Check (if AI/LLM features exist)

| Metric | Present? | Implementation quality |
|--------|----------|----------------------|
| Token usage (counter by model/feature) | YES/NO | With cost calculation? |
| LLM latency (histogram) | YES/NO | Per-model? |
| Agent task success rate | YES/NO | By task type? |
| Eval scores trending | YES/NO | Regression detection? |

### 3. Evaluate Logging Quality

Using `@_praxis/guidelines/observability-guidelines.md` §15.3:

| Check | Criteria | Finding if missing |
|-------|----------|-------------------|
| **Structured format** | JSON key-value, not free-text `print()` | Medium: "Logs are unstructured — use JSON format for machine parseability" |
| **Log levels** | Correct use of ERROR, WARN, INFO, DEBUG | Medium: "Log levels inconsistent — ERROR for failures, INFO for operations" |
| **Correlation ID** | Present in all log entries, propagated across services | High (if distributed): "No correlation ID — cross-service debugging impossible" |
| **No PII/secrets** | No emails, passwords, tokens, SSNs in logs | High: "PII in logs — security violation (OWASP A09)" |
| **Request context** | Timestamp, service name, operation, duration | Medium: "Insufficient log context — add service + operation + duration" |
| **Error context** | Stack traces, request details, user action | Medium: "Error logs missing context — add request details for debugging" |
| **Retention policy** | Defined and documented | Low: "No retention policy — define per log type (§15.3)" |

### 4. Evaluate Tracing Coverage

Using `@_praxis/guidelines/observability-guidelines.md` §15.4:

| Check | Criteria | Finding if missing |
|-------|----------|-------------------|
| **Context propagation** | W3C `traceparent` header in HTTP calls | High (if distributed): "No trace context propagation" |
| **Span coverage** | Spans for: HTTP handlers, DB queries, external calls | Medium: "Missing spans for {layer}" |
| **Span attributes** | Service name, operation, status, duration | Medium: "Spans lack meaningful attributes" |
| **Sampling strategy** | Defined for production (not always-on) | Low: "No sampling strategy — consider tail-based sampling" |
| **Error spans** | Failed operations marked with error=true and error.message | Medium: "Errors not reflected in traces" |

### 5. Assess Green by Design Alignment

Using `@_praxis/guidelines/observability-guidelines.md` §15.9:

| Check | Issue | Recommendation |
|-------|-------|---------------|
| Over-instrumentation | Tracing every request in high-traffic service | Use probabilistic or tail-based sampling |
| Debug logs in production | HIGH volume debug logging in production config | Restrict to ERROR/WARN/INFO in production |
| Unbatched telemetry | Individual metric/log sends per event | Batch submissions (every 5-15 seconds) |
| No retention policy | All logs stored indefinitely | Define retention by type (§15.3) |
| Heavy SDK initialization | Telemetry SDK loaded at application start blocking startup | Lazy-initialize after first request |

### 6. Generate Report

Write findings to `_praxis-output/reviews/observability-review-{date}.md`:

```markdown
# Observability Review — {scope} — {date}

## Project Observability Posture
| Pillar | Status | Coverage |
|--------|--------|----------|
| Metrics | {Present/Absent/Partial} | {detail} |
| Logs | {Present/Absent/Partial} | {detail} |
| Traces | {Present/Absent/Partial/N/A} | {detail} |

## Enforcement Mode: {enforce/advise/off}

## Findings ({total})
### High Severity ({count})
...
### Medium Severity ({count})
...
### Low Severity ({count})
...

## Recommendations
| # | Recommendation | Pillar | Effort | Impact |
|---|---------------|--------|--------|--------|
| 1 | ... | Metrics/Logs/Traces | XS-XL | High/Medium/Low |

## Green by Design Alignment
{Efficiency concerns with current observability implementation}

## Summary
- Observability maturity: {None/Basic/Intermediate/Advanced}
- Key gaps: {list}
- Recommended next step: {single most impactful action}
```

## Quality Criteria
- All three pillars evaluated (metrics, logs, traces)
- Backend, frontend, and agentic focus applied as relevant
- PII/secrets in logs flagged as High regardless of enforcement mode
- Findings follow `observability_enforcement` setting for severity
- Green by Design alignment checked — no over-instrumentation recommendations
- Existing infrastructure detected and leveraged, not replaced
