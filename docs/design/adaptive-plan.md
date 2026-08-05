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
| Test | run | run | — | — |
| Review | run | run | — | — |
| Retro | skip | skip | Cycle-level Learn covers this at L2 | `learn/ledger.yaml` |

## Extensions
| Extension | Opted in | Why |
|---|---|---|
| security/baseline | **yes** | Handles money movement |
| testing/property-based | yes | Reconciliation arithmetic is invariant-heavy |
| resiliency/baseline | no | Single-node batch job, no availability requirement |
```

Plus a Mermaid diagram of the route, because the shape of a pipeline is read faster than a
table.

### 4. Human approval is Gate 0

The plan is approved before any phase runs. The approval is recorded in the artifact's
frontmatter, exactly as canvas approval is recorded at Gate 6.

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
  testing/property-based/
  resiliency/baseline/
  accessibility/wcag-aa/
```

Two rules that make this work rather than becoming a way to opt out of everything:

1. **An extension with no opt-in file is always enforced.** The non-negotiable core — no
   secrets in source, no PII in logs, human approval before code generation — has no opt-in
   file and cannot be declined.
2. **Once opted in, an extension is blocking.** Its checks are gate criteria, not advice. The
   choice happens at the start of the cycle; after that the constraint is real.

This maps onto machinery that already exists: `green_enforcement`, `refactoring_mode` and
`observability_enforcement` in `config.yaml` are already per-project enforcement switches. The
change is moving them from a config file nobody revisits to a decision made per cycle, recorded
with a reason.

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
- The plan is a versioned artifact, so a pattern of over-skipping is visible in the ledger
  rather than invisible in habit.
- Cycles whose skipped phases correlate with later gate failures surface in the Learn step —
  which is the loop doing exactly what it exists for.

This does not make bad plans impossible. It makes them legible, which is the most a framework
can honestly offer.

---

## Related

- [`deterministic-engine.md`](deterministic-engine.md) — `engine plan` and `engine route`
- [`pdcl-loop.md`](pdcl-loop.md) — the Plan step this specifies
- [`../phases.md`](../phases.md) — the tier system being softened
- [`../governance.md`](../governance.md) — the governance layer becoming opt-in
