# Structured-Prompt Driven Development (SPDD)

SPDD is the methodology that shapes most of what is distinctive in PRAXIS v1.1. Source:
Wei Zhang and Jessie Jie Xia, *Structured Prompt Driven Development*,
[martinfowler.com/articles/structured-prompt-driven](https://martinfowler.com/articles/structured-prompt-driven.html).

Its central claim: the structured prompt is a first-class, versioned implementation artifact —
not a message. When code and intent diverge, you fix the artifact and regenerate, rather than
patching code and letting the artifact rot.

---

## What PRAXIS took, concretely

This is not a citation. Each item below is a mechanism that exists in the repository.

| SPDD concept | PRAXIS mechanism | Where |
|---|---|---|
| Structured prompt as binding spec | REASONS Canvas (R/E/A/S/O/N/Safeguards) | [`reasons-canvas.md`](reasons-canvas.md) |
| Six-step SPDD workflow | Mapped onto the 10 phases (step 1→Phase 2, 2→3, 3→4, 4→6, 5→7, 6→8) | `reference/praxis_core_doc.md` §3.12 |
| Human-AI (HA) skills | Operationalised as Gate 6 pass criteria with their own failure codes | `../_praxis/governance/definition-of-ready.md` |
| Sync-not-Handoff | Rules SYNC-1 and SYNC-2, with routing consequences and two dedicated commands | `../_praxis/governance/orchestration-rules.md` §4 |
| Prompts version-controlled with code | L3/L4 standalone canvas so diffs are isolated | `../_praxis/config.yaml` → `templates.canvas` |
| Iterative review across iterations | Canvas-churn report feeding next sprint's breakdown | This document, below |
| Granularity rules | INVEST 1–5 days, method-level Operations, mandatory decomposition | `../_praxis/governance/definition-of-ready.md` |

---

## HA skills as Gate 6 criteria

| Skill | Requirement | Failure code |
|-------|-------------|--------------|
| **HA-1 Abstraction First** | §E and §S are complete before §O references them | `ABSTRACTION_FIRST_VIOLATED` |
| **HA-2 Intent Alignment** | The human approval signature on the canvas is binding | `CANVAS_NOT_APPROVED` |
| **HA-3 Iterative Review** | Operations are method-level: callable signatures plus step-by-step bodies | `OPERATIONS_NOT_METHOD_LEVEL` |

Turning a competency framework into gate criteria with stable failure codes is the move that
makes SPDD executable here rather than aspirational.

---

## Sync-not-Handoff

The highest-leverage rule in the framework. It routes the system to fix the specification before
the code.

### Rule SYNC-1 — logic correction (canvas → code)

**Trigger:** Gate 7 or 8 fails with `EDGE_CASE_MISSING_FROM_SAFEGUARDS`,
`OPERATIONS_NOT_IMPLEMENTED`, or `SAFEGUARD_VIOLATION`.

**Action:** route to `/spdd:prompt-update`. The developer agent is **forbidden** from patching
code in place to address these causes.

1. Scrum Master updates the canvas — Operations and/or Safeguards.
2. The canvas-audit hook records `event: updated`, `sync_direction: SYNC-1`, the triggering
   gate and reason code.
3. Gate 6 is re-run against the updated canvas; human approval is required again.
4. On pass, `/build:story` regenerates from the corrected canvas.

**The stated rationale is token economics** — patching is held to cost several times more than
regenerating from a corrected canvas. Worth reading as a design driver, not as a measurement:
the framework does not currently meter tokens, so this multiplier is an argument. Making it a
number is precisely what the cost ledger in
[`design/deterministic-engine.md`](design/deterministic-engine.md) is for.

### Rule SYNC-2 — refactor (code → canvas)

**Trigger:** a non-behavioural change (rename, extract method, magic number to constant) to a
file mapped in canvas §Structure, without a paired canvas update.

**Action:** the change fails Gate 7 until `/spdd:sync` updates §Structure. Operations and
Safeguards must **not** be modified by SYNC-2 — those are behaviour-bearing and require the
SYNC-1 path.

Drift is detected by the Code Reviewer's Canvas-Code Sync dimension or by the `sync-check` hook,
which resolves the canvas by tier, greps the changed file against §S, and regex-classifies the
diff as behavioural or structural. It exits silently if `yq` is unavailable, so absence of a
drift marker is not proof of no drift.

---

## Canvas audit and churn metrics

Canvas events — created, updated, synced — are recorded as first-class audit entries in
`_praxis-output/audit/session-{date}.yaml` under a `canvas_events:` block. The writer is
`audit-canvas.{sh,ps1}`: pure shell plus sha256 hashing, with no model in the write path.

The Process Analyst consumes these events in Phase 10 and produces three outputs:

| Output | Audience |
|---|---|
| `retro-sprint-{N}.md` | Team — what went well and badly, action items |
| `course-correction-{N}.md` | Sprint plan adjustments with quantitative justification |
| `canvas-churn-{N}.md` | Engineering leads — abstraction-quality trends |

### The churn signals

Per story: `canvas_updates_count`, `sync_events_count`, `gate_triggered_updates`,
`sections_volatility`, `time_to_first_pass`.

Per sprint: `mean_canvas_updates_per_story`, `high_churn_stories`,
`safeguards_late_addition_rate`, `sync_1_to_sync_2_ratio`.

Thresholds live in `../_praxis/config.yaml` → `canvas_health`.

**What these measure is specification quality, not team sentiment.** A high
`safeguards_late_addition_rate` means Safeguards keep appearing only after a gate failure —
the thinking that should have happened up front is happening reactively. A high
`sync_1_to_sync_2_ratio` means canvases are under-specified rather than merely refactored
around. Every metric is computable from recorded events; the Process Analyst is required to
cite specific story IDs and event IDs rather than estimate.

### The loop it closes

The churn report's *Patterns to Surface* section is JIT-loaded — summary only — at the start of
the next sprint's `/stories:breakdown`. That closes SPDD's "iterative review across iterations"
without reloading canvas history.

This is the seed of the Learn step being generalised to every cycle rather than every sprint —
see [`design/pdcl-loop.md`](design/pdcl-loop.md).

---

## Related

- [`reasons-canvas.md`](reasons-canvas.md) — the artifact itself
- [`../_praxis/governance/orchestration-rules.md`](../_praxis/governance/orchestration-rules.md) §4 — the sync rules as routing law
- `reference/praxis_core_doc.md` §3.12 — the full SPDD reference including the six-step mapping
