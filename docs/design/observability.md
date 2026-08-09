# Design — Observability

**Status: designed, not built.** OTLP JSON Lines on disk plus a self-contained HTML dashboard,
using OpenTelemetry conventions so that moving to Phoenix, Langfuse or Grafana is configuration
rather than a rewrite.

---

## Why

**Three stated needs turn out to be one dataset.** The PDCL ledger in
[`pdcl-loop.md`](pdcl-loop.md) wants attempts and reason codes per cycle. Green by Design wants
tokens, cost and retries. Debugging a stalled cycle wants durations and failures. These are the
same records viewed three ways, and emitting them once in a standard format serves all three.

This matters for scope: observability is **not** additional work bolted onto the MVP. It is the
ledger that `pdcl-loop.md` already specifies, written in a standard format instead of a bespoke
YAML file. The alternative — a proprietary ledger now and telemetry later — means writing the same
data twice and reconciling it.

**The framework demands of others what it does not do itself.**
`core/guidelines/observability-guidelines.md` §15.10 already states the correct rule:
*"Instrument with the OTel API, not vendor-specific SDKs — swap backends without code changes."*
PRAXIS asks that of every system it builds and produces no telemetry of its own.

**And the efficiency argument has no number behind it.** There is zero accounting of tokens, cost
or retries anywhere in the framework. "Green by Design" is currently an argument, and an argument
about efficiency that has never measured anything is exactly the kind of claim this refoundation
removed elsewhere. See [`../green-and-efficiency.md`](../green-and-efficiency.md).

---

## Shape — three tiers, graceful degradation

**The framework implements tier 1 only.** Tiers 2 and 3 are user configuration, and they work
without framework changes because the `.jsonl` already conforms to the OTLP file format.

| Tier | What | Requires |
|---|---|---|
| **1 · Local (default)** | `engine` emits OTLP `.jsonl` to `_praxis-output/telemetry/`; `engine dashboard` renders a self-contained HTML | Nothing |
| 2 · Self-hosted | OTel Collector `filelog` receiver → Phoenix or Langfuse | Docker |
| 3 · Production | Collector → Tempo / Prometheus / Grafana + Langfuse | Infrastructure |

Deciding that the framework stops at tier 1 is what keeps this small. Shipping a Collector
configuration, a compose file and a dashboard provisioning script would be three more things to
maintain across two harnesses for a benefit only some users want.

---

## Trace model — one trace, two span levels

Not two traces. The LLM data that Phoenix and Langfuse consume is **nested inside** the phase
spans, which is the shape those tools expect: a workflow span with invocation spans beneath it.
Separating them would break the correlation that makes the data worth collecting — "this phase
cost X" and "this gate failed Y times" only mean something together.

```
trace = one cycle (a story, or a quick task)          ← FRAMEWORK LEVEL
 ├─ span phase.plan       attrs: level, phases_skipped, gate_0_approved
 │   └─ span gen_ai.chat  attrs: gen_ai.*                       ← LLM LEVEL (nested)
 ├─ span phase.stories    attrs: canvas_sections, gate_6_attempts, acceptance_scenarios
 │   └─ span gen_ai.chat
 ├─ span phase.build      attrs: lines_generated, batch_limit_ok, test_files_touched
 │   ├─ span gen_ai.chat
 │   ├─ span tool.execute attrs: tool_name, exit_code, duration_ms
 │   └─ span gate.7       attrs: verdict, reason_codes[], attempt
 │       ├─ span guardrail.maintainability  attrs: lint_errors, type_errors,
 │       │                                         cyclomatic_max, cognitive_max, duplication_pct
 │       └─ span guardrail.batch            attrs: lines, limit
 ├─ span phase.test
 │   ├─ span gate.8a                   attrs: coverage_lines, coverage_branches
 │   ├─ span guardrail.mutation        attrs: score, threshold, delta_vs_baseline, killed, survived
 │   ├─ span guardrail.acceptance      attrs: scenarios_total, scenarios_failing
 │   ├─ span guardrail.property_based  attrs: properties, falsifying_examples
 │   └─ span gate.8b                   attrs: praxis.exploratory.charter_id, .minutes,
 │                                            .findings, .findings_routed_to_canvas
 └─ span phase.review
     └─ span gate.9       attrs: findings_critical, findings_high, findings_by_pillar,
                                 praxis.review_intensity, refuted_findings
```

**The trace boundary is the cycle, not the session.** A session can span several cycles and a
cycle can span several sessions; the cycle is the unit the PDCL loop reasons about, so it is the
unit that has to be queryable as a whole.

### Framework-level attributes

Every guardrail state from [`guardrails.md`](guardrails.md) is recorded, including `report` and
`skipped_env`. A gate that was skipped must be visible in telemetry or the "never a silent
omission" rule holds in the report and quietly fails in the data.

| Attribute | On | Why it is collected |
|---|---|---|
| `praxis.cycle_id`, `praxis.story_id` | trace | Correlation with `status.yaml` and the canvas |
| `praxis.level` | trace | Tier L0–L4; makes tier-conditional analysis possible |
| `praxis.phase`, `praxis.gate`, `praxis.attempt` | all | The retry count is the core efficiency signal |
| `praxis.gate.state` | gate.* | `pass` · `fail` · `report` · `skipped_env` |
| `praxis.reason_codes[]` | gate.* | Which failure, not just that one happened |
| `praxis.agent` | all | Which agent did the work |

### LLM-level attributes — `gen_ai.*`

OTel semantic conventions, recognised by Phoenix and Langfuse without mapping. The `gen_ai.*`
namespace is still marked experimental upstream, so this is a bet on a moving target — an
acceptable one, since the alternative is a private namespace that no tool recognises at all.

| Attribute | What |
|---|---|
| `gen_ai.operation.name`, `gen_ai.system`, `gen_ai.request.model` | Operation, provider, model |
| `gen_ai.usage.input_tokens` · `gen_ai.usage.output_tokens` | Standard token counts, segregated |
| `praxis.usage.cache_read_tokens` · `praxis.usage.cache_creation_tokens` | Cache — own namespace until OTel standardises it |
| `praxis.usage.reasoning_tokens` | When the model reports them separately |
| `praxis.cost.usd` | Derived from a rate table, not reported by the harness |
| span duration · `praxis.latency.ttft_ms` | Total latency and time to first token |
| `gen_ai.response.finish_reasons` | Detects truncation — a silent cause of retries |
| `praxis.judge_model` | Set on review spans when the impartial-judge rule applies |

Cost carries `praxis.cost.usd` in a private namespace on purpose: it is **derived**, computed from
tokens times a rate table that goes stale. Keeping it distinguishable from measured values is the
same discipline as the `report` gate state.

---

## What is deliberately not recorded

**Prompt and completion content are off by default.** OTel allows capturing them and Phoenix and
Langfuse are more useful with them. Here the default has to be off, for a concrete reason: in a
consuming project `_praxis-output/` is the traceable record and is normally committed, and
telemetry lands in that directory. Capturing content by default would put prompts, and anything a
prompt contained, into that project's git history.

Enabling it is one flag plus a `.gitignore` entry, and that ordering — off by default, on
deliberately — is the only safe one when the storage location is a repository.

> **Corrected 2026-08-09.** This paragraph used to cite *this repository's* `.gitignore` as
> establishing the property. It no longer can: ladder step 4 took `_praxis-output/` out of version
> control here, because the repository holds the framework and not a sample project (D-0060). The
> argument is unchanged — it was always about the **consuming** project's tree, and only the
> evidence was borrowed from the wrong repository. `D-0021` below keeps its original wording: a
> register entry is a dated record, and editing one to keep its citations current is how a register
> stops being worth reading.

**Token counts are null, never estimated.** If the harness does not expose per-invocation usage,
those fields stay null. An estimated token count is precisely the kind of unsupported number this
refoundation exists to remove, and it would corrupt the one dataset meant to make the efficiency
claim falsifiable. Latency, attempts, reason codes and durations are always captured, because the
hook observes them directly and they do not depend on the harness reporting anything.

---

## The ledger becomes a projection

`pdcl-loop.md` specifies a per-cycle ledger. It stops being a written file and becomes a **query**
over the telemetry: for a given `praxis.cycle_id`, aggregate attempts by gate, collect reason
codes, sum tokens and cost, take the trace duration.

This removes a whole class of defect. A separately written ledger can disagree with what happened;
a projection cannot. It is the same reasoning that makes `state.py` the only writer of
`status.yaml` in [`deterministic-engine.md`](deterministic-engine.md): one writer, one truth.

---

## The dashboard

`engine dashboard` renders a single HTML file with no network dependency and no external assets —
it must open from a file path on a machine with no internet, because a dashboard that needs a
server will not be opened.

It shows: cycles and duration · attempts per gate · most frequent reason codes · mutation score
over time · cognitive complexity over time · cost and tokens by type · gates in `report` and
`skipped_env` · active waivers.

The last one is the one that justifies the rest. **Data nobody looks at changes no decisions** —
that is why the dashboard is inside the MVP rather than deferred behind "the JSONL is there, use
`jq`". A file format is not observability; a thing someone actually reads is.

---

## Migrating out — the test that this design is correct

Tier 2 is a Collector configuration:

```yaml
receivers:
  filelog:
    include: [_praxis-output/telemetry/*.jsonl]
    operators: [{type: json_parser}]
exporters:
  otlp: {endpoint: phoenix:4317}
```

The acceptance criterion for this whole design is blunt: **Phoenix ingests the file and shows the
trace, with `gen_ai.*` spans nested under phase spans, without a single line of mapping.** If a
transformation is required, the span model is wrong and the standard was adopted in name only.

---

## What this makes falsifiable

Claims that are currently asserted become checkable, which is the point:

- Whether determinism reduces cost — attempts per gate before and after the engine lands.
- Whether SPDD's "patching costs several times more than regenerating" holds. It is the
  justification for the framework's highest-leverage rule (SYNC-1) and has never been verified.
- Whether `skipped_env` guardrails correlate with later gate failures.
- Whether the canvas process is improving — exploratory findings per cycle should trend down if
  canvas §R is getting better, and a flat line says it is not.
- Whether a model tier downgrade paid for itself, or just moved the cost into gate attempts.
- Whether adaptive tiering saves work or just skips it — phases skipped against rework.

Until then, none of these are published as numbers. That constraint is
[`../green-and-efficiency.md`](../green-and-efficiency.md)'s and it does not relax because
telemetry exists; it relaxes when telemetry has been read.

---

## Decisions

### D-0017 · Telemetry is OTLP JSON Lines, and the PDCL ledger is a projection of it — accepted · 2026-08-06
**Context** — three separate needs (PDCL ledger, Green measurement, debugging) describe one
dataset. The framework requires OTel instrumentation of the systems it builds
(`observability-guidelines.md` §15.10) and emits nothing itself.
**Decision** — one OTLP JSONL stream is the single source; the per-cycle ledger becomes a query
over it rather than a file that is written.
**Rejected** — a bespoke YAML ledger with telemetry added later: it writes the same data twice and
lets the two disagree, which is the defect class `state.py` exists to prevent.
**Consequences** — one implementation covers all three needs and the format is portable to any OTel
backend. Against it: OTLP JSON is far more verbose than the YAML it replaces, so cycle records grow
substantially on disk, and reading the raw file by eye is no longer practical — the dashboard stops
being optional.

### D-0018 · One trace per cycle, with LLM spans nested under phase spans — accepted · 2026-08-06
**Context** — LLM telemetry (tokens, latency, finish reasons) and framework telemetry (gates,
attempts, reason codes) could be modelled as separate traces.
**Decision** — a single trace whose boundary is the cycle, with `gen_ai.*` spans nested beneath
`phase.*` spans. Session boundaries are not trace boundaries.
**Rejected** — separate traces correlated by an id: it breaks the parent-child shape Phoenix and
Langfuse expect, so both would need custom mapping, and "cost of this phase" would become a join
instead of a subtree sum.
**Consequences** — LLM-observability tools work with no adaptation, and per-phase cost is a
subtree aggregation. Against it: cycles spanning days produce long-lived traces, which some
backends handle poorly and which delays a trace becoming queryable.

### D-0019 · The framework implements tier 1 only — accepted · 2026-08-06
**Context** — useful observability could mean a local file, a self-hosted stack, or production
infrastructure, and each additional tier is maintenance across two harnesses.
**Decision** — the framework ships the JSONL emitter and the static dashboard. Tiers 2 and 3 are
documented recipes the user runs, enabled by the file already being OTLP-conformant.
**Rejected** — shipping a compose file for Phoenix/Langfuse in the MVP: it is infrastructure the
framework would then own, for a benefit a subset of users wants, and the standard format already
gives them the path.
**Consequences** — the MVP stays small and the escape hatch stays open. Against it: the framework
cannot promise the richer analyses Phoenix and Langfuse offer, only that the data supports them.

### D-0020 · Unavailable measurements are null, never estimated — accepted · 2026-08-06
**Context** — token counts depend on the harness exposing per-invocation usage. Antigravity CLI and
Claude Code may not, and cost is derived from tokens.
**Decision** — unavailable fields stay null. Derived values live in the `praxis.*` namespace so
they cannot be confused with measured ones.
**Rejected** — estimating tokens with a tokenizer: it would be the single largest unsupported
number in the framework, in the exact dataset meant to make claims falsifiable.
**Consequences** — every number in the dashboard is either measured or explicitly derived. Against
it: on a harness with no usage reporting the cost view is empty, which looks like a broken feature
and must be labelled as unavailable rather than zero.

### D-0021 · Prompt and completion content is not captured by default — accepted · 2026-08-06
**Context** — OTel supports capturing message content, and LLM-observability tools are more useful
with it. But `.gitignore` establishes that `_praxis-output/` artifacts are version-controlled by
design, and telemetry is written there.
**Decision** — content capture off by default. Enabling it is an explicit flag that also requires
adding the telemetry path to `.gitignore`, and the dashboard states which mode produced the data.
**Rejected** — capturing with automatic redaction: redaction is best-effort pattern matching, and a
default that leaks only sometimes is worse than one that never does, because it is trusted.
**Consequences** — telemetry is safe to commit alongside the artifacts it describes. Against it:
prompt-level evaluation in Phoenix or Langfuse does not work out of the box, so the users who most
want tier 2 are the ones who must make a deliberate choice first.

---

## Related

- [`pdcl-loop.md`](pdcl-loop.md) — the loop whose ledger this replaces
- [`guardrails.md`](guardrails.md) — the gate states and guardrail metrics recorded here
- [`review-rubric.md`](review-rubric.md) — the review intensity and judge model recorded here
- [`deterministic-engine.md`](deterministic-engine.md) — `telemetry` and `dashboard` commands
- [`../green-and-efficiency.md`](../green-and-efficiency.md) — the claims this makes falsifiable
- [`../decisions.md`](../decisions.md) — global decision index
