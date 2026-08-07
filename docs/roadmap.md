# Roadmap

Where PRAXIS is going, and in what order. Each item links to its design document. Nothing here
is implemented; the README's status table is the authority on what is.

> **For execution order, read [`mvp.md`](mvp.md).** This document states what v2 is and why.
> That one states how much of it to build first — the slice of each track that delivers most of
> its value, the surface consolidation that goes with it, and the full priority ladder from 1%
> to 100%. It also settles the order: the deterministic engine is built before the harness
> adapters, so that `doctor` exists to check each later step as it is written, even though the
> adapters are what make anything runnable at all.

---

## The through-line

Four changes, one idea: **the framework should do what its name says.**

*Praxis* is action informed by reflection and reflection informed by action. Today reflection
happens once per sprint, at levels 3 and above only, and the rigour that surrounds it is applied
from a fixed table rather than chosen. The four tracks below turn that into a loop that runs
every cycle, is cheap enough to always run, and adapts what it enforces to what the work
actually needs.

The second idea, which pays for the first: **move every mechanical decision out of the model.**
Not for purity — because a decision the model re-derives costs tokens once and costs a repeated
agentic loop every time it comes out differently. Determinism is the framework's principal
efficiency mechanism, and its absence is why the current efficiency claims cannot be checked.

---

## Order

Dependency-driven, not preference-driven — and verifiability-driven above both. The engine comes
first because `doctor` is what makes every later step checkable as it is written; the harness
migration follows even though it is the hard blocker for running anything. The cost of that
ordering is stated in [`mvp.md`](mvp.md) § Why the engine comes before the adapters.

### 1 · Deterministic engine — [`design/deterministic-engine.md`](design/deterministic-engine.md)

First, because everything else needs it and because it fixes what is actually broken. The State
Engine's verdict writer was never invoked, so gate state was never written and routing stalled.
Verdicts are judged rather than computed from tool output. Three scripts are duplicated across
Bash and PowerShell.

Delivers: a single cross-platform Python package. `verdict` computed from coverage reports and
exit codes. `route` over a machine-readable transition table. `compile-acceptance`, which turns
canvas §R into executable `.feature` files with no model involved. `doctor`, which validates the
framework against itself and would have caught every internal defect found in the last audit.
`telemetry`, which records tokens, cost, latency and retries per cycle in OTLP format.

`doctor` lands early on purpose — it is what stops the rest of this programme introducing new
drift.

### 2 · Harness adapters — [`design/harness-adapters.md`](design/harness-adapters.md)

Forced by the retirement of Gemini CLI on 2026-06-18, but scoped so it is not a straight port.

Delivers: a harness-neutral `core/`, a deterministic `engine/`, and thin `adapters/` per harness
with one rule enforced by `doctor` — adapters contain translation, never methodology. The 41 TOML
commands consolidate to 19 Markdown skills; ten scripts in three languages become one package and
six hooks; `AGENTS.md` becomes the canonical entry point.

**Two adapters, not one: Antigravity CLI and Claude Code.** A core described as portable with a
single adapter is a hypothesis — nothing exercises the seam. The point is not to be
Antigravity-native. Being Gemini-native is what made this expensive.

### 3 · Guardrails and review — [`design/guardrails.md`](design/guardrails.md) · [`design/review-rubric.md`](design/review-rubric.md)

The gap that matters most: the same agent writes the code and the tests that judge it, and
softening a test is the cheapest way out of a failing loop.

Delivers: four test layers, with acceptance **compiled** from the canvas before any code exists
and write scoping enforced by the harness so the developer cannot reach the other layers.
Maintainability becomes a computed gate rather than a checklist. Review is restructured around the
5R rubric with verified `file:line` evidence and an adversarial refutation pass. And a fourth
layer — a chartered human exploratory session, gated on a green suite — which is the framework's
only validation step, as opposed to verification.

### 4 · Observability — [`design/observability.md`](design/observability.md)

Delivers: OTLP JSON Lines on disk and a self-contained HTML dashboard, using OpenTelemetry
conventions so that moving to Phoenix, Langfuse or Grafana is configuration rather than a rewrite.

This is what makes the efficiency argument falsifiable. It is also the same dataset the Learn step
needs, which is why the per-cycle ledger is a query over it rather than a second file.

### 5 · Interaction model — [`design/interaction-model.md`](design/interaction-model.md)

Delivers: guided mode, where the loop executes the route the engine computed and stops only at
blocking gates, so an L2 cycle costs one typed command instead of eight. Expert mode is the same
transitions with auto-advance off. Interjections mid-flight are routed into the spec rather than
remembered.

Driven by a measured result, not a preference: a comparable heavyweight framework cost more than
twice a lightweight one for +0.3 of quality. Friction is a cost like any other.

### 6 · Plan-Do-Check-Learn — [`design/pdcl-loop.md`](design/pdcl-loop.md)

Depends on the engine and on telemetry, because the Learn step is a projection over them.

Delivers: the loop running per cycle rather than per sprint. Learn becomes an aggregation of
data that is already machine-readable — gate reason codes, attempt counts, canvas events — so it
costs a script invocation, not a retrospective. Lessons that cross a threshold feed forward as
JIT context into the next Plan. Reflection becomes available at L0 and L1, which skip Retro
entirely today, because it stops being ceremony.

### 7 · Adaptive execution plan — [`design/adaptive-plan.md`](design/adaptive-plan.md)

Delivers: fixed per-tier phase skipping replaced by a proposal the agent justifies per phase. The
tier stays as the deterministic seed. The plan is **always recorded, with every decision attributed
to whoever made it**; a human signature is required only where the plan departs from the tier
default. Work can still be skipped — it can no longer be skipped silently, or anonymously. Plus
opt-in governance extensions that become blocking once selected, and clarifying questions asked as
multiple choice in files rather than free text in chat.

### 8 · Brownfield support — [`design/brownfield.md`](design/brownfield.md)

Last, and outside the MVP. It changes the most existing artifacts, benefits from everything above,
and its bootstrap depends on a separate project — structural code understanding.

Delivers: a persistent `specs/` recording current system behaviour, with the REASONS Canvas
reframed as a delta against it. A `/change:propose` entry point that starts from the behaviour
being changed rather than from the top of the pipeline. Bootstrapping that generates a partial
`specs/` from an existing codebase and labels every inferred entry as unverified.

This closes the framework's largest scope gap: it is shaped for greenfield, and most software
work is not.

---

## Lineage of the new work

Stated so the borrowings are legible rather than absorbed.

| Source | What is being taken |
|--------|---------------------|
| **AI-DLC** (AWS) | The cycle as the unit of work rather than the sprint; the execution plan that shows what is skipped and why; opt-in extensions that become blocking; structured questions in files |
| **OpenSpec** | `specs/` versus `changes/`; the delta spec. **Not previously an influence** — earlier documentation listed it in error, and it is being added deliberately now |
| **SPDD** | Already the spine of v1.1. The canvas-churn feed-forward is the seed the PDCL loop generalises |
| **BMAD** | Already structural: scale levels, Builder, functional agents, shared helpers, persistent state |
| **Uncle Bob's guardrails** | The position that reduced human review is a *consequence* of strict automated constraints, not a substitute for them: mutation testing, executable Gherkin, complexity limits |
| **4R + an organisational review rubric** | Risk, Readability, Reliability, Resilience, plus Architecture as a fifth pillar; gates as the floor; mandatory verified evidence and an adversarial refutation pass |
| **MITRE ATLAS** | Adversary techniques mapped to the OWASP Agentic risk categories, as Phase 4 threat-modelling input. ATT&CK and D3FEND deliberately excluded |
| **OpenTelemetry** | `gen_ai.*` semantic conventions and the OTLP file format, so the telemetry is portable without a mapping layer |

Every one of these, and every decision they produced, is recorded with its rejected alternatives
in [`decisions.md`](decisions.md).

---

## How this gets accepted or rejected

The MVP is not accepted because it runs. It is accepted against a **comparative benchmark** — the
same task, a login with KYC, built by PRAXIS and by a lightweight baseline, scored on cost,
wall-clock, quality across 4R plus architecture, and survivability.

**If PRAXIS costs more than 1.5× the baseline for less than +0.5 of quality, the MVP has failed**
and scope gets cut until that inverts. See [`mvp.md`](mvp.md) § The acceptance criterion.

That criterion exists because of a measured result on a comparable framework: more than double the
cost bought +0.3 of quality. Heavier bought documentation, not better software. Nothing on this
roadmap is exempt from having to disprove that.

---

## Not on the roadmap

**A multi-agent orchestrator.** Both target harnesses support subagents, and the temptation is to
let the agents collaborate. Rule DISPATCH-1 exists because agents invoking agents produces routing
nobody controls. Subagents parallelise work that is already independent — the three Phase 9
reviewers — and isolate judgement from production. They never decide what runs next: that stays a
lookup.

**Measured efficiency claims before the telemetry.** No efficiency number will be published until
it is measured. That includes SPDD's claim that patching costs several times more than
regenerating, which currently justifies the framework's highest-leverage rule and has never been
checked.

**A brownfield bootstrap without structural code understanding.** Generating a `specs/` from file
listings and regex would produce something that looks authoritative and is not — worse than
having none.

**Independent validation.** Not a roadmap item because it is not the author's to schedule. Until
someone else runs this on their own work, the status stays research.

---

## Related

- [`../README.md`](../README.md) — status by layer: what works today
- [`architecture.md`](architecture.md) — the structure being reorganised
- [`green-and-efficiency.md`](green-and-efficiency.md) — why determinism leads
