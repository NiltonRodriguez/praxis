# PRAXIS

> Spec-driven development for coding agents.
> Rules are enforced by tooling, not suggested by documents.

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-yellow.svg)](https://opensource.org/license/apache-2.0)
![Status](https://img.shields.io/badge/Status-research-orange.svg)

> ⚠️ **Status: personal research project.** Experimental, not used in production, not
> independently audited. The design decisions are documented and the mechanisms are readable in
> the source; the results are not third-party validated. Built and tested on Gemini CLI, which
> Google retired on 2026-06-18 — migration to Antigravity CLI is in progress.

**praxis** (πρᾶξις) — action informed by reflection, and reflection informed by action. Not an acronym.

---

## The problem

Coding agents follow rules while the context still contains them, and abandon them when it fills
up. A methodology written as documents is a set of warnings, not constraints — it holds exactly as
long as the model's attention does.

The second failure is subtler. When a generated implementation turns out wrong, the instinct is to
patch the code. The specification that produced it stays wrong, so the next generation reproduces
the defect, and the spec drifts from the system until it is fiction. PRAXIS attacks both: every
rule is attached to a mechanism that can refuse, and the specification — not the code — is what
you fix when reality disagrees.

## The approach

The lifecycle runs as **Plan → Do → Check → Learn** over ten phases, each with a quality gate.
Enforcement is layered, from methodology down to infrastructure:

| Layer | What it does |
|---|---|
| **1 · Methodology** | 10 phases, 16 functional agents, 41 commands, artifact chain, five scale levels |
| **2 · Governance** | DORA capability map, four security domains (OWASP Web + LLM + Agentic, NIST AI RMF), Definition of Ready / Done |
| **3 · Infrastructure** | `settings.json` policy, hooks, sandboxing, checkpointing, secret redaction |
| **4 · Phase-contextual** | Approval mode and tool access change with the active phase |

**There is no orchestrator agent.** Routing is a lookup against a transition table keyed on
`(current phase, gate verdict, project level)`, in
[`orchestration-rules.md`](_praxis/governance/orchestration-rules.md). An LLM asked to dispatch
other LLMs hallucinates routing, drifts from its role, and spends tokens deciding what should be a
lookup. v1.0 had that problem; v1.1 made routing a table. Agents never invoke agents — they read
artifacts.

**The specification is binding.** Stories produce a **REASONS Canvas** — Requirements, Entities,
Approach, Structure, Operations, Norms, Safeguards — approved by a human at Gate 6. Code is
generated from it, tests derive strictly from it, and when a gate fails on a missing edge case the
framework routes you to fix the canvas and regenerate. Patching code in place is forbidden.

## Status by layer

The framework is mid-rebuild. This table is the authority on what runs today.

| Capability | State | Notes |
|---|---|---|
| 10 phases, gates, artifact chain | **Works** | [`docs/phases.md`](docs/phases.md) |
| 16 functional agents, 41 commands | **Works** (Gemini CLI) | TOML commands; Antigravity port pending |
| REASONS Canvas + SPDD sync rules | **Works** | [`docs/reasons-canvas.md`](docs/reasons-canvas.md) |
| Governance layer (OWASP ×3, NIST, ISTQB) | **Works** | Reference material consumed just-in-time |
| Hooks: secret scan, audit, canvas events, drift | **Works** | `.gemini/scripts/` |
| State Engine — verdict persistence | **Partially wired** | The writer is argument-driven and was never invoked. Invocation is now contracted in [`helpers.md`](_praxis/helpers.md); reliability needs the engine |
| Routing determinism | **Partially wired** | A table lookup performed by the model, not by code |
| Antigravity CLI support | **In migration** | [`docs/design/antigravity-migration.md`](docs/design/antigravity-migration.md) |
| Deterministic engine (Python) | **Designed, not built** | [`docs/design/deterministic-engine.md`](docs/design/deterministic-engine.md) |
| Plan-Do-Check-Learn per cycle | **Designed, not built** | [`docs/design/pdcl-loop.md`](docs/design/pdcl-loop.md) |
| Cost / token / retry ledger | **Designed, not built** | Prerequisite for any efficiency claim — [`docs/design/deterministic-engine.md`](docs/design/deterministic-engine.md) |
| Adaptive execution plan | **Designed, not built** | [`docs/design/adaptive-plan.md`](docs/design/adaptive-plan.md) |
| Brownfield support (delta specs) | **Designed, not built** | [`docs/design/brownfield.md`](docs/design/brownfield.md) |

## The core loop

```
PLAN    Discover · Plan · Validate · Architect · Design · Stories  →  approved canvas
DO      Build                                                      →  code from canvas §O
CHECK   Test · Review                                              →  gate verdicts + reason codes
LEARN   Retro                                                      →  what the failures taught
```

Today Learn runs once per sprint, and only at levels 3 and above. It is being made to run every
cycle: reason codes, canvas events and gate attempt counts are already machine-readable, so
aggregating them costs a script invocation rather than a retrospective. Patterns that cross a
threshold load as context into the next Plan.

## What using it looks like

A medium feature — level 2, so Discover, Design and Retro are skipped.

```bash
/task:classify "add rate limiting to the public API"    # → Level 2 · entry: /plan:brief
/plan:brief                # → _praxis-output/planning/brief.md
/validate:requirements     # atomic · INVEST · complete · conflict-free · what/where/why
                           #   Gate 3 must pass before architecture starts
/architect:design          # → architecture.md + ADRs
/architect:readiness       # Gate 4 blocks below 90%
/stories:breakdown         # → stories, each with a REASONS Canvas. Gate 6 is YOUR
                           #   approval signature — nothing generates code until you sign
/build:story STORY-003     # generates from canvas §Operations only. Gate 7: compile ·
                           #   lint · type · complexity ≤10 · ≤500 lines · full suite green
/test:generate STORY-003   # cases derived from §R/§O/§Safeguards — improvisation forbidden
                           #   Gate 8: coverage ≥80% lines / ≥70% branches
```

When Gate 7 fails because an edge case was missing from Safeguards, the engine does not tell you to
patch the code — it routes to `/spdd:prompt-update STORY-003`, you amend the canvas, re-approve,
and `/build:story` regenerates. Spec and code cannot drift apart, because drifting is the thing
that fails the gate. `/status` reports where you are; `/praxis:next` prints the next command.

## Install

```bash
cp -r PRAXIS_Framework/{_praxis,_praxis-output,.gemini,.agents} my-project/
cp PRAXIS_Framework/{AGENTS.md,GEMINI.md} my-project/
cd my-project && gemini --checkpointing
/project:setup      # fills context templates
/project:verify     # checks for unfilled placeholders
```

Requires Python ≥3.9 for the hooks and Git ≥2.30. Docker optional for sandboxing. `yq` (Unix) or
`powershell-yaml` (Windows) is required by the verdict writer.

## Design decisions

**Enforce, don't advise** — every rule should have a mechanism that can refuse; rules that can only
be advised are marked `[advisory]` rather than dressed up as controls. **Load only what you need** —
each phase reads its predecessor's output, not the project history. **Sub-promise** — describe the
mechanism, don't adjective the quality. No self-assigned scores appear anywhere in this repository;
the DORA alignment map lists mechanisms and file paths instead.

**Determinism is the principal efficiency mechanism.** Every decision moved from the model into
code saves twice: the tokens not spent deciding, and — usually larger — the agentic loop not re-run
because the model answered differently than last time. So "where can this be deterministic?" is an
efficiency question before it is a correctness question. Structural limits that exist today:
≤500-line batches, JIT context loading, the artifact chain, phase skipping, a zero-token audit path.

**None of that is measured.** PRAXIS records stories, coverage, findings and gate outcomes — no
tokens, no cost, no retries. Structural prevention is a design argument, not a number, and a
framework that claims efficiency while measuring nothing is asking to be taken on faith. The cost
ledger is the fix; until it ships, treat every efficiency statement here as a claim about the
design. See [`docs/green-and-efficiency.md`](docs/green-and-efficiency.md).

## Known limitations

- **The verdict writer was never invoked.** No hook called it, no command called it, and agents were
  forbidden from writing those keys — so gate state stayed `unknown` and routing stalled. The
  invocation contract is now documented; reliability requires the engine.
- **Gate criteria are judged, not computed.** Coverage numbers and exit codes are compared by a
  model, so two runs of the same gate on the same artifacts can disagree.
- **Phase-contextual approval modes are prompt-based.** Gemini CLI has no per-command
  `settings.json` switching, so Layer 4's real enforcement strength is Layer 1's.
- **`BATCH_LIMIT_EXCEEDED` exists as a reason code and nothing computes it.**
- **Greenfield-shaped.** The pipeline starts at Discover; there is no persistent record of what an
  existing system already does.
- **No independent validation.** One author, no external users, no audit.

## Where this is going

Five tracks: Antigravity migration → deterministic engine → adaptive execution plans → per-cycle
Plan-Do-Check-Learn → brownfield delta specs. Rationale in [`docs/roadmap.md`](docs/roadmap.md);
execution order, the MVP slice of each, and the surface consolidation the migration carries —
41 commands to 17, 16 agents to 11, gates unchanged — in [`docs/mvp.md`](docs/mvp.md).

## Documentation

[Architecture](docs/architecture.md) · [The 10 phases](docs/phases.md) ·
[Agents and commands](docs/agents-and-commands.md) · [REASONS Canvas](docs/reasons-canvas.md) ·
[SPDD](docs/spdd.md) · [Governance and security](docs/governance.md) ·
[Efficiency and sustainability](docs/green-and-efficiency.md) · [Builder system](docs/builders.md) ·
[Roadmap](docs/roadmap.md) · [MVP plan](docs/mvp.md) · [Design docs](docs/design/) · [Reference](docs/reference/)

## Lineage — a synthesis, with the borrowings named rather than absorbed

- **[SPDD](https://martinfowler.com/articles/structured-prompt-driven.html)** (Zhang & Xia) — the spine
  of v1.1: the structured prompt as a versioned artifact (the REASONS Canvas), the HA skills as Gate 6
  criteria, Sync-not-Handoff.
- **[BMAD Method](https://bmad-method.org)** (BMad Code Organization, MIT) — five scale levels, the
  Builder module, token-optimised shared helpers, functional rather than persona agents, YAML
  persistent state. BMAD and BMAD-METHOD are trademarks of BMad Code, LLC.
- **[AI-DLC](https://github.com/awslabs/aidlc-workflows)** (AWS) — the cycle rather than the sprint,
  the execution plan that states what it skips and why, opt-in blocking extensions. In progress.
- **[OpenSpec](https://github.com/Fission-AI/OpenSpec)** — current-behaviour specs versus change
  proposals, and delta specs. **Not previously an influence** — earlier documentation listed it in
  error. Being adopted deliberately now, for brownfield support.
- **Refactoring Guru** — smells and techniques. **Working Backwards** — the PRFAQ. **IEEE 830 +
  INVEST** — the validation pipeline. **ISTQB** — risk-based test design.

## License and responsibility

Apache-2.0. See [LICENSE](LICENSE). Provided as is, without warranty. PRAXIS does not guarantee
bug-free code, secure systems, production readiness, or regulatory compliance; its gates and controls
are structural aids, not certifications. **The human operator is responsible for reviewing, validating
and approving every AI-generated artifact before use.** The safety mechanisms — approval gates,
blast-radius analysis, spec traceability, anti-regression — reduce risk; they do not eliminate it.

Referencing a standard is not compliance with it. PRAXIS is not affiliated with, endorsed by, or
sponsored by Google, OWASP, NIST, DORA, ISTQB, W3C, AWS, or any other organisation named here.
