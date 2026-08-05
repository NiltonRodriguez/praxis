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
| Check | Gates 7 and 8 | Exists |
| **Learn** | **Append the cycle's outcome to a ledger** | **New — and nearly free** |

Three of the four already run per cycle. Only Learn is missing, and Learn is missing because
the current implementation of it is a full retrospective — far too heavy to run per story.

### Sprint scale — unchanged

Phase 10 keeps doing what it does: retrospective, course correction, canvas churn. It gains a
better input, because the per-cycle ledger gives it recorded facts instead of reconstruction.

---

## Why per-cycle Learn is nearly free

Because the data is already machine-readable and already being produced. Nothing needs to be
inferred by a model.

| Signal | Already recorded in | Produced by |
|--------|--------------------|-------------|
| Which gate failed, and why | `status.yaml` → `gates.gate_N.reasons[].code` | Verdict writer |
| How many attempts a gate took | `status.yaml` → gate history | Verdict writer |
| Canvas mutations, direction, trigger | `audit/session-{date}.yaml` → `canvas_events[]` | `audit-canvas` hook, no model involved |
| Which canvas section churned | `canvas_events[].sections` | same |
| Drift between canvas and code | `gates.gate_7.canvas_drift` | `sync-check` hook |
| Tokens, cost, wall time | **nothing** | — see [`deterministic-engine.md`](deterministic-engine.md) |

The ten reason codes in `orchestration-rules.md` §3 are already a stable failure taxonomy. That
is the hard part of any learning system and it is already done — it just is not being
aggregated.

**So the Learn step is an aggregation, not an analysis.** It costs one script invocation. A
model is involved only when a pattern crosses a threshold and a sentence needs writing.

---

## The ledger

```
_praxis-output/learn/
  ledger.yaml           ← append-only, one entry per completed cycle
  lessons.md            ← human-readable, only entries that crossed a threshold
```

One ledger entry:

```yaml
- cycle: STORY-014
  level: 3
  closed_at: "2026-08-04T16:20:00Z"
  gates:
    gate_6: {attempts: 2, reasons: [ABSTRACTION_FIRST_VIOLATED]}
    gate_7: {attempts: 3, reasons: [EDGE_CASE_MISSING_FROM_SAFEGUARDS, SAFEGUARD_VIOLATION]}
    gate_8: {attempts: 1, reasons: []}
  canvas:
    updates: 3
    sync_1: 2
    sync_2: 1
    volatile_sections: [Safeguards, Operations]
  cost:
    input_tokens: 184320
    output_tokens: 21044
    usd: 1.87
    wall_clock_minutes: 41
```

Every field is written by a script. None requires judgement.

### Thresholds

Extending `config.yaml` → `canvas_health`, which already holds thresholds of exactly this kind:

```yaml
learn:
  gate_attempts_max: 2          # more attempts than this → write a lesson
  repeat_reason_code_min: 3     # same code across N cycles → write a lesson
  cost_outlier_multiple: 2.5    # cycle cost > N× rolling median → write a lesson
  lessons_surfaced_max: 5       # how many feed forward into the next Plan
```

Only when a threshold is crossed does a model write a lesson — a short entry naming the pattern,
the evidence and the proposed change. Otherwise the ledger accumulates silently.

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
| `status.yaml` | Cycle boundaries recorded so the ledger can close an entry |
| Verdict writer | Increments an attempt counter per gate |
| Process Analyst | Reads the ledger instead of reconstructing from artifacts |
| Retro at L0–L2 | Currently skipped entirely. Per-cycle Learn gives low tiers reflection at a cost they can afford |
| `/stories:breakdown` | Loads open lessons as JIT context |

That last row matters more than it looks. L0 and L1 skip Retro because a full retrospective for
a one-file fix is absurd. A ledger append is not absurd. Reflection becomes available at every
tier because it stops being ceremony.

---

## Sequencing

The ledger's cost fields depend on token accounting, and its gate fields depend on verdicts
being written reliably. Both come from
[`deterministic-engine.md`](deterministic-engine.md), so that lands first.

1. Deterministic engine: `verdict` (with attempt counting) and `ledger`
2. Per-cycle Learn: aggregation and threshold evaluation
3. Feed-forward: JIT loading of open lessons into Plan
4. Process Analyst reads the ledger

---

## Related

- [`deterministic-engine.md`](deterministic-engine.md) — where the ledger's data comes from
- [`adaptive-plan.md`](adaptive-plan.md) — the Plan step becoming a negotiated, auditable decision
- [`../spdd.md`](../spdd.md) — canvas churn, the mechanism this generalises
- [`../phases.md`](../phases.md) — the ten phases being regrouped
