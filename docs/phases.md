# The 10 Phases

```
 DISCOVER → PLAN → VALIDATE → ARCHITECT → DESIGN →
 STORIES → BUILD → TEST → REVIEW → RETRO
```

Every phase has a quality gate. Passing a gate creates a checkpoint. Failing one sets the phase
to `blocked` and clears the routing recommendation — the engine does not advance past a blocked
phase (Rule VERDICT-1).

The ten phases are also the macro arrangement of the Plan-Do-Check-Learn loop that defines the
framework; see [`design/pdcl-loop.md`](design/pdcl-loop.md) for how they group and why the loop
is being made to run at cycle level as well as sprint level.

---

## Phases and gates

| # | Phase | Goal | Lead agent | Key commands | Gate criteria |
|---|-------|------|-----------|-------------|---------------|
| 1 | **Discover** | Understand the problem space | Analyst | `/discover:brainstorm`, `/discover:research`, `/discover:domain` | Problem articulated, users identified, competitors mapped |
| 2 | **Plan** | Define requirements and scope | Product Manager | `/plan:brief`, `/plan:prd`, `/plan:prfaq` | All functional requirements have acceptance criteria; NFRs measurable; MoSCoW complete |
| 3 | **Validate** | Verify requirement quality | Validator | `/validate:requirements` | Atomic, INVEST-compliant, complete, conflict-free |
| 4 | **Architect** | Design technical architecture | Architect | `/architect:design`, `/architect:readiness` | Readiness score ≥ 90% across 7 dimensions |
| 5 | **Design** | Define the user experience | UX Designer | `/design:ux` | All flows covered, WCAG documented, states enumerated |
| 6 | **Stories** | Break into implementable stories | Scrum Master | `/stories:breakdown`, `/stories:sprint` | All requirements traced; REASONS Canvas approved (HITL, HA skills met) |
| 7 | **Build** | Implement the code | Backend / Frontend Developer | `/build:story`, `/build:quick`, `/build:spec` | Compiles; format + lint + type + complexity pass; full project test suite passes; ≤500 lines |
| 8 | **Test** | Generate and run tests | Test Engineer | `/test:generate`, `/test:gherkin`, … | Full suite passes; coverage ≥80% lines / ≥70% branches; ISTQB techniques applied |
| 9 | **Review** | Final quality and security gate | Security / Accessibility / Docs reviewers | `/review:security`, `/review:accessibility`, `/review:docs`, `/review:observability` | Zero Critical/High security findings; zero A/AA accessibility violations; docs complete |
| 10 | **Retro** | Capture learning and churn metrics | Process Analyst | `/retro:run`, `/retro:course-correct` | Three retro outputs created |

**How verdicts are recorded.** The agent computes the verdict; the verdict-writer script
persists it. The writer is argument-driven and invoked explicitly at the end of each
gate-bearing workflow — it is not a hook, because a tool-event hook cannot know which gate ran.
See [`../_praxis/helpers.md`](../_praxis/helpers.md) § Gate Verdict Schema, Rule VERDICT-WRITE-1,
and [D-0029](decisions.md).

**Gate criteria are evaluated by the model, not computed from tool output.** Two runs of the
same gate on the same artifacts can disagree. That is the single largest reason for
[`design/deterministic-engine.md`](design/deterministic-engine.md).

---

## What changes in v2

**Designed, not built.** The ten phases stay; four gates change shape. Each row cites the decision
that governs it rather than restating the reasoning — that is what the register is for.

| Change | Phase | Decision |
|---|---|---|
| **Gate 0 appears before Phase 1.** The tier default becomes a seed for a per-phase proposal with evidence. Always recorded; blocks only when the plan departs from the default | before 1 | [D-0034](decisions.md) · [D-0041](decisions.md) |
| **Acceptance tests are compiled at Gate 6, not written at Phase 8.** `engine compile-acceptance` parses canvas §R into `.feature` files with no model involved, before any code exists | **6**, was 8 | [D-0006](decisions.md) |
| **Gate 6 becomes a hard floor at L2 and above.** Not configurable by autonomy level: the acceptance suite is compiled from what is signed here | 6 | [D-0041](decisions.md) |
| **Gate 7 gains computed maintainability** — formatting, lint, types, cyclomatic *and cognitive* complexity, duplication. They stop being DoD checkboxes and become verdicts | 7 | [D-0009](decisions.md) |
| **Gate 8 splits.** `8a` is computed — suite, coverage, mutation score, acceptance scenarios, property-based presence. `8b` is a chartered human exploratory session, and it cannot start until 8a is green | 8 | [D-0027](decisions.md) |
| **Gate 9 is structured by the 5R rubric** — Architecture, Risk, Readability, Reliability, Resilience, plus Consistency — across three reviewers, with verified `file:line` evidence and an adversarial refutation pass | 9 | [D-0011](decisions.md) · [D-0013](decisions.md) |
| **Phase 10's ledger becomes a projection over telemetry**, and the Learn step also runs per cycle rather than only per sprint | 10 | [D-0031](decisions.md) · [D-0017](decisions.md) |
| **Every gate reports one of three states** — `pass`/`fail`, `report`, `skipped_env` — and a gate never silently disappears from the record | all | [D-0008](decisions.md) |

### Why the Gherkin move is not a scheduling tweak

Today [`../_praxis/workflows/test/specialized/gherkin-scenarios.md`](../_praxis/workflows/test/specialized/gherkin-scenarios.md)
has a **model write** the acceptance scenarios in Phase 8, three phases after a human approved the
criteria they come from. The same loop that writes the code phrases the standard it is judged by.

Compiling at Gate 6 corrects an inversion of authority, not a calendar. And it has a limit worth
stating: a suite compiled from the specification cannot detect that the specification was wrong.
That is what Gate 8b is for — the only validation step in the framework, as opposed to
verification. See [`design/guardrails.md`](design/guardrails.md) § Layer 4.

---

## Phase 3 — the validation pipeline

Phase 3 runs five checks on requirements before any architecture work begins.

| Step | Gate | Criteria |
|------|------|----------|
| 0 | Granularity | Requirements are atomic; no compound statements |
| 1 | INVEST + IEEE 830 | Independent, Negotiable, Valuable, Estimable, Small, Testable — and unambiguous, complete, consistent |
| 2 | Completeness | All entities exist; every flow has a happy path and an error path; NFRs measurable |
| 2.1 | Conflict resolution | No contradictions between requirements |
| 3 | What / Where / Why | Every requirement states what it does, where it lives, why it exists |

---

## Scale adaptation — five levels

Not every project needs all ten phases. The level determines which run.

| Level | Scope | Typical work | Phases that run | Entry command |
|-------|-------|--------------|-----------------|---------------|
| **0** Micro | 1 file | Bug fix, hotfix | Plan, Build, Test | `/build:quick {desc}` |
| **1** Small | ≤3 files | Single feature | Plan, Build, Test, Review | `/build:spec {desc}` |
| **2** Medium | ≤10 files | Feature set | Plan, Validate, Architect, Stories, Build, Test, Review | `/plan:brief` |
| **3** Large | ≤40 files | System increment | All ten | `/discover:research` |
| **4** Enterprise | >40 files | Full product | All ten + sprint planning + performance testing | `/plan:prfaq` |

`/task:classify {description}` determines the level and entry command before work starts.

### Where skips are defined

`_praxis/config.yaml` → `project.phase_skip_rules` is the **single source of truth**. The
transition table consults it; it never invents skip decisions (Rule TIER-1). The skip sets are
derived from the gate applicability matrix:

| Level | Gates that apply | Phases skipped |
|---|---|---|
| L0 | 7, 8 | discover, validate, architect, design, stories, review, retro |
| L1 | 2, 7, 8, 9 | discover, validate, architect, design, stories, retro |
| L2 | 2, 3, 4, 6, 7, 8, 9 | discover, design, retro |
| L3, L4 | all ten | — |

**Where this is going.** Fixed skip rules per tier are rigour applied blind. The planned
replacement keeps the tier as the deterministic seed of a *proposal*, which the agent justifies
per phase and a human approves as an auditable artifact — so work can be skipped, but never
silently. See [`design/adaptive-plan.md`](design/adaptive-plan.md).

**And the criterion that will move these defaults.** A phase earns its place when something
computes against its output or a human genuinely reads it. Prose written by one model for another
to read is cost without verifiable benefit — measured, not asserted: a comparable heavyweight
framework cost more than twice a lightweight one for +0.3 of quality. At L2 the canvas's §A, §S and
§E already state, in compiled form, what an architecture document states as prose. See
[D-0043](decisions.md) and [`design/interaction-model.md`](design/interaction-model.md).

### How many commands a user types

Zero of these phase commands, in the default mode. `engine route` computes the next step and the
loop executes it, stopping at blocking gates; the user types one command with an intent. The phase
commands remain available for expert mode, one per phase, running the identical transitions. See
[D-0040](decisions.md).

---

## Related

- [`decisions.md`](decisions.md) — why each of these changes was made, and what was rejected
- [`architecture.md`](architecture.md) — the four layers and the artifact chain
- [`agents-and-commands.md`](agents-and-commands.md) — who runs each phase
- [`reasons-canvas.md`](reasons-canvas.md) — the Gate 6 artifact that binds Build
- [`design/interaction-model.md`](design/interaction-model.md) — how a human drives all of this
- [`../_praxis/governance/orchestration-rules.md`](../_praxis/governance/orchestration-rules.md) — transition table and reason codes
