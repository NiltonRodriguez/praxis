# Design — Plan · Do · Check · Learn

**Status: designed, not built.** This document specifies a change to how PRAXIS is organised.
Nothing described here is implemented. Where it describes existing mechanisms, it says so.

---

## Why

The framework is named after a word that means *action informed by reflection, and reflection
informed by action*. Today reflection happens once per sprint, in Phase 10, and only at levels
L3 and above. Below L3 it does not happen at all. A framework whose defining idea runs once per
sprint — or never — is not living up to its own name.

AI-DLC's contribution is the observation that the natural unit is much smaller than a sprint. It
replaces the sprint with the **bolt**: a cycle measured in hours or days, in which a plan is
validated, executed and reviewed. Its loop is *plan → ask → validate → execute*, with reflection
folded in through detailed decision logging.

PRAXIS already has all four steps. They are just arranged at the wrong granularity, and the
fourth one is expensive enough that it gets skipped.

---

## The loop over the existing phases

The ten phases do not change. They group.

| Loop step | Phases | Output |
|-----------|--------|--------|
| **Plan** | Discover, Plan, Validate, Architect, Design, Stories | Approved REASONS Canvas (Gate 6) |
| **Do** | Build | Code generated from canvas §Operations |
| **Check** | Test, Review | Gate verdicts with reason codes |
| **Learn** | Retro | Retrospective, course correction, canvas churn |

This is a re-description, not a change. The change is the next section.

---

## Making the loop fractal

The loop runs at two scales.

### Cycle scale — the new part

A **cycle** is the PRAXIS name for AI-DLC's bolt: the unit of work that wraps one story at L2+,
or one quick task at L0/L1. Hours to days.

| Step | At cycle scale | Cost |
|------|---------------|------|
| Plan | The story's canvas, approved at Gate 6 | Exists |
| Do | `/build:story` | Exists |
| Check | Gate 7, gate 8a computed, gate 8b human exploration | Exists |
| **Learn** | **Query the cycle's telemetry and evaluate thresholds** | **New — and nearly free** |

Three of the four already run per cycle. Only Learn is missing, and Learn is missing because
the current implementation of it is a full retrospective — far too heavy to run per story.

### Sprint scale — unchanged

Phase 10 keeps doing what it does: retrospective, course correction, canvas churn. It gains a
better input, because the per-cycle ledger gives it recorded facts instead of reconstruction.

---

## Why per-cycle Learn is nearly free

Because the data is already machine-readable and already being produced. Nothing needs to be
inferred by a model.

| Signal | Recorded as | Produced by |
|--------|-------------|-------------|
| Which gate failed, and why | `praxis.reason_codes[]` on the `gate.*` span | `engine verdict` |
| How many attempts a gate took | `praxis.attempt` | `engine verdict` |
| Canvas mutations, direction, trigger | `canvas_events[]` in the audit record | `audit` hook, no model involved |
| Which canvas section churned | `canvas_events[].sections` | same |
| Drift between canvas and code | `gate.7` span attributes | `drift` hook |
| Tokens, cost, wall time, latency | `gen_ai.*` and `praxis.usage.*` on the LLM spans | `engine telemetry` |
| Guardrail states, including `report` and `skipped_env` | `guardrail.*` spans | `engine verdict` |
| **Exploratory findings** | `praxis.exploratory.findings` on `gate.8b` | The human, recorded at gate close |
| **Model tier used per phase** | `praxis.model_tier` | the adapter |

The reason codes in `orchestration-rules.md` §3 are already a stable failure taxonomy. That is
the hard part of any learning system and it is already done — it just is not being aggregated.

**So the Learn step is an aggregation, not an analysis.** It costs one query. A model is involved
only when a pattern crosses a threshold and a sentence needs writing.

---

## The ledger is a projection, not a file

An earlier version of this design specified `_praxis-output/learn/ledger.yaml`, append-only, one
entry per cycle, every field written by a script. That is now **a query over the telemetry**:

```
_praxis-output/
  telemetry/*.jsonl     ← OTLP spans. The only record. See observability.md
  learn/lessons.md      ← human-readable, only patterns that crossed a threshold
```

The ledger did not disappear — the *duplicate* did. A written ledger can disagree with what
happened; a projection cannot. It is the same reasoning that makes `state.py` the only writer of
`status.yaml`, and it strengthens the original claim rather than weakening it: the argument for
per-cycle Learn was always *"the data is already being produced"*, and writing it a second time
into a private format was the one part of that argument that was not true.

For a given `praxis.cycle_id`: aggregate attempts by gate, collect reason codes, sum tokens and
cost, take the trace duration, count exploratory findings. Nothing is judged; everything is
summed.

### Thresholds

Extending `config.yaml` → `canvas_health`, which already holds thresholds of exactly this kind:

```yaml
learn:
  gate_attempts_max: 2          # more attempts than this → write a lesson
  repeat_reason_code_min: 3     # same code across N cycles → write a lesson
  cost_outlier_multiple: 2.5    # cycle cost > N× rolling median → write a lesson
  exploratory_findings_max: 2   # gate 8b found more than this → the canvas process is the lesson
  lessons_surfaced_max: 5       # how many feed forward into the next Plan
```

Only when a threshold is crossed does a model write a lesson — a short entry naming the pattern,
the evidence and the proposed change. Otherwise the telemetry accumulates silently.

`exploratory_findings_max` is the one that points at the framework rather than at the code. A
finding at gate 8b is, by construction, behaviour canvas §R did not specify — layer 3 would have
caught it otherwise. So a cycle with many findings is not a cycle with a bad implementation; it is
a cycle with a bad canvas, and the lesson belongs to the Plan step. See
[`guardrails.md`](guardrails.md) § Layer 4.

**These four numbers are defaults, not findings.** They were reasoned, not measured, and the
telemetry exists precisely so that a project can replace them with its own distribution instead of
inheriting a guess.

---

## Feeding forward

The point of the loop is that Learn changes the next Plan. Otherwise it is record-keeping.

```
Learn (cycle N)  →  lessons.md  →  JIT-loaded at the start of Plan (cycle N+1)
```

At the start of `/stories:breakdown` — and `/build:quick` and `/build:spec` at the low tiers —
the top `lessons_surfaced_max` open lessons load as context. Summary only, never the full
ledger.

This is a generalisation of something SPDD already does: the canvas-churn report's *Patterns to
Surface* section is already JIT-loaded into the next sprint's breakdown. That mechanism works;
this extends it from sprint scale to cycle scale, and from canvas churn to every recorded signal.

### Closing lessons

A lesson stays open until the pattern stops appearing for `repeat_reason_code_min` consecutive
cycles, at which point it is marked resolved and stops loading. Without this, the JIT context
grows without bound and the framework accumulates advice nobody needs — a slower version of the
problem it exists to solve.

---

## What this changes elsewhere

| Area | Change |
|------|--------|
| `config.yaml` | New `learn:` block |
| `status.yaml` | Cycle boundaries recorded, so a trace has a beginning and an end |
| `engine verdict` | Increments an attempt counter per gate |
| `engine telemetry` | Emits the spans the projection reads |
| Process Analyst | Queries the telemetry instead of reconstructing from artifacts |
| Retro at L0–L2 | Currently skipped entirely. Per-cycle Learn gives low tiers reflection at a cost they can afford |
| `/stories:breakdown` | Loads open lessons as JIT context |

That second-to-last row matters more than it looks. L0 and L1 skip Retro because a full
retrospective for a one-file fix is absurd. A query is not absurd. Reflection becomes available at
every tier because it stops being ceremony.

---

## What the loop can now ask

The Learn step stops being only about the *product* and starts being about the *framework*. Three
questions become queries rather than opinions:

| Question | Query |
|---|---|
| Is the canvas process improving? | Exploratory findings per cycle over time — it should trend down |
| Did a cheaper model tier pay for itself? | Gate attempts and total tokens grouped by `praxis.model_tier` |
| Does SPDD's claim hold? | Cost of a SYNC-1 correction versus cost of patching the code directly |

That last one is the framework's highest-leverage rule and it has never been checked. See
[`observability.md`](observability.md) § What this makes falsifiable.

---

## Sequencing

The Learn step's cost fields depend on token accounting and its gate fields depend on verdicts
being written reliably. Both come from
[`deterministic-engine.md`](deterministic-engine.md), so that lands first.

1. Deterministic engine: `verdict` (with attempt counting) and `telemetry`
2. Per-cycle Learn: the projection and threshold evaluation
3. Feed-forward: JIT loading of open lessons into Plan
4. Process Analyst queries the telemetry

---

## Decisions

### D-0031 · The cycle, not the sprint, is the unit of the loop — accepted · 2026-08-06
**Context** — PRAXIS is named for *action informed by reflection*, and reflection ran once per
sprint, in Phase 10, only at L3 and above. Below L3 it never ran. AI-DLC's contribution is the
observation that the natural unit is the **bolt** — hours to days — not the sprint.
**Decision** — the loop is fractal. It runs per cycle (one story at L2+, one quick task at L0/L1)
and again per sprint. The ten phases do not change; they group into Plan · Do · Check · Learn.
**Rejected** — (a) leaving reflection at sprint scale: it is the reason L0–L2 have none at all, and
a lesson learned six stories ago has already cost six stories; (b) adopting AI-DLC's bolt structure
wholesale in place of the phases: the phases carry the governance, and replacing them to gain a
cadence would trade a working thing for a naming change.
**Consequences** — reflection becomes available at every tier because it stops being ceremony, and
the framework starts living up to its own name. Against it: two scales of the same loop is a
concept the reader has to hold, and the sprint retro must not simply repeat what the cycles already
recorded — it has to add what only the aggregate can show.

### D-0032 · Learn is an aggregation; a model writes only above a threshold — accepted · 2026-08-06
**Context** — per-cycle reflection is only affordable if it does not invoke a model per cycle. The
signals — reason codes, attempts, canvas events, tokens, exploratory findings — are already
machine-readable, and the reason-code taxonomy is already stable.
**Decision** — the Learn step is a query plus threshold evaluation, with zero model involvement. A
model writes a lesson only when a threshold is crossed, and the thresholds live in `config.yaml`
as defaults a project is expected to replace with its own distribution.
**Rejected** — (a) a model summarising every cycle: it costs a model call per cycle for output
nobody reads, and it is the kind of ceremony that gets switched off; (b) no lessons at all, leaving
raw telemetry: data nobody looks at changes no decisions.
**Consequences** — reflection costs approximately nothing per cycle and produces prose only when
prose is warranted. Against it: a real pattern that never crosses a threshold stays invisible, so
the thresholds themselves become a thing that needs tuning — which is why they are configuration
and why the raw telemetry remains queryable.

### D-0033 · Lessons expire — accepted · 2026-08-06
**Context** — lessons are JIT-loaded into the next Plan. Anything JIT-loaded grows, and context
that grows without bound is the problem this framework exists to reduce.
**Decision** — a lesson stays open until its pattern stops appearing for `repeat_reason_code_min`
consecutive cycles, then closes and stops loading. At most `lessons_surfaced_max` load at once.
**Rejected** — keeping every lesson permanently as an accumulating knowledge base: it makes the
framework's own context cost grow with its age, which is a slower version of the problem it is
meant to solve.
**Consequences** — the JIT context stays bounded and biased toward what is currently going wrong.
Against it: a lesson that closes can be re-learned later, so the framework will occasionally pay
twice for the same insight — accepted deliberately, because the alternative is paying context rent
on it forever.

---

## Related

- [`observability.md`](observability.md) — the telemetry this projects over
- [`deterministic-engine.md`](deterministic-engine.md) — `verdict` and `telemetry`
- [`guardrails.md`](guardrails.md) — gate 8b, whose findings are a Plan-step signal
- [`adaptive-plan.md`](adaptive-plan.md) — the Plan step becoming a negotiated, auditable decision
- [`../spdd.md`](../spdd.md) — canvas churn, the mechanism this generalises
- [`../phases.md`](../phases.md) — the ten phases being regrouped
- [`../decisions.md`](../decisions.md) — global decision index
