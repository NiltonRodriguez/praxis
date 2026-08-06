# Roadmap

Where PRAXIS is going, and in what order. Each item links to its design document. Nothing here
is implemented; the README's status table is the authority on what is.

> **For execution order, read [`mvp.md`](mvp.md).** This document states what v2 is and why.
> That one states how much of it to build first — the slice of each track that delivers most of
> its value, the surface consolidation that goes with it, and the full priority ladder from 1%
> to 100%. It also puts the Antigravity migration first, because Gemini CLI is gone and nothing
> can be validated until a harness works.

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

Dependency-driven, not preference-driven.

### 1 · Deterministic engine — [`design/deterministic-engine.md`](design/deterministic-engine.md)

First, because everything else needs it and because it fixes what is actually broken. The State
Engine's verdict writer was never invoked, so gate state was never written and routing stalled.
Verdicts are judged rather than computed from tool output. Three scripts are duplicated across
Bash and PowerShell.

Delivers: a single cross-platform Python package. `verdict` computed from coverage reports and
exit codes. `route` over a machine-readable transition table. `doctor`, which validates the
framework against itself and would have caught every internal defect found in the last audit.
`ledger`, which records tokens, cost and retries per cycle.

`doctor` lands early on purpose — it is what stops the rest of this programme introducing new
drift.

### 2 · Antigravity migration — [`design/antigravity-migration.md`](design/antigravity-migration.md)

Forced by the retirement of Gemini CLI on 2026-06-18, but scoped so it is not a straight port.

Delivers: a harness-neutral `core/`, a deterministic `engine/`, and thin `adapters/` per harness
with one rule enforced by `doctor` — adapters contain translation, never methodology. The 41
TOML commands become Antigravity Markdown skills; ten scripts in three languages become one
package and five hooks; `AGENTS.md` becomes the canonical entry point.

The point is not to be Antigravity-native. Being Gemini-native is what made this expensive.

### 3 · Plan-Do-Check-Learn — [`design/pdcl-loop.md`](design/pdcl-loop.md)

Depends on the engine, because the Learn step consumes the ledger.

Delivers: the loop running per cycle rather than per sprint. Learn becomes an aggregation of
data that is already machine-readable — gate reason codes, attempt counts, canvas events — so it
costs a script invocation, not a retrospective. Lessons that cross a threshold feed forward as
JIT context into the next Plan. Reflection becomes available at L0 and L1, which skip Retro
entirely today, because it stops being ceremony.

### 4 · Adaptive execution plan — [`design/adaptive-plan.md`](design/adaptive-plan.md)

Delivers: fixed per-tier phase skipping replaced by a proposal the agent justifies per phase and
a human approves as an artifact. The tier stays as the deterministic seed. Work can still be
skipped — it can no longer be skipped silently. Plus opt-in governance extensions that become
blocking once selected, and clarifying questions asked as multiple choice in files rather than
free text in chat.

### 5 · Brownfield support — [`design/brownfield.md`](design/brownfield.md)

Last, because it changes the most existing artifacts and benefits from the other three.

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

---

## Not on the roadmap

**A multi-agent orchestrator.** Antigravity supports dynamic subagents, and the temptation is to
let the 16 agents collaborate. Rule DISPATCH-1 exists because agents invoking agents produces
routing nobody controls. Subagents will be used to parallelise work that is already independent
— the four Phase 9 reviews — and not to delegate decisions.

**Measured efficiency claims before the ledger.** No efficiency number will be published until
it is measured. That includes SPDD's claim that patching costs several times more than
regenerating, which currently justifies the framework's highest-leverage rule and has never been
checked.

**Independent validation.** Not a roadmap item because it is not the author's to schedule. Until
someone else runs this on their own work, the status stays research.

---

## Related

- [`../README.md`](../README.md) — status by layer: what works today
- [`architecture.md`](architecture.md) — the structure being reorganised
- [`green-and-efficiency.md`](green-and-efficiency.md) — why determinism leads
