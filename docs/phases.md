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
See [`../_praxis/helpers.md`](../_praxis/helpers.md) § Gate Verdict Schema, Rule VERDICT-WRITE-1.

**Gate criteria are evaluated by the model, not computed from tool output.** Two runs of the
same gate on the same artifacts can disagree. That is the single largest reason for
[`design/deterministic-engine.md`](design/deterministic-engine.md).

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

---

## Related

- [`architecture.md`](architecture.md) — the four layers and the artifact chain
- [`agents-and-commands.md`](agents-and-commands.md) — who runs each phase
- [`reasons-canvas.md`](reasons-canvas.md) — the Gate 6 artifact that binds Build
- [`../_praxis/governance/orchestration-rules.md`](../_praxis/governance/orchestration-rules.md) — transition table and reason codes
