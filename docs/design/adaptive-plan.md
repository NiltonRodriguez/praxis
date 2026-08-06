# Design — Adaptive Execution Plan

**Status: designed, not built.** Replaces fixed per-tier phase skipping with a justified,
human-approved plan.

---

## Why

PRAXIS applies rigour by table. `config.yaml` → `phase_skip_rules` says an L2 project skips
Discover, Design and Retro, and that is that. The table is a reasonable default and a poor
decision procedure: it cannot tell an L2 project in a well-understood domain from an L2 project
in a domain nobody on the team has worked in, and it produces no record of what was skipped or
why.

This is the difference between rigour that evolves and rigour that paralyses. Fixed rigour fails
in both directions. Applied where it is not needed, it is ceremony, and teams route around it.
Skipped where it was needed, nobody notices, because a skip driven by a table leaves no trace.

AI-DLC's answer is to make the plan itself an artifact. Its agent analyses the workspace and
produces an execution plan showing which stages it recommends running, which it recommends
skipping, **and why** — as a diagram, for human approval, before anything runs.

That converts a silent default into an explicit decision someone signed.

---

## The mechanism

### 1. Deterministic seed

`python -m engine plan` computes the tier default from `phase_skip_rules`. No model. The tier
system is not discarded — it becomes the starting proposal rather than the verdict.

### 2. The agent justifies, per phase

The agent examines the workspace — is this greenfield or brownfield, does the domain appear in
existing artifacts, is there a test suite, how large is the blast radius — and produces a
recommendation per phase with a stated reason. It may depart from the tier default in either
direction, and departures need the stronger justification.

### 3. The plan is written as an artifact

`_praxis-output/planning/execution-plan.md`:

```markdown
# Execution Plan — STORY-014 / cycle 7
Level: 2 (tier default)   ·   Proposed: 2 phases skipped, 1 added against default

| Phase | Tier default | Proposed | Why | Evidence |
|-------|-------------|----------|-----|----------|
| Discover | skip | **run** | Payment-reconciliation domain has no prior artifact; three terms in the request are undefined in the ubiquitous language | `_praxis-output/discovery/` empty; `domain-glossary.md` absent |
| Plan | run | run | — | — |
| Validate | run | run | — | — |
| Architect | run | run | Touches the settlement boundary | `blast-radius` spans 4 modules |
| Design | skip | skip | No user-facing surface | No changes under `frontend/` |
| Stories | run | run | — | — |
| Build | run | run | — | — |
| Test 8a | run | run | — | — |
| Test 8b — exploratory | skip | **run** | Money movement; the canvas is new and untested by use | `charter-cycle-7.md` |
| Review | run | run | — | — |
| Retro | skip | skip | Cycle-level Learn covers this at L2 | telemetry projection |

## Extensions
| Extension | Opted in | Why |
|---|---|---|
| security/baseline | **yes** | Handles money movement |
| testing/property-based | yes | Reconciliation arithmetic is invariant-heavy |
| resiliency/baseline | no | Single-node batch job, no availability requirement |
```

Gate 8b appears as its own row because the human exploratory session is skippable by tier and, of
everything in the plan, it is the skip most worth making visible. Skipping it means the cycle ran
with **verification only and no validation** — see [`guardrails.md`](guardrails.md) § Layer 4.

Plus a Mermaid diagram of the route, because the shape of a pipeline is read faster than a
table.

### 4. Gate 0 — always recorded, conditionally blocking

The plan is written before any phase runs, always, with every decision attributed to whoever made
it. Whether it **blocks** depends on one thing: at L2, a plan identical to the tier default is
recorded and the loop continues; a plan that **departs** from it needs a human signature.

Nothing is skipped in silence — the artifact exists either way, and a departure without a
signature cannot happen. What disappears is signing a form to confirm a default. At L3 and L4 Gate
0 always blocks, because at those tiers the plan is a decision somebody should be making
deliberately.

The signature is recorded in the artifact's frontmatter, exactly as canvas approval is at Gate 6.
See [`interaction-model.md`](interaction-model.md) § Approval is conditional — it refines D-0034,
which required a signature on every cycle.

### 5. Routing follows the approved plan

`engine route` reads the approved plan, not the tier defaults. A phase marked skipped in an
approved plan gets `status: skipped` with a pointer to the justification.

**Work can be skipped. It cannot be skipped silently.** That is the whole change.

---

## Extensions with opt-in

Also from AI-DLC. Today the governance layer applies uniformly whenever a phase runs — every
project gets the full four-domain security review whether or not it processes anything
sensitive. Uniform rigour is how rigour gets ignored.

```
_praxis/extensions/
  security/baseline/
    security-baseline.md          ← the rules
    security-baseline.opt-in.md   ← the question asked during Plan
  security/threat-model/          ← MITRE ATLAS techniques as Phase 4 input
  testing/property-based/         ← minimum properties per module
  testing/mutation/               ← mutation score threshold and baseline
  testing/exploratory/            ← gate 8b charter and timebox
  resiliency/baseline/
  accessibility/wcag-aa/
  performance/budget/
```

Two rules that make this work rather than becoming a way to opt out of everything:

1. **An extension with no opt-in file is always enforced.** The non-negotiable core has no opt-in
   file and cannot be declined: no secrets in source, no PII in logs, human approval before code
   generation, **dependency scanning, and architecture reasoning during review**. The last two are
   named explicitly because they are the exception that a reader of this document will otherwise
   assume is opt-in like everything else — see [`review-rubric.md`](review-rubric.md) § Two things
   always run.
2. **Once opted in, an extension is blocking.** Its checks are gate criteria, not advice. The
   choice happens at the start of the cycle; after that the constraint is real. An advisory
   extension is a comment, and the framework already has enough of those.

This maps onto machinery that already exists: `green_enforcement`, `refactoring_mode` and
`observability_enforcement` in `config.yaml` are already per-project enforcement switches. The
change is moving them from a config file nobody revisits to a decision made per cycle, recorded
with a reason.

### Extensions and the toolchain profile answer different questions

`toolchain-profile.yaml` from [`guardrails.md`](guardrails.md) and the extensions here overlap by
name — `testing/property-based` appears in both — and it is worth being precise about why that is
not a duplication:

| | Answers | Lifetime | Set at |
|---|---|---|---|
| **Toolchain profile** | *Can we?* Which tool, which threshold, is it installed | Per project, stable | `/project:setup` |
| **Extension opt-in** | *Should we, here?* Does this cycle's work warrant it | Per cycle, justified | Gate 0 |

Tool availability does not change per story; applicability does. Two lifetimes, two artifacts.

**The constraint that keeps them honest:** an extension cannot be opted into when its profile entry
is `skipped_env`. Choosing property-based testing on a project where the library is not installed
is a plan that cannot execute, and `engine plan` rejects it at Gate 0 rather than letting it fail
at Gate 8. The reverse is fine and common — a tool installed and available, not needed this cycle.

---

## Structured questions in files, not chat

The third borrowing, and the cheapest.

AI-DLC presents clarifying questions as multiple-choice written into a file, which the human
edits and returns. PRAXIS asks them conversationally in interactive mode.

The file form is better on three counts, and the second is the one that matters here:

- Answers are recorded where the next phase can read them, instead of living in a transcript.
- **Multiple choice collapses the answer space.** A free-text answer has to be interpreted, and
  interpretation is where a cycle acquires a wrong assumption that surfaces three phases later
  as a gate failure. This is the same token economics as the rest of the determinism work: the
  saving is not the question, it is the loop not re-run.
- A human can answer eight questions in one pass instead of eight round trips.

Applies to `/project:setup`, `/task:classify`, `/stories:breakdown`, and the extension opt-in
above.

```markdown
<!-- _praxis-output/planning/questions-cycle-7.md -->
## Q2. How is settlement failure currently surfaced?
- [ ] a. Exception propagates to the caller
- [x] b. Written to a dead-letter queue and retried
- [ ] c. Logged and swallowed
- [ ] d. Other: ______

## Q3. Is partial reconciliation acceptable?
- [x] a. No — all-or-nothing per batch
- [ ] b. Yes, with a reconciliation report
```

---

## What this changes

| Area | Change |
|------|--------|
| `config.yaml` | `phase_skip_rules` becomes a default seed, documented as such |
| `orchestration-rules.md` | New Rule PLAN-1: an approved execution plan overrides tier defaults |
| Transition table | Gains Gate 0 |
| `_praxis-output/planning/` | New artifact: `execution-plan.md` |
| `_praxis/extensions/` | New directory |
| `engine route` | Reads the approved plan first, falls back to tier defaults |
| `engine doctor` | Checks that every skipped phase in an approved plan carries a justification |

---

## Risk

The obvious failure mode is that the justification becomes a formality — a plan that skips eight
phases with "not needed" in every row, rubber-stamped. Three mitigations, none of them perfect:

- Departures from the tier default require evidence — a file path or an artifact reference —
  not just prose. `doctor` can check that the evidence field is non-empty and that referenced
  paths exist.
- The plan is a versioned artifact and `phases_skipped` is a span attribute, so a pattern of
  over-skipping is a query rather than a habit nobody notices.
- Cycles whose skipped phases correlate with later gate failures surface in the Learn step —
  which is the loop doing exactly what it exists for.

This does not make bad plans impossible. It makes them legible, which is the most a framework
can honestly offer.

---

## Decisions

### D-0034 · An approved execution plan replaces fixed tier skipping — accepted · 2026-08-06
**Context** — `phase_skip_rules` decides rigour by table. It cannot distinguish an L2 project in a
familiar domain from an L2 project in one nobody has worked in, and a skip driven by a table leaves
no trace. Fixed rigour fails in both directions: applied where unneeded it is ceremony teams route
around; skipped where it was needed nobody notices.
**Decision** — `engine plan` computes the tier default as a *seed*; the agent proposes per-phase
departures with stated evidence; the plan is written to `execution-plan.md` and approved by a human
at **Gate 0** before anything runs. `engine route` then follows the approved plan.
**Rejected** — (a) keeping fixed tier rules and tuning the tiers: it makes the table more accurate
without making any individual decision visible; (b) letting the agent skip phases at will without
an approved artifact: that is the same silence with less predictability.
**Consequences** — work can be skipped but not skipped silently, and over-skipping becomes
detectable in telemetry. Against it: every cycle gains a human approval before it starts, which is
friction on exactly the small tasks that least tolerate it — mitigated only by the plan being
mostly pre-filled, never by making Gate 0 optional.

### D-0035 · The profile answers "can we"; the extension answers "should we, here" — accepted · 2026-08-06
**Context** — `toolchain-profile.yaml` and `_praxis/extensions/` overlap by name. Two artifacts
appearing to govern one concept is the defect class the refoundation spent its time removing.
**Decision** — they answer different questions with different lifetimes. The profile is per project
and declares tool and threshold; the extension is per cycle and declares applicability with a
justification. An extension cannot be opted into when its profile entry is `skipped_env`, and
`engine plan` rejects that combination at Gate 0.
**Rejected** — merging them into one file: it forces a per-project concern (is the tool installed)
and a per-cycle concern (does this story need it) into one lifetime, so either tool configuration
gets re-decided every cycle or applicability gets frozen at setup.
**Consequences** — the two questions stay separable and the impossible combination is caught before
the cycle starts rather than at Gate 8. Against it: two files a reader must understand together,
which is why the distinction is stated in both documents rather than in one.

### D-0036 · An opted-in extension is blocking; the always-on core has no opt-in file — accepted · 2026-08-06
**Context** — uniform governance is how governance gets ignored: every project receiving the full
four-domain security review regardless of what it touches trains teams to skim. But per-cycle
choice, done badly, becomes a way to decline everything.
**Decision** — an extension with no opt-in file is always enforced and cannot be declined: no
secrets in source, no PII in logs, human approval before code generation, dependency scanning, and
architecture reasoning. Anything with an opt-in file is chosen per cycle, and once chosen its
checks are gate criteria rather than advice.
**Rejected** — (a) advisory extensions that report without blocking: an advisory check is a comment,
and the framework already has enough text nothing enforces; (b) making dependency scanning and
architecture opt-in for consistency with the rest: both fail silently until they are structural,
and both are cheap at any tier.
**Consequences** — rigour concentrates where it was chosen, and the floor cannot be argued away.
Against it: the framework now has a category of thing that looks configurable and is not, so the
always-on list must be named wherever opt-in is described or it reads as an inconsistency.

---

## Related

- [`deterministic-engine.md`](deterministic-engine.md) — `engine plan` and `engine route`
- [`guardrails.md`](guardrails.md) — the toolchain profile these extensions sit beside
- [`review-rubric.md`](review-rubric.md) — the two checks that are never opt-in
- [`pdcl-loop.md`](pdcl-loop.md) — the Plan step this specifies
- [`../phases.md`](../phases.md) — the tier system being softened
- [`../governance.md`](../governance.md) — the governance layer becoming opt-in
- [`../decisions.md`](../decisions.md) — global decision index
