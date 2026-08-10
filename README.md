# PRAXIS

> Spec-driven development for coding agents.
> Rules are enforced by tooling, not suggested by documents.

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-yellow.svg)](https://opensource.org/license/apache-2.0)
![Status](https://img.shields.io/badge/Status-research-orange.svg)

> ⚠️ **Status: personal research project.** Experimental, not used in production, not independently
> audited. Design decisions are documented and mechanisms are readable in the source; results are
> not third-party validated. Built on Gemini CLI, retired 2026-06-18 — migrating to two harnesses.

**praxis** (πρᾶξις) — action informed by reflection, reflection informed by action. Not an acronym.

## The problem

Coding agents follow rules while the context still contains them, and abandon them when it fills
up. A methodology written as documents is a set of warnings, not constraints — it holds exactly as
long as the model's attention does.

The second failure is subtler. When a generated implementation turns out wrong, the instinct is to
patch the code. The specification that produced it stays wrong, the next generation reproduces the
defect, and the spec drifts from the system until it is fiction.

The third is one most frameworks create: the same agent writes the code *and* the tests that judge
it, so softening a test is the cheapest way out of a failing loop. PRAXIS attacks all three — rules
attached to mechanisms that can refuse, the spec rather than the code as what you fix, and
judgement structurally separated from production.

## The approach

The lifecycle runs as **Plan → Do → Check → Learn** over ten phases, each with a quality gate.
Enforcement is layered, from methodology down to infrastructure:

| Layer | What it does |
|---|---|
| **1 · Methodology** | 10 phases, functional agents, artifact chain, five scale levels |
| **2 · Governance** | DORA capability map, four security domains (OWASP Web + LLM + Agentic, NIST AI RMF), Definition of Ready / Done |
| **3 · Infrastructure** | Harness policy, hooks, write scoping, sandboxing, secret redaction |
| **4 · Phase-contextual** | Approval mode and tool access change with the active phase |

**No model decides the sequence.** Routing is a lookup against a transition table keyed on
`(current phase, gate verdict, project level)`, in
[`orchestration-rules.md`](core/governance/orchestration-rules.md). An LLM asked to dispatch
other LLMs hallucinates routing and spends tokens deciding what should be a lookup. Agents never
invoke agents — they read artifacts.

**The specification is binding.** Stories produce a **REASONS Canvas** — Requirements, Entities,
Approach, Structure, Operations, Norms, Safeguards — approved by a human at Gate 6. Code is
generated from it and tests derive strictly from it; when a gate fails on a missing edge case, the
framework routes you to fix the canvas and regenerate. Patching code in place is forbidden.

## Status by layer

The framework is mid-rebuild. This table is the authority on what runs today.

| Capability | State | Notes |
|---|---|---|
| 10 phases, gates, artifact chain | **Works** | [`docs/phases.md`](docs/phases.md) |
| 16 functional agents, 41 commands | **Works** (Gemini CLI) | TOML commands; harness port pending |
| REASONS Canvas + SPDD sync rules | **Works** | [`docs/reasons-canvas.md`](docs/reasons-canvas.md) |
| Governance layer (OWASP ×3, NIST, ISTQB) | **Works** | Consumed just-in-time, not preloaded |
| Hooks: secret scan, audit, canvas events, drift · doc self-checks | **Works** | `.gemini/scripts/` · `python tools/check-docs.py` |
| State Engine — verdict persistence | **Partially wired** | `engine/state.py` is the sole writer of `status.yaml`, and no cycle calls it yet: the workflows still name the shell script, which the ladder retires |
| Routing determinism | **Partially wired** | A table lookup performed by the model, not by code |
| Harness adapters (Antigravity, Claude Code) | **In migration** | [`docs/design/harness-adapters.md`](docs/design/harness-adapters.md) |
| Deterministic engine (Python) | **Partially wired** | Config, workspace, state and the gate runner exist under `engine/`; verdict, doctor, route, plan, telemetry and drift are still [design](docs/design/deterministic-engine.md) |
| Guardrails: four test layers, computed maintainability, 5R review | **Designed, not built** | [`guardrails.md`](docs/design/guardrails.md) · [`review-rubric.md`](docs/design/review-rubric.md) |
| Telemetry (OTLP) and dashboard | **Designed, not built** | Prerequisite for any efficiency claim — [`observability.md`](docs/design/observability.md) |
| Guided mode — one command per cycle | **Designed, not built** | [`interaction-model.md`](docs/design/interaction-model.md) |
| Plan-Do-Check-Learn per cycle · adaptive plan | **Designed, not built** | [`pdcl-loop.md`](docs/design/pdcl-loop.md) · [`adaptive-plan.md`](docs/design/adaptive-plan.md) |
| Brownfield support (delta specs) | **Designed, not built** | [`brownfield.md`](docs/design/brownfield.md) |

Every design decision is recorded with its rejected alternatives and its costs in
[`docs/decisions.md`](docs/decisions.md).

## The core loop

```
PLAN    Discover · Plan · Validate · Architect · Design · Stories  →  approved canvas
DO      Build                                                      →  code from canvas §O
CHECK   Test · Review                                              →  gate verdicts + reason codes
LEARN   Retro                                                      →  what the failures taught
```

Learn runs once per sprint today, and only at levels 3 and above. It is being made to run every
cycle — the inputs are already machine-readable, so aggregating them is a query, not a ceremony.

## What a cycle looks like today

A medium feature — level 2, so Discover, Design and Retro are skipped.

```bash
/task:classify "add rate limiting to the public API"   # → Level 2 · entry: /plan:brief
/plan:brief                # → planning/brief.md
/validate:requirements     # atomic · INVEST · complete · conflict-free. Gate 3
/architect:design          # → architecture.md + ADRs.  readiness → Gate 4 ≥90%
/stories:breakdown         # → a REASONS Canvas per story. Gate 6 is YOUR signature;
                           #   nothing generates code until you sign
/build:story STORY-003     # from canvas §Operations only. Gate 7: compile · lint · type ·
                           #   complexity ≤10 · ≤500 lines · full suite green
/test:generate STORY-003   # cases from §R/§O/§Safeguards. Gate 8: coverage 80/70
```

When Gate 7 fails on an edge case missing from Safeguards, the engine routes to
`/spdd:prompt-update STORY-003`: amend the canvas, re-approve, regenerate. Drifting is what fails
the gate. **Those are eight typed commands for a route the engine already computes** — the friction
guided mode removes in [`docs/design/interaction-model.md`](docs/design/interaction-model.md).

## Install

```bash
cp -r PRAXIS_Framework/{core,engine,.gemini,.agents} my-project/
cp PRAXIS_Framework/{AGENTS.md,GEMINI.md} my-project/
cd my-project && python -m engine.state && gemini --checkpointing
/project:setup      # fills context templates
/project:verify     # checks for unfilled placeholders
```

Requires Python ≥3.12, PyYAML and Git ≥2.30. `yq` (Unix) or `powershell-yaml` (Windows) is needed
by the current verdict writer; the engine removes that. Toolchain: [`pyproject.toml`](pyproject.toml).

## Design decisions

**Enforce, don't advise** — every rule should have a mechanism that can refuse; rules that can only
be advised are marked `[advisory]`. **Load only what you need** — each phase reads its predecessor's
output, not the project history. **Sub-promise** — describe the mechanism, don't adjective the
quality; no self-assigned scores appear anywhere in this repository.

**Determinism is the principal efficiency mechanism.** Every decision moved from the model into
code saves twice: the tokens not spent deciding, and — usually larger — the agentic loop not re-run
because the model answered differently than last time. So "where can this be deterministic?" is an
efficiency question before it is a correctness question. **None of it is measured, and that now has
a deadline** — the benchmark below. Until then, treat every efficiency statement here as a claim
about the design; see [`docs/green-and-efficiency.md`](docs/green-and-efficiency.md).

**The framework runs its own guardrails**, at the critical-path thresholds it publishes: Ruff
strict, `mypy --strict`, complexity checked by two implementations, dependency scanning, 90%
coverage. That gate is red today because the engine has no tests yet — the honest state to be in.

## Known limitations

- **The verdict writer was never invoked.** No hook called it, no command called it, and agents were
  forbidden from writing those keys — so gate state stayed `unknown` and routing stalled. The
  invocation contract is now documented; reliability requires the engine.
- **Gate criteria are judged, not computed**, so two runs of the same gate on the same artifacts can
  disagree. **`BATCH_LIMIT_EXCEEDED` exists as a reason code and nothing computes it.**
- **The same agent writes the code and the tests that judge it.** Layer separation is a `Scope`
  line nothing enforces — and it overlaps: `src/**` contains `src/*.test.ts`.
- **An L2 cycle costs eight typed commands** for a route the engine already computes.
- **Greenfield-shaped.** The pipeline starts at Discover; there is no persistent record of what an
  existing system already does. **No independent validation** — one author, no external users.

## Where this is going, and how it gets judged

Eight tracks: harness adapters → deterministic engine → guardrails and review → observability →
interaction model → per-cycle Plan-Do-Check-Learn → adaptive execution plans → brownfield delta
specs. Rationale in [`docs/roadmap.md`](docs/roadmap.md); order, MVP slice and the surface
consolidation — 41 commands to 19, 16 agents to 12, five a user must know — in [`docs/mvp.md`](docs/mvp.md).

**The MVP is not accepted because it runs.** It is measured against a lightweight baseline on the
same task, scored on cost, wall-clock, quality and survivability. If PRAXIS costs more than 1.5×
for less than +0.5 of quality, it has failed and scope gets cut. That criterion exists because a
comparable heavyweight framework benchmarked at more than twice the cost for +0.3 of quality:
heavier bought documentation, not better software. Nothing here is exempt from disproving it.

## Documentation

**Start with [Decisions](docs/decisions.md)** — every design choice, its rejected alternatives and
its costs. Then [Architecture](docs/architecture.md) · [Phases](docs/phases.md) ·
[Agents and commands](docs/agents-and-commands.md) · [REASONS Canvas](docs/reasons-canvas.md) ·
[SPDD](docs/spdd.md) · [Governance](docs/governance.md) · [Efficiency](docs/green-and-efficiency.md) ·
[Builder](docs/builders.md) · [Roadmap](docs/roadmap.md) · [MVP](docs/mvp.md) ·
[Design docs](docs/design/) · [Reference](docs/reference/)

## Lineage — a synthesis, with the borrowings named rather than absorbed

- **[SPDD](https://martinfowler.com/articles/structured-prompt-driven.html)** (Zhang & Xia) — the
  spine: the structured prompt as a versioned artifact (the REASONS Canvas), HA skills as Gate 6
  criteria, Sync-not-Handoff.
- **[BMAD Method](https://bmad-method.org)** (MIT) — five scale levels, the Builder, token-optimised
  helpers, functional rather than persona agents. BMAD is a trademark of BMad Code, LLC.
- **[AI-DLC](https://github.com/awslabs/aidlc-workflows)** (AWS) — the cycle rather than the sprint,
  the execution plan that states what it skips and why, opt-in blocking extensions.
- **[OpenSpec](https://github.com/Fission-AI/OpenSpec)** — current-behaviour specs versus change
  proposals, and delta specs. **Not previously an influence** — earlier docs listed it in error.
- **Robert C. Martin's guardrails** — reduced human review as a *consequence* of strict automated
  constraints. **4R + architecture** — the review rubric. **MITRE ATLAS** — adversary techniques.
  **OpenTelemetry** · **Refactoring Guru** · **Working Backwards** · **IEEE 830 + INVEST** ·
  **ISTQB**.

## License and responsibility

Apache-2.0. See [LICENSE](LICENSE). Provided as is, without warranty. PRAXIS does not guarantee
bug-free code, secure systems, production readiness or regulatory compliance; its gates are
structural aids, not certifications. **The human operator is responsible for reviewing, validating
and approving every AI-generated artifact before use.** The safety mechanisms reduce risk; they do
not eliminate it. Referencing a standard is not compliance with it. PRAXIS is not affiliated with,
endorsed by or sponsored by Google, Anthropic, OWASP, NIST, DORA, ISTQB, W3C, MITRE, AWS, or any
other organisation named here.
