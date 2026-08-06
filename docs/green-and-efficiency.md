# Efficiency and Sustainability

> **Read this first.** Nothing on this page is measured. PRAXIS tracks stories, coverage,
> findings and gate outcomes — it records no tokens, no cost, no duration and no retry counts.
> Every efficiency property described below is a structural argument about the design, not a
> number obtained from running it.
>
> Structural prevention is a legitimate position, and it is the one this framework takes. But a
> framework that claims efficiency while measuring nothing is asking to be taken on faith, which
> is exactly what its own governance layer lists as an anti-pattern. The cost ledger in
> [`design/deterministic-engine.md`](design/deterministic-engine.md) is what turns this page from
> an argument into evidence, and until it ships this caveat stands at the top of the page.

---

## The position

Computational waste is cheaper to prevent at design time than to detect at runtime. So the
mechanisms below constrain what an agent can generate and how much context it must load, rather
than measuring waste after the fact.

The consequence is honest to state: prevention is unfalsifiable without measurement. Both halves
belong in the same document.

---

## Mechanisms that exist

Each of these is verifiable by reading the file named.

| Mechanism | Prevents | Where |
|-----------|----------|-------|
| **Batch limits (≤500 lines / invocation)** | Runaway generation cycles | `../_praxis/config.yaml` → `batch_limits` |
| **Split warning at 250 lines** | Changesets too large to review | same |
| **Story scoping (≤3 endpoints or ≤5 components)** | Stories that cannot land in one cycle | same |
| **JIT knowledge loading** | Loading a 5,800-line catalogue to answer one question | `../_praxis/guidelines/knowledge-base.md` |
| **Artifact chain** | Re-loading full project history every phase | [`architecture.md`](architecture.md) |
| **Phase skipping by tier** | Running Discover for a typo fix — L0 skips seven of ten phases | `../_praxis/config.yaml` → `phase_skip_rules` |
| **Zero-model audit path** | Spending tokens to record an event | `.gemini/scripts/audit-canvas.{sh,ps1}` |
| **Context compression threshold** | Unbounded context growth in long sessions | `.gemini/settings.json` → `model.compressionThreshold` |
| **Cyclomatic complexity ≤10** | Branch-heavy code that is expensive to test and run | Pre-commit gates, Code Reviewer |

**Which of these are actually enforced.** JIT loading, the artifact chain, phase skipping, the
zero-model audit path and the compression threshold are structural — they hold because of how
the files are wired, not because an agent is asked to comply. The batch limits are advisory
text: the reason code `BATCH_LIMIT_EXCEEDED` exists in the verdict schema and **nothing computes
it**. Complexity is real only if the project wires up pre-commit.

---

## Determinism as the principal green mechanism

This is the direction the framework is taking, and it is stated here rather than in a roadmap
because it is a design principle, not a feature.

**Every decision moved from the model into code saves twice.** Once for the tokens not spent
making the decision. And again — usually the larger saving — for the agentic loop not re-run
because the model produced a different answer than it did last time. Inconsistency is expensive
in a way that is easy to miss: a gate that judges the same artifacts differently on two runs
sends the whole cycle around again.

So the question "where can this be deterministic?" is an efficiency question before it is a
correctness question, and the answer is: anywhere the input is already machine-readable.

Today only ten scripts are model-free. Routing — described in the current documentation as a
deterministic lookup — is a model reading a Markdown table. Gate verdicts are computed by
judgement rather than from tool exit codes and coverage output. Both are mechanical operations
being performed by the most expensive available means.

The candidates and the design are in
[`design/deterministic-engine.md`](design/deterministic-engine.md).

---

## Efficiency review dimension

The Code Reviewer audits an Efficiency and Resource dimension, active in Phases 7 and 9. Unlike
the mechanisms above, this one is about the code being produced rather than the framework
producing it.

| Check | Red flag | Fix |
|-------|----------|-----|
| Unbounded queries | `SELECT *` with no `LIMIT` or pagination | Paginate or bound the result set |
| Missing caches | Repeated identical reads | Define a caching strategy — in-memory, CDN, HTTP headers |
| Polling vs events | `while True: poll_api()` | Webhooks, server-sent events, or pub/sub |
| Algorithmic complexity | O(n²) or worse on user-scaled data | Indexed lookups, parallelism, or an accepted and documented trade-off |
| Async omission | Blocking I/O where background work would do | Move to an async queue or background job |
| Idle resources | Connections, threads or containers held open | Release on completion; allocate on demand |

### Enforcement mode

```yaml
# ../_praxis/config.yaml
# enforce: findings are High severity (blocking) — greenfield / early projects
# advise:  findings are Medium severity (advisory) — mature / brownfield projects
green_enforcement: enforce
```

### Definition of Done — green criteria

| Level | Requirement |
|-------|-------------|
| L0 | No unbounded queries — all data access paginated or bounded. Full test suite passes. |
| L1 | The above, plus efficient patterns (no polling where events exist; caching where reads repeat). Full test suite passes. |
| L2+ | The above, plus all six criteria: pagination, caching strategy, no polling, no O(n²+), async preference, no idle resources. Full test suite passes. |

---

## Refactoring — the other half of code health

Prevention handles new code. Refactoring handles code that already exists. Together:
prevention → detection → cure.

Refactoring is advisory by default (`refactoring_mode: advise`): the framework detects smells and
maps them to techniques, but the decision to refactor stays with the human. It follows the
Refactoring Guru catalogue.

**Smells**, in five categories: Bloaters (Long Method, Large Class, Long Parameter List,
Primitive Obsession) · OO Abusers (Switch Statements, Parallel Inheritance) · Change Preventers
(Divergent Change, Shotgun Surgery) · Dispensables (Dead Code, Duplicate Code, Speculative
Generality) · Couplers (Feature Envy, Inappropriate Intimacy).

**Techniques**, in six groups: Composing Methods · Moving Features · Simplifying Conditionals ·
Simplifying Method Calls · Dealing with Generalization · plus a safety checklist.

```
/refactor:analyze {scope}   → detect smells, map techniques, assess blast radius
/refactor:plan {scope}      → ordered plan with safety steps
```

Note the interaction with SPDD: a refactor that touches a file mapped in canvas §Structure must
be mirrored back via `/spdd:sync` (Rule SYNC-2), or it fails Gate 7. Refactoring does not get to
silently decouple code from spec.

Full catalogue: [`../_praxis/guidelines/refactoring-guidelines.md`](../_praxis/guidelines/refactoring-guidelines.md).

---

## Observability — visibility into runtime behaviour

Three pillars across three focus areas. Advisory by default; enforces when the project already
has telemetry infrastructure or names observability as a requirement.

| Pillar | Answers | Patterns |
|--------|---------|----------|
| **Metrics** | Is the system healthy? | RED (Rate, Errors, Duration), Core Web Vitals, agentic cost/latency/quality |
| **Logs** | What happened? | Structured JSON, levelled, correlation IDs, no PII |
| **Traces** | Where did the time go? | Distributed spans, W3C traceparent propagation, sampling |

| Focus | Metric pattern | Concerns |
|-------|---------------|----------|
| Backend | RED | Service boundaries, database queries, external calls |
| Frontend | Core Web Vitals | Resource loading, interaction latency |
| Agentic | Cost, latency, quality | Token usage, tool-call success rate, output quality |

The Code Reviewer's Observability Posture dimension checks structured logging, correct log
levels, correlation IDs, boundary metrics and trace propagation — with **no PII in logs always
High severity** regardless of enforcement mode.

```yaml
observability_enforcement: advise   # enforce | advise | off
```

There is an obvious asymmetry here worth naming: PRAXIS requires the systems it builds to report
cost, latency and token usage, and reports none of its own. Telemetry closes that gap — see
[`design/observability.md`](design/observability.md).

Full reference: [`../_praxis/guidelines/observability-guidelines.md`](../_praxis/guidelines/observability-guidelines.md).

---

## Nothing here is measured — and that has an expiry date

Every mechanism above is an argument. None of them has produced a number, and this document has
said so from the start. **A caveat with no deadline is not honesty, it is a permanent excuse** —
so this one now has terms.

### What gets measured

`engine telemetry` emits the data; no separate instrumentation is needed
([D-0017](decisions.md)). Four questions, each already a query rather than an opinion:

| Question | Query over the telemetry |
|---|---|
| Does determinism reduce cost? | Gate attempts and tokens per cycle, before and after the engine lands |
| Does **SPDD's "patching costs several times more than regenerating"** hold? | Cost of a SYNC-1 correction against patching the code directly |
| Do tier skips save work, or defer it? | `phases_skipped` against later gate failures and rework |
| Does a cheaper model tier pay for itself? | Attempts and total tokens grouped by `praxis.model_tier` |

The second is the important one. It is the justification for SYNC-1, the framework's
highest-leverage rule, it is quoted from a source rather than observed here, and **nobody has ever
checked it.** If it is wrong, the rule that shapes the whole correction path is wrong.

### The deadline

**The MVP benchmark.** PRAXIS against a lightweight baseline on a login with KYC, measuring cost,
wall-clock, quality on 4R plus architecture, and survivability
([D-0044](decisions.md), [D-0045](decisions.md)).

That benchmark is not only where these numbers first exist — it is where they become binding. If
PRAXIS costs more than 1.5× the baseline for less than +0.5 of quality, the efficiency argument
made in this document is **falsified**, and scope gets cut until it is not.

### Until then

No figure from this document is published as a result. Not in the README, not in the roadmap, not
in a comparison. The mechanisms are described; the savings are not asserted. That constraint
holds for exactly as long as the measurement is missing, and no longer — which is the difference
between a caveat and an excuse.

---

## Related

- [`design/observability.md`](design/observability.md) — the telemetry that produces the numbers
- [`design/deterministic-engine.md`](design/deterministic-engine.md) — the model-free engine
- [`mvp.md`](mvp.md) — the benchmark and its kill criterion
- [`decisions.md`](decisions.md) — why each of these mechanisms exists
- [`governance.md`](governance.md) — where these checks sit in the review layer
- [`architecture.md`](architecture.md) — the artifact chain and JIT loading
