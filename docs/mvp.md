# MVP Roadmap

> **What this document is.** [`roadmap.md`](roadmap.md) states *what* v2 is and *why*, in
> dependency order. This document states *how much of it to build first, and in what order to
> type it.* It exists because the full v2 design is larger than one person should attempt in one
> pass, and because the framework's own history is the evidence: v1.1 shipped four enforcement
> layers and 7,500 lines of README with its central mechanism never wired up.
>
> Every phase below is documented at 100% and then cut to the slice that delivers most of its
> value. The cut is not a compromise — a track's MVP slice plus real use is worth more than the
> same track's full design plus none.

**Ordering constraint that overrides everything else:** every step must be verifiable when it is
written, not six steps later. The engine — and specifically `doctor` — is what makes that possible,
and it is the one component whose correctness depends on nothing else. So it lands before the
adapters, even though Gemini CLI is gone and that means nothing runs on a harness for a while. See
[§ Why the engine comes before the adapters](#why-the-engine-comes-before-the-adapters).

---

## The 20/80 at a glance

| Track | MVP slice — the 20% | Delivers | Deferred — the 80% |
|---|---|---|---|
| **0 · Engine** | `state`, `verdict`, **`doctor`**, `transitions.yaml` + `route` | State that is real; gates that are computed; consistency that is checked **before the rest is written** | `check-batch`, `validate-canvas`, `trace`, `specs-fold` |
| **1 · Migration** | Surface consolidated 41→19 and 16→12; `core/` + **two** adapters with the 10 skills of the L1/L2 path; `.gemini/` deleted | A framework that runs on two harnesses, on a surface worth maintaining | The other 9 skills, adapter polish |
| **2 · Interaction** | Guided mode; interjections routed into the spec | One typed command per cycle instead of eight | Unattended mode |
| **3 · Guardrails + review** | Four test layers, computed maintainability, 5R rubric | Quality that is verified rather than asserted | Recursive verification, ATLAS wiring |
| **4 · Observability** | `telemetry` + `dashboard` | Every claim in this repo becomes falsifiable | Phoenix / Langfuse recipes |
| **5 · Adaptive plan** | `engine plan` seed → `execution-plan.md` → Gate 0 → `route` honours it | Rigour that is chosen and attributed, not applied blind | Opt-in extensions, questions-in-files |
| **6 · PDCL** | Threshold aggregation + JIT feed-forward | Learning at every cycle, including L0/L1 which have none today | Sprint metrics, Process Analyst integration |
| **7 · Brownfield** | — nothing | — | All of it. Waits for Code Memory |

**MVP = 77% of v2.** The remaining 23% is listed and ordered in
[§ Full priority ladder](#full-priority-ladder), and gated on the benchmark.

---

## Phase 0 · Engine core

**Why first:** the engine is harness-neutral and testable standalone with pytest, so it is the one
phase whose correctness does not depend on anything else working. Every later phase consumes it —
and `doctor` in particular is what lets every later step be verified as it is written rather than
in retrospect. It also carries the framework's own test suite, which is what takes the coverage
gate in [D-0047](decisions.md) from red to green.

### The full scope

`state` · `verdict` · `doctor` · `route` + `transitions.yaml` · `check-batch` ·
`validate-canvas` · `drift` · `dashboard` · `trace` · `plan` · `specs-fold`

Full specification: [`design/deterministic-engine.md`](design/deterministic-engine.md).

### The MVP slice

**`state`, `verdict`, `doctor`, `route`.** Four commands.

| Command | Why it is in the MVP |
|---|---|
| `state` | Single writer for `status.yaml`. Everything else writes through it, so the format cannot drift between callers |
| `verdict` | Gates 7, 8 and 9 computed from coverage reports, exit codes and finding counts — plus per-gate attempt counting, which Phase 6 needs. This is what makes gate state real for the first time |
| `doctor` | Consistency becomes executable. It ships early on purpose: it is what stops the migration itself introducing new drift |
| `route` | `transitions.yaml` becomes the source; the Markdown becomes prose about it. This is the root fix for the class of contradiction where the transition table and `config.yaml` disagreed |

**Deferred and why:** `check-batch` matters but nothing depends on it. `validate-canvas` is
valuable and can wait for the canvas schema to settle under real use. `trace` and `specs-fold`
belong to later tracks. `drift` already exists as a working shell script — port it during
the migration and leave it alone.

Gates 1–5 stay judged by the model. They are judgements, and pretending otherwise would be the
same overclaiming in a new form. What changes is that the *comparison* against a threshold stops
being re-litigated: the model supplies a readiness score, the engine applies the ≥90.

> **Definition of done:** `engine doctor` exits clean on `master`, and a deliberately broken
> `config.yaml` makes it exit non-zero with the specific contradiction named.

---

## Phase 1 · Migration to two harnesses

**Why second, not first:** it is the hard blocker for *running* anything, and it is the cheapest
moment to clean the repository, because everything Gemini-specific is being replaced anyway rather
than carried forward. But its two central steps — the adapters — have an acceptance criterion only
`doctor` can check, so writing them before the engine means writing them unverified. The migration
starts at the first step of the ladder (`/task:classify`, `core/`) and resumes at step 8 once
`doctor` exists. See [§ Surface consolidation](#surface-consolidation) before porting
anything.

### The full scope

1. Fix the `/task:classify` promotion rule *before* porting it
2. `core/` — move `_praxis/` content unchanged
3. `engine/` skeleton — port the four Python hook scripts *(Phase 0)*
4. Retire the three `.sh`/`.ps1` pairs into single Python implementations
5. `adapters/antigravity/profile.yaml` — the generator emits `.agents/` from it
6. Port the command surface to Markdown skills — **19 skills, not 41** (see below)
7. `AGENTS.md` as canonical entry point; map `settings.json` governance to Antigravity settings
8. Delete `.gemini/`
9. Consolidate 6 hooks into the 5 Antigravity checkpoints
10. `adapters/gemini-cli/` frozen for reference

### The MVP slice

**Items 1, 2, 4, 5, 7, 8 in full — item 3 belongs to Phase 0. Item 6 cut to
10 skills. Item 9 folds into the hook consolidation; item 10 is dropped: `.gemini/`
is deleted, not frozen ([D-0022](decisions.md)).**

**Item 1 — fix classify first.** [`classify.md`](../core/workflows/task/classify.md#criteria)
used to read *"If ANY criterion matches a higher level, the task is classified at that higher
level."* That was a `max()` over six criteria where no criterion could ever lower the level.
Combined with *files affected > 40 → L4*, scaffolding a new project classified as Enterprise and
routed to `/plan:prfaq`. The framework asked you to write an Amazon press release to create
folders.

**What shipped at step 1** — the algorithm, its alternatives and the arithmetic are in
[`deterministic-engine.md`](design/deterministic-engine.md#classification-is-arithmetic-that-was-written-as-prose)
([D-0052](decisions.md), [D-0056](decisions.md)); this is the summary, not a second copy:

- The six criteria **split into two groups**, because they were never homogeneous. Size — files,
  dependencies, stories — takes the **median**; hazard — contract, schema, architecture — takes
  the **maximum**; the level is the greater of the two. A median over all six deflates risk,
  which is the expensive direction to be wrong in.
- Hazard measures **blast radius, not importance**, so a greenfield reads 0 on all three. An
  unanswered hazard question blocks instead of defaulting to 0.
- Generated, vendored and scaffolded files are excluded from the count, against the
  `generated_paths` list in `config.yaml`. A file nobody reasoned about is not evidence of
  complexity.
- *Reversibility* caps **size only**: work that can be discarded and redone in under an hour caps
  the size half at L1. It cannot talk a hazard down on its own.

The separate *"two or more criteria before promoting"* rule was **dropped rather than built** —
the median of three already is it. Twelve acceptance vectors pin the behaviour in
[`classify-vectors.yaml`](../core/workflows/task/classify-vectors.yaml).

Port it fixed. Porting the defect and fixing it afterwards means fixing it twice.

**Item 6 — only the L1/L2 path, against the consolidated surface.** Ten skills:

```
classify · plan · validate · architect · stories
build · test · review · status · spdd-update
```

That is a complete cycle end to end. The other nine consolidated skills — `discover`,
`design`, `refactor`, `learn`, `test-strategy`, `spdd-sync`, `help` — are real work but not
blocking work, and the observability project will not touch most of them.

**Item 8 — delete, do not archive.** `git tag v1.1.0` already preserves the entire Gemini
implementation at `16448d7`; `git checkout v1.1.0 -- .gemini/` retrieves it whenever needed.
Keeping a dead directory in the working tree is the opposite of the clarity this whole rewrite
was for. The scripts that still matter move to `engine/`; the governance content in
`settings.json` maps to Antigravity settings and is not lost.

> **Definition of done:** `agy` runs `/task-classify` through `/test-generate` on a throwaway
> repository, and `.gemini/` no longer exists on `master`.

---

## Phase 5 · Adaptive execution plan

**Why fifth:** it depends on `engine plan` and on `route`, and it is the phase that most directly
attacks analysis paralysis — the failure mode this framework has historically amplified rather
than prevented.

### The full scope

Deterministic tier seed · per-phase justification · `execution-plan.md` artifact with a Mermaid
route · Gate 0 · `route` honours the approved plan · opt-in governance extensions that become
blocking · structured multiple-choice questions written to files.

Full specification: [`design/adaptive-plan.md`](design/adaptive-plan.md).

### The MVP slice

**Seed → artifact → Gate 0 → routing honours it.** Extensions and questions-in-files deferred.

The mechanism in four steps:

1. `engine plan` computes the tier default from `phase_skip_rules`. No model.
2. The agent produces `_praxis-output/planning/execution-plan.md`: one row per phase with
   `run | skip`, **why**, and **evidence** — a file path or artifact reference, not prose.
3. Human approval is **Gate 0**, recorded in frontmatter exactly as canvas approval is at Gate 6.
4. `route` reads the approved plan, not the tier defaults.

Work can still be skipped. It can no longer be skipped silently, and a pattern of over-skipping
becomes visible in telemetry rather than invisible in habit.

**Why extensions are deferred:** opt-in governance is the right end state, but it is a
refactoring of the governance layer, and the governance layer is currently the healthiest part
of the framework. Doing it before the loop runs would be optimising the part that is not
broken.

**Why questions-in-files is deferred:** the saving is real but small at solo scale. It pays off
with a team.

> **Definition of done:** a scaffolding task classifies as L1, produces an execution plan that
> skips seven phases with evidence for each, and `route` never proposes a skipped phase.

---

## Phase 6 · Plan-Do-Check-Learn per cycle

**Why sixth:** it consumes `verdict`'s attempt counts and the telemetry, so it cannot precede the
engine. It closes the MVP because it is the step that makes the framework match its own name.

### The full scope

Cycle boundaries in state · `telemetry` per cycle · threshold configuration · lesson writing ·
`lessons.md` · JIT feed-forward into Plan · lesson closing rule · Process Analyst consuming the
ledger · sprint-level metrics.

Full specification: [`design/pdcl-loop.md`](design/pdcl-loop.md).

### The MVP slice

**Ledger, threshold aggregation, feed-forward, closing rule.** Process Analyst integration and
sprint metrics deferred.

One clarification worth stating plainly, because it changes what to expect: **the payoff is
cumulative, not immediate.** Within a single cycle, what prevents rework is SYNC-1 — fix the
canvas, regenerate — and that already exists. The Learn step is an append; it does not save the
cycle in progress. What it does is stop cycle N+1 repeating cycle N's mistake.

The stronger argument for building it is different: **L0 and L1 have no retrospective at all
today.** Below level 3 the framework never reflects. Per-cycle Learn does not improve reflection
at those tiers — it creates it, and those are the tiers most work actually lives in.

It is cheap because the data already exists and is machine-readable: `gates.*.reasons[].code`,
`canvas_events[]`, attempt counts. The ten reason codes are already a stable failure taxonomy —
the hard part of any learning system, already done and never aggregated. A model is involved
only when a threshold is crossed and a sentence needs writing.

**The closing rule is not optional.** A lesson stays open until its pattern stops appearing for
N consecutive cycles, then stops loading. Without it the JIT context grows without bound and the
framework accumulates advice nobody needs — a slower version of the problem it exists to solve.

> **Definition of done:** three consecutive cycles produce telemetry traces; a repeated reason code
> across them writes one lesson; that lesson appears in the next cycle's Plan context and stops
> appearing once the pattern clears.

---

## Phase 7 · Brownfield — deferred entirely

Not in the MVP, and the reason is better than sequencing.

**Code Memory is the brownfield engine.** Tree-sitter plus CozoDB is exactly the tooling for
generating the `specs/` bootstrap and for computing blast radius as a fact rather than an
estimate: structural parsing to extract capabilities and interfaces, datalog to answer *what
breaks if I touch this*. [`design/brownfield.md`](design/brownfield.md) describes a bootstrap
that "reads modules, public interfaces, schema and existing tests" — that is a description of
Code Memory.

Building brownfield support before Code Memory means building a weaker version of it twice.

Full scope, for when it arrives: `specs/` versus `changes/` · canvas sections gaining baseline
references · `specs-fold` at cycle close · bootstrap with everything inferred labelled
**unverified** · `/change:propose` entry point · Gate 6 requiring a capability reference.

---

## Surface consolidation

**41 commands → 19. 16 agents → 12. 10 phases → 10.**

Read before porting anything in Phase 0. Porting 41 TOML files to 41 skills locks in surface
area that the v2 design has already made redundant, and is *more* work than porting 17.

### The finding

The 41 commands total ~1,450 lines, averaging 35 each. Most are thin wrappers differing only in
which workflow they point at. Three concrete duplications:

- `/review:observability` is a 50-line command, and **"Observability Posture" is already the 8th
  dimension of the Code Reviewer**
  ([`code-reviewer.md`](../core/agents/code-reviewer.md#observability-posture)).
  The same check has two entry points and one of them is invisible from the other.
- `/build:quick` (69 lines), `/build:spec` (49) and `/build:story` (62) are 180 lines describing
  the same act — generate code from a spec — differentiated only by tier.
- `/plan:brief`, `/plan:prd` and `/plan:prfaq` are the same activity producing a
  tier-appropriate artifact.

### Why this falls out of the design rather than being arbitrary cutting

Two mechanisms already specified make most of the surface redundant:

**The adaptive execution plan kills the tier-variant commands.** `/build:quick|spec|story` exist
because the tier had to be encoded in the command name — there was nowhere else to put it. Once
`execution-plan.md` declares the tier and `route` honours it, one `/build` reads the tier from
state. Same for `/plan:*`. Three commands become one, and the tier stops being duplicated in two
places where it can disagree.

**Opt-in extensions kill the review-variant commands.** `/review:security`, `:accessibility`,
`:docs`, `:observability` and `/build:review` are five entry points into "review this and report
findings". One `/review` runs the dimensions the execution plan opted into. Security has no
opt-in file and is therefore always enforced.

### The consolidation

| From | To | Basis |
|---|---|---|
| `/build:quick` `:spec` `:story` | **`/build`** | Tier comes from the approved plan |
| `/plan:brief` `:prd` `:prfaq` | **`/plan`** | Artifact selected by tier |
| `/review:security` `:accessibility` `:docs` `:observability` `/build:review` | **`/review`** | Dimensions selected by opted-in extensions |
| `/test:generate` `:gherkin` `:performance` `:contract` `:data` | **`/test`** | Output kind selected by risk level — which is already how `qa-guidelines.md` selects techniques |
| `/test:strategy` | **`/test-strategy`** | Runs once per project, not per story. Stays separate |
| `/discover:brainstorm` `:research` `:domain` | **`/discover`** | Three modes of one activity |
| `/architect:design` `:readiness` | **`/architect`** | Readiness is the gate check of design, not a separate act |
| `/refactor:analyze` `:plan` | **`/refactor`** | Analysis without a plan is not actionable |
| `/retro:run` `:course-correct` | **`/learn`** | PDCL absorbs both; course correction is a Learn output |
| `/project:setup` `/project:verify` | **`engine init`, `engine doctor`** | Deterministic scaffolding and checking. Not model work |
| `/praxis:next` | **`engine route`** | Already meant to be a lookup |
| `/builder:create-agent` `:create-workflow` `:create-template` | **deferred** | See below |
| `/stories:sprint` | **deferred** | L4 only |
| `/classify` `/validate` `/design` `/stories` `/spdd-update` `/spdd-sync` `/status` `/help` | unchanged | Each does one thing nothing else does |

**Result — 19 skills:** `classify` · `discover` · `plan` · `validate` · `architect` · `design` ·
`stories` · `build` · `test` · `test-strategy` · `review` · `refactor` · `learn` · `spdd-update` ·
`spdd-sync` · `status` · `help`.

### Agents: 16 → 12

| Change | Basis |
|---|---|
| `backend-developer` + `frontend-developer` → **`developer`** | Identical process — read canvas §O, generate, emit verdict. What differs is the scope globs and which guidelines load JIT. That is a parameter, not an agent |
| `accessibility-checker` + `documentation-reviewer` → **dimensions 10 and 11 of `code-reviewer`** | They already are review dimensions in everything but file layout. The Code Reviewer goes from 9 dimensions to 11 — this adds coverage, it does not remove it |
| `project-setup` → **`engine init`** | Filling templates and initialising state is deterministic |
| `builder` → **deferred** | See below |

**Result — 12 agents:** analyst · product-manager · validator · architect · ux-designer ·
scrum-master · developer · test-engineer · security-reviewer · code-reviewer (11 dimensions) ·
process-analyst.

**Two merges deliberately not made**, because consolidation is not the goal — clarity is:

- **`security-reviewer` stays separate from `code-reviewer`.** Different threat model, different
  depth, four distinct OWASP/NIST domains, and findings that are always blocking regardless of
  enforcement mode. Folding it into a general review would dilute the one part of the governance
  layer that is unambiguously strong.
- **`validator` stays separate from `product-manager`.** You do not grade your own homework.
  Separating the author of requirements from their checker is the reason Gate 3 means anything.

### On the Builder

The Builder exists so that *teams* can extend the framework without forking it. There are no
teams and no external users. It is, precisely, **Speculative Generality** — a smell in the
framework's own catalogue ([`refactoring-guidelines.md`](../core/guidelines/refactoring-guidelines.md),
Dispensables).

It is deferred, not deleted: the three commands and the agent stay retrievable at `v1.1.0` and
come back the day a second person needs to extend this. Building extension points before anyone
extends anything is the same mistake as building enforcement layers before checking they were
wired up.

### Phases stay at 10

The phase count is not where the cost is. Phases are conceptual stages that each carry a gate,
and **gates are the enforcement unit** — reducing phases reduces controls, which is the opposite
of the goal.

The one defensible merge is Phase 3 (Validate) becoming Gate 2 of Plan, since Validate produces
no new artifact and only annotates. It is not being done: it would remove a gate to save a
concept, and concepts are free while gates are not.

The cost is in commands and agents, because those are *surface to maintain against a harness that
changes*. The Gemini CLI retirement is the proof — every command was a file that had to be
rewritten. Seventeen files is a migration; forty-one is a project.

### What is explicitly not lost

The question this consolidation has to answer is whether governance survives it. It does, because
**governance is content, not commands** — it lives in `core/governance/` and `core/guidelines/`
and is loaded just-in-time by whichever agent needs it.

| | Before | After |
|---|---|---|
| Quality gates | 10 | 10 (+ Gate 0) |
| Security domains | 4 (OWASP Web · LLM · Agentic · NIST AI RMF) | 4 — all run inside `/review` |
| OWASP / NIST / ISTQB / DORA content | ~1,200 lines across 5 guideline files | Untouched |
| Code review dimensions | 9 | **11** |
| Definition of Ready / Done | 4 files, tier-split | Unchanged |
| Reason codes | 10 stable strings | Unchanged |
| Human-in-the-loop gates | Gate 6 + all `approve_always` phases | Unchanged, plus Gate 0 |
| ISTQB technique selection by risk | 3 risk levels, 6 techniques | Unchanged — it becomes how `/test` selects output kind |

Nothing that refuses anything was removed. What was removed is ways of *asking* for the same
thing.

### The honest cost

Two things get worse, and they are worth naming:

1. **Discoverability by typing.** `/test:` used to autocomplete into six visible options.
   `/test` with an inferred output kind does not. This is largely mitigated by the harness change
   rather than despite it: Antigravity matches intent against a skill's `description` frontmatter,
   so a well-described `/test` handles "generate gherkin scenarios for STORY-003" natively. That
   is a genuine advantage of skills over TOML.
2. **Each remaining skill does more branching**, so individual prompts get longer and more
   conditional. Seventeen skills at ~60 lines is more prompt logic per file than forty-one at 35.
   The total is smaller; the per-file complexity is higher. Watch for any skill that grows past
   ~80 lines — that is the signal it should split back.

---

## Full priority ladder

Every step of v2, ordered for execution regardless of which track it belongs to.

**`W` is the effort weight, 1–4. `Cum.` is derived from it** — the running sum over the total,
rounded. The weight is published because it is the estimate and the percentage is only a
projection of it: with the source hidden, the temptation on a scope change is to adjust a weight
until the percentage renders nicely, which quietly turns an effort model into a presentation
model. Two adjacent rows can therefore show the same rounded percentage; the `W` column is what
distinguishes them, and that is a rounding artifact rather than a defect.

**Weights change when the scope does, and the percentages are recomputed rather than frozen.**
The legacy-retirement step grew from 1 to 3 when it absorbed an extraction pass over 7 792
lines of legacy reference; step 44 is new. The total is 105 weight units against the original
100, so every cumulative below shifted — **the MVP reads 77% where it used to read 79%, and no
work was removed from it.** The MVP is the same steps 1–29; what grew is the whole it is a share
of. The order changed too: `compile-acceptance` moved from 17 to 7, which shifts the numbering of
every step between them without changing what any of them contains.

| # | Track | Step | W | Cum. | In MVP |
|---|---|---|---|------|--------|
| 0 | Decisions | **Record every decision — the 15 step-0 documents. No code before this** | — | — | ✅ |
| 1 | Migration | Fix `/task:classify` promotion rule — median of size, maximum of hazard, exclude generated files, reversibility caps size ([D-0052](decisions.md)) | 2 | 2% | ✅ |
| 2 | Migration | `core/` — move `_praxis/` content unchanged, so everything below reads from its final home. **Rewrite `_praxis/` with the trailing slash: `_praxis-output/` is a different directory and does not move** | 2 | 4% | ✅ |
| 3 | Engine | `engine/` skeleton, `uv` + Ruff toolchain, **first test** — the framework's own coverage gate stops being red | 3 | 7% | ✅ |
| 4 | Engine | `state.py` — single writer for `status.yaml` | 3 | 10% | ✅ |
| 5 | Engine | `verdict.py` — gates 7/8a/9 computed, attempt counting | 4 | 13% | ✅ |
| 6 | Engine | **`doctor.py`**, absorbing `tools/check-docs.py`. Its checks are the list enumerated in [`design/deterministic-engine.md`](design/deterministic-engine.md), which is the single source `doctor` reads — the count is not restated here. *Everything below is verifiable as it is written* | 4 | 17% | ✅ |
| 7 | Guardrails | `engine compile-acceptance` — canvas §R → `.feature`, zero model | 3 | 20% | ✅ |
| 8 | Migration | Retire the 3 `.sh`/`.ps1` pairs into single Python implementations | 2 | 22% | ✅ |
| 9 | Engine | `transitions.yaml` + `route`, with `execution` and `tier` columns | 3 | 25% | ✅ |
| 10 | Migration | Consolidate the surface: 41 → 19 skills, 16 → 12 agents; split the reviewer | 3 | 28% | ✅ |
| 11 | Migration | The profile-driven generator + `adapters/antigravity/profile.yaml` → generates `.agents/` ([D-0055](decisions.md)) | 4 | 31% | ✅ |
| 12 | Migration | `adapters/claude-code/profile.yaml` → generates `.claude/`; `generic/profile.yaml` as the degenerate case | 4 | 35% | ✅ |
| 13 | Migration | `AGENTS.md` canonical; governance mapped in every profile; retire `.agents/workflows/` | 1 | 36% | ✅ |
| 14 | Migration | **Retire every legacy surface** — extract what is still true from `docs/reference/`, then delete it together with `.gemini/` and `.agents/workflows/` ([D-0057](decisions.md)) | 3 | 39% | ✅ |
| 15 | Interaction | **Guided mode** — the loop executes `route`; expert mode is auto-advance off | 3 | 42% | ✅ |
| 16 | Interaction | Mid-flight interjection triaged into the spec; `SPEC_CHANGED_BY_INTERJECTION` | 2 | 44% | ✅ |
| 17 | Guardrails | `toolchain-profile.yaml` + setup wizard + the per-language matrix | 3 | 47% | ✅ |
| 18 | Guardrails | Gate 7 extended: **computed maintainability** — Ruff, mypy, radon, complexipy, pylint duplication | 3 | 50% | ✅ |
| 19 | Guardrails | Gate 8a extended: mutation score (cosmic-ray) + baseline + property-based presence | 3 | 52% | ✅ |
| 20 | Guardrails | Gate 8b — chartered exploratory session, blocked until 8a is green | 2 | 54% | ✅ |
| 21 | Guardrails | Anti-tampering: write scoping in both adapters + `ACCEPTANCE_DRIFT` | 3 | 57% | ✅ |
| 22 | Review | 5R rubric in the three reviewers: §1–§5, verified evidence, refutation pass, always-on dependencies and architecture, intensity, judge ≠ author | 3 | 60% | ✅ |
| 23 | Observability | `engine telemetry` — OTLP JSONL, phase spans **and** `gen_ai.*` spans | 4 | 64% | ✅ |
| 24 | Observability | `engine dashboard` — self-contained HTML | 2 | 66% | ✅ |
| 25 | Adaptive | `engine plan` — deterministic tier seed | 2 | 68% | ✅ |
| 26 | Adaptive | `execution-plan.md` + Gate 0, always recorded and conditionally blocking; `decided_by` attribution | 3 | 70% | ✅ |
| 27 | Adaptive | `route` honours the approved plan | 1 | 71% | ✅ |
| 28 | PDCL | Cycle boundaries in state; the ledger as a projection over telemetry | 3 | 74% | ✅ |
| 29 | PDCL | Threshold aggregation + `lessons.md` + JIT feed-forward + closing rule | 3 | **77%** | ✅ |
| — | — | **🎯 Benchmark: login with KYC, PRAXIS against a lightweight baseline** | — | — | — |
| 30 | Migration | Port the remaining consolidated skills, in both adapters | 4 | 81% |  |
| 31 | Security | **MITRE ATLAS** threat-modelling input wired into Phase 4 | 2 | 83% |  |
| 32 | Guardrails | Recursive verification — the checkers check themselves | 2 | 85% |  |
| 33 | Engine | `check-batch` — `BATCH_LIMIT_EXCEEDED` finally computed | 1 | 86% |  |
| 34 | Engine | `validate-canvas` — canvas schema validation | 1 | 87% |  |
| 35 | Adaptive | Opt-in governance extensions, blocking once selected | 2 | 89% |  |
| 36 | Adaptive | Structured multiple-choice questions in files | 1 | 90% |  |
| 37 | Observability | Tier-2 recipes: Phoenix / Langfuse compose files | 1 | 90% |  |
| 38 | PDCL | Process Analyst queries the telemetry; sprint metrics | 1 | 91% |  |
| 39 | Engine | `trace` — requirement → story → canvas → test matrix | 1 | 92% |  |
| 40 | Brownfield | `specs/` structure; canvas sections gain baseline references | 2 | 94% |  |
| 41 | Brownfield | `specs-fold` at cycle close | 1 | 95% |  |
| 42 | Brownfield | Bootstrap `specs/` from an existing codebase — **needs Code Memory** | 1 | 96% |  |
| 43 | Brownfield | `/change:propose`; Gate 6 requires a capability reference | 1 | 97% |  |
| 44 | Docs | Compose `docs/reference/` v2 — `core.md` neutral plus one per harness, mirroring the profile model ([D-0055](decisions.md)); the rebuilt `praxis-docs.html` renders from it | 3 | 100% |  |

### Why the engine comes before the adapters

An earlier version of this ladder put the whole migration first, on the grounds that Gemini CLI is
gone and nothing can be validated without a harness. That ordering contradicted two design
documents and, more importantly, it did not work.

Steps 11 and 12 have a stated acceptance criterion — **no adapter file exceeds ~40 lines of
non-invocation prose** — and only `doctor` can check it. Under the ordering this replaced, both
adapters would have been written with no way to verify the one property that makes them adapters,
and checked retroactively six steps later. **That is precisely the pattern that left the State
Engine inert**: a mechanism designed, written, and never exercised.

The engine is the one component whose correctness depends on nothing else: it is harness-neutral
and testable with pytest alone. So it can come first, and once `doctor` exists at step 6, every
subsequent step is verifiable as it is written rather than in retrospect.

**`compile-acceptance` moved from step 17 to step 7** on 2026-08-07. It is the most differentiated
mechanism in the design — the acceptance layer is *compiled* from the canvas before code exists, so
the loop that must satisfy it cannot soften it — and it was sitting behind sixteen steps of
migration and surface work that it does not depend on. It needs the engine skeleton and the canvas,
both of which land by step 3. Ordering by dependency put the most falsifiable idea last; ordering
by differentiation puts it directly after `doctor`, which is also the first point at which it can
be verified as it is written.

**The honest cost: nothing runs on a harness until step 11.** Steps 3–10 produce a tested Python
package and no user-visible capability. That is a real stretch without gratification, accepted
deliberately — the alternative is building the migration on top of checks that do not exist yet.

**MVP = 77%.** That is not scope creep against the original 60%: three of the four increments
*replace* work rather than adding it — telemetry replaces the bespoke YAML ledger with the same
data in a standard format, the guardrails populate the opt-in extension mechanism that was already
designed, and the 5R rubric replaces the reviewer's ad-hoc dimension list. The genuinely new work
is the second adapter — cheap, because the concept mapping is close to 1:1 — plus the computed
maintainability gate, the dashboard, guided mode and gate 8b.

**Step 9 stays ahead of both adapters.** Converting 41 commands and *then* consolidating to 19
would mean doing the conversion twice, once per harness.

**The benchmark is not ceremony.** It decides whether steps 30–43 are worth doing at all — and,
under [D-0044](decisions.md), whether the steps already built survive. A track the benchmark never
made you want is a track you did not need.

---

## Development flow

### Diagram 1 — one cycle, end to end on the MVP

```mermaid
flowchart TD
    A["/task-classify {description}"] --> B["engine plan<br/>deterministic tier seed"]
    B --> C["execution-plan.md<br/>per phase: run / skip / why / evidence"]
    C --> D{"Gate 0<br/>human approves the plan"}
    D -- "rejected" --> C
    D -- "approved" --> E["PLAN<br/>only the phases the plan kept"]
    E --> F["REASONS Canvas<br/>R E A S O N Safeguards"]
    F --> G{"Gate 6<br/>human signs the canvas"}
    G -- "rejected" --> F
    G -- "signed" --> H["DO — /build-story<br/>generated from canvas §O"]
    H --> I["engine verdict --gate 7<br/>compile · lint · type · complexity · batch · suite"]
    I -- "fail: SYNC-class reason" --> J["/spdd-prompt-update<br/>fix the canvas, never the code"]
    J --> F
    I -- "pass" --> K["CHECK — /test-generate"]
    K --> L["engine verdict --gate 8<br/>coverage thresholds"]
    L -- "fail" --> J
    L -- "pass" --> M["/review-security"]
    M --> N["engine verdict --gate 9<br/>finding counts by severity"]
    N --> O["LEARN — engine telemetry<br/>reason codes · attempts · cost · duration"]
    O --> P{"threshold crossed?"}
    P -- "no" --> R["silent append"]
    P -- "yes" --> Q["lesson written to lessons.md"]
    Q --> S["open lessons JIT-loaded<br/>into the next PLAN"]
    R --> S
    S -.->|"next cycle"| A
```

### Diagram 2 — the same cycle as a sequence

```mermaid
sequenceDiagram
    actor H as Human
    participant AGY as Antigravity CLI
    participant EN as engine (Python)
    participant AR as Artifacts

    H->>AGY: /task-classify "add rate limiting"
    AGY->>EN: engine plan --level auto
    EN->>AR: read config.yaml, status.yaml
    EN-->>AGY: tier seed — phases to run / skip
    AGY->>AR: write execution-plan.md with justification
    AGY-->>H: Gate 0 — approve this plan?
    H->>AR: approval recorded in frontmatter

    AGY->>EN: engine route
    EN-->>AGY: next command (from transitions.yaml)
    AGY->>AR: write REASONS Canvas
    AGY-->>H: Gate 6 — sign the canvas?
    H->>AR: approved_by / approved_at

    AGY->>AR: generate code from canvas §Operations
    AGY->>EN: engine verdict --gate 7 --lint-exit 0 --suite-exit 1
    EN->>AR: status.yaml — gate_7 fail, EDGE_CASE_MISSING, attempt 1

    Note over AGY,EN: SYNC-1 — the engine routes to the spec, not the code
    EN-->>AGY: /spdd-prompt-update STORY-003
    AGY->>AR: amend canvas Safeguards
    AGY-->>H: Gate 6 again — re-sign?
    H->>AR: re-approved
    AGY->>AR: regenerate
    AGY->>EN: engine verdict --gate 7
    EN->>AR: gate_7 pass, attempt 2

    AGY->>EN: engine verdict --gate 8 --coverage coverage.xml
    EN->>AR: gate_8 pass
    AGY->>EN: engine verdict --gate 9 --findings 0
    EN->>AR: gate_9 pass

    EN->>AR: telemetry close — 2 attempts, EDGE_CASE_MISSING, tokens, duration
    EN->>EN: threshold check
    EN->>AR: lessons.md — "Safeguards added late in 3 of 4 cycles"
    Note over H,AR: next cycle loads that lesson before planning
```

---

## Architecture progression

### Now — post-refoundation, pre-migration

The harness it was built for no longer exists. Everything in the dashed box is dead weight the
migration removes.

```mermaid
flowchart TB
    subgraph DEAD [" .gemini/ — DEAD: Gemini CLI retired 2026-06-18 "]
        T["41 TOML commands"]
        S["settings.json<br/>approval modes · sandbox · redaction"]
        HK["6 AfterTool hooks"]
        SC["10 scripts — 4 Python, 3 sh/ps1 pairs<br/>verdict writer never invoked"]
    end
    subgraph M [" core/ — methodology, harness-neutral in content "]
        AG["16 agents"]
        WF["30 workflows"]
        GV["8 governance files"]
        TP["10 templates"]
        CF["config.yaml"]
        OR["orchestration-rules.md<br/>transition table as prose"]
    end
    subgraph A [" .agents/ — partial Antigravity surface "]
        R2["2 rules"]
        W11["11 workflows"]
        S5["5 skills"]
    end
    OUT["_praxis-output/<br/>artifacts + status.yaml"]

    T --> M
    A -.->|"reduced subset, out of sync"| M
    M --> OUT
    SC -.->|"not wired"| OUT

    style DEAD stroke-dasharray: 6 4
```

### MVP — 77% of v2

Three clean layers. The engine is where correctness lives; the adapter is translation only.

```mermaid
flowchart TB
    H(["Human"]) --> AGY["Antigravity CLI — agy"]

    subgraph AD [" adapters/antigravity/ — TRANSLATION ONLY "]
        PJ["plugin.json · hooks.json"]
        SK["10 of the 19 consolidated skills<br/>the L1/L2 path, all @-refs into core/"]
        RU["rules/ — always-on"]
    end

    subgraph CO [" core/ — HARNESS-NEUTRAL "]
        AG2["12 agents"]
        WF2["30 workflows"]
        GV2["governance"]
        TP2["templates"]
        TR["transitions.yaml ← machine-readable"]
        CF2["config.yaml"]
    end

    subgraph EN [" engine/ — PYTHON, DETERMINISTIC "]
        ST["state — sole writer of status.yaml"]
        VD["verdict — gates 7/8/9 computed + attempts"]
        DR["doctor — framework self-consistency"]
        RT["route — lookup over transitions.yaml"]
        PL["plan — tier seed"]
        LD["telemetry — reason codes · attempts · cost"]
        DF["drift"]
    end

    subgraph OUT2 [" _praxis-output/ "]
        SY["status.yaml"]
        EP["planning/execution-plan.md ← Gate 0"]
        CV["stories/ + canvases"]
        LG["telemetry/*.jsonl · learn/lessons.md<br/>the ledger is a query over the traces"]
    end

    AGY --> AD
    AD -->|"@-references"| CO
    AD -->|"invokes"| EN
    EN --> CO
    EN --> OUT2
    LG -.->|"open lessons, JIT into next Plan"| AD
    DR -.->|"verifies adapters hold no methodology"| AD

    AGENTS["AGENTS.md — canonical entry"] --> CO
    H --> AGENTS
```

### v2 complete — 100%

The MVP plus the deferred 40%. Structurally the same shape: nothing in the MVP gets rebuilt,
which is the point of stopping where it stops.

```mermaid
flowchart TB
    H(["Human"]) --> AGY["Antigravity CLI — agy"]
    H -.-> OTH["any other harness"]

    subgraph AD3 [" adapters/ "]
        A1["antigravity/ · claude-code/ — 19 skills each"]
        A2["generic/ — AGENTS.md only"]
    end

    subgraph CO3 [" core/ "]
        M3["agents · workflows · governance · templates"]
        TR3["transitions.yaml"]
        EX["extensions/ — security · testing · resiliency<br/>opt-in, blocking once selected"]
    end

    subgraph EN3 [" engine/ "]
        E1["state · verdict · doctor · route"]
        E2["plan · telemetry · dashboard · drift"]
        E3["check-batch · validate-canvas · trace"]
        E4["specs-fold"]
    end

    subgraph OUT3 [" _praxis-output/ "]
        S3["status.yaml · execution-plan.md"]
        SP["specs/ — living system truth<br/>capabilities · entities · system-map"]
        CH["changes/ — proposals + delta canvases"]
        L3["telemetry/ — traces · learn/lessons.md"]
    end

    CM[("Code Memory<br/>tree-sitter + CozoDB")]

    AGY --> AD3
    OTH -.-> AD3
    AD3 --> CO3
    AD3 --> EN3
    EN3 --> CO3
    EN3 --> OUT3
    CH -->|"specs-fold at cycle close"| SP
    SP -.->|"baseline for canvas §E §S §Safeguards"| CH
    CM -->|"bootstraps specs/ · computes blast radius"| SP
    L3 -.->|"JIT feed-forward"| AD3
```

---

## Scope discipline

Three rules, written down because the failure mode this framework has is documented and it is
not technical.

1. **A phase is done when `doctor` passes and it has been used in a real cycle of the
   observability project.** Not when the design is complete. Design completeness is what produced
   a framework with an inert state engine.
2. **No step from the deferred 40% starts before step 19.** If the observability project never
   made you want a track, that is data, not a gap.
3. **`.gemini/` gets deleted, not archived.** Same principle applied to files: the tag preserves
   it, so keeping it in the tree is holding on to optionality that has already been paid for.

---

## The acceptance criterion — and the kill criterion

"A real cycle of the observability project" is too weak on its own. A cycle that completes says
nothing about whether it cost twice what a lighter tool would have. The MVP is accepted or
rejected against a **comparative benchmark**, using the methodology that produced the finding
behind [`design/interaction-model.md`](design/interaction-model.md).

Same task. PRAXIS against a lightweight spec-driven baseline. Four dimensions:

| Dimension | Measured how |
|---|---|
| **Cost** | Tokens and USD, from the telemetry. Both runs |
| **Time** | Wall clock, from the trace |
| **Quality** | 4R + architecture, scored by a reviewer that built neither output |
| **Survivability** | Below |

### Survivability — the fifth dimension, and the one that is new

*Production-ready* was removed from this framework as a claim, deliberately, and it does not come
back as one. It returns as a **question asked of the output**: would this survive production and
the change that follows it, or is it correct and fragile?

Quality scores the artifact at a moment. Survivability asks about time, and its sub-questions are
the ones a code review does not see:

| Question | Evidence |
|---|---|
| Can you tell what it is doing when it misbehaves? | Logs, metrics and traces at the boundaries — not the framework's telemetry, the product's |
| Can a different person change it in six months? | Cognitive complexity, duplication, and **mutation score** — a suite that does not kill mutants cannot protect a change |
| Does it degrade or does it fall over? | Timeouts, retries, resource release, error mapping |
| What is its dependency posture? | Vulnerable and unmaintained dependencies |
| Can a bad release be undone? | Rollback, migration reversibility, idempotency |

Scored on both outputs by the same rubric. **Neither framework grades itself.**

### The kill criterion

> If PRAXIS costs more than **1.5×** the baseline and the quality difference is less than
> **+0.5**, the MVP has failed. Scope is cut — starting with the phases whose artifacts do not
> pass the test in [`design/interaction-model.md`](design/interaction-model.md) § Artifacts must
> earn their place — until the ratio inverts.

Survivability does not enter the kill criterion as a threshold, because there is no prior
distribution to set one against and inventing a number here would be the exact failure this
refoundation removed. It is reported, and a large gap in PRAXIS's favour is an argument for
tolerating a worse cost ratio — an argument to be made explicitly, in writing, not assumed.

### The task, fixed in advance

**A login with KYC verification.** Chosen and recorded here **before** the MVP is built, which is
the condition D-0044 attaches to its own validity: a task selected afterwards is a task selected to
be won.

It is the right size for the question being asked. Large enough to activate most of what PRAXIS
claims to be for — authentication and authorisation, PII handling, an external verification
provider with its failure modes, document upload, regulatory constraints, an audit trail, and a
state machine with more than a happy path. Small enough that both runs finish in a session, which
matters because a benchmark nobody can afford to repeat is measured once and believed forever.

It also exercises every pillar of the 5R rubric rather than a subset: ② Risk is the whole point,
⑤ Resilience is unavoidable with a third-party provider in the path, and ① Architecture has
somewhere real to go wrong — a KYC provider leaking into the domain layer is the textbook
dependency-direction defect, and no linter sees it.

Expected tier: **L2**. That is deliberate — L2 is where the friction measured in
[`design/interaction-model.md`](design/interaction-model.md) was worst, so the benchmark runs the
case the framework is most at risk of losing.

### The protocol, fixed in advance

D-0044 conditions its own validity on the task **and** the baseline being settled before the MVP
exists. The task is above; everything else lives in [`../benchmark/`](../benchmark/README.md) and
is summarised here. Seven parameters, all pinned, recorded as `D-0051`:

| # | Parameter | Fixed value |
|---|---|---|
| 1 | Baseline | SPDD, archived by digest, with one recorded modification |
| 2 | Harness and model | Claude Code both arms; each keeps its own per-phase routing, both on the same model generation |
| 3 | Stopping condition | A Gherkin acceptance suite written and signed before either arm runs, owned by neither |
| 4 | Measurement boundary | First prompt until that suite passes — retries and failed phases included |
| 5 | Instrument | The harness transcript, not PRAXIS telemetry |
| 6 | Repetitions | Three runs per arm; median and range, never mean |
| 7 | Scoring | Blind, product only, clean-context reviewer, human tiebreak |

Three of these carry a reason worth keeping close to the criterion they protect:

**The stopping condition is external** because an arm that stops when its own gates go green and
another that stops when a human calls it done are not the same finish line — and the bias runs
against PRAXIS, which will have spent more precisely because it did more. Freezing acceptance
before the work exists is D-0006 applied to the experiment instead of to the product.

**The instrument is the harness**, because PRAXIS emits telemetry and the baseline emits none.
Measuring one arm with its own instrument and the other by hand puts two accounting systems in
charge of the result and makes a contestant its own referee — D-0014 generalised from the judge to
the instrument. Since the transcript records a model per message, cost is reported twice: as run,
and normalised to one price. The first says which costs less, the second which spends fewer tokens.

**Scoring is blind and product-only** because the finding that started this was that a heavyweight
framework bought documentation rather than software. A reviewer handed canvases and plans scores
them. The corollary is accepted deliberately: process artifacts earn no credit in this score, which
is D-0043 presenting its bill.

**The baseline is not naive**, and the comparison is narrower and more interesting than it first
looks. SPDD already carries the REASONS Canvas, the 4R-plus-architecture rubric, complexity
tiering, per-phase model routing, a reviewer separated from the author, the never-invent-a-threshold
rule, mandatory dependency scanning and mutation testing. PRAXIS took its canvas and its rubric from
that lineage. What is left is one difference stated many ways — **computed rather than asked for** —
and that is what the benchmark tests. A predictable consequence, recorded before the runs rather
than after: quality will likely converge, the decision will fall mostly to cost, and the kill
criterion is therefore more likely to fire here than against a weaker baseline. That is a fair test
working, not a flaw in it.

---

## Decisions

### D-0044 · The MVP is accepted by comparative benchmark, with a kill criterion — accepted · 2026-08-06
**Context** — a benchmark of a heavyweight spec-driven framework against a lightweight one found
>2× cost for +0.3 of quality on 4R plus architecture: the heavy framework bought documentation, not
software quality. PRAXIS has the heavyweight shape. Its differentiators — computed gates,
determinism, tiering, telemetry — are a hypothesis until measured, and "a real cycle completed" is
not a measurement.
**Decision** — the MVP is accepted against the same task run on a lightweight baseline, scored on
cost, wall-clock, 4R+architecture quality and survivability, by a reviewer that produced neither
output. If cost exceeds 1.5× for less than +0.5 quality, scope is cut until it does not.
**Rejected** — (a) accepting on "it runs end to end": that is how the framework being compared
against passed its own review for however long; (b) benchmarking against nothing and reporting
absolute numbers: absolute cost is uninterpretable, and the whole question is comparative; (c) a
survivability threshold: no prior distribution exists, and a number invented here would be exactly
the unsupported figure this refoundation removed.
**Consequences** — the project's central claim becomes falsifiable by its own instrumentation, and
a cut, if it comes, is directed by evidence rather than by taste. Against it: the result depends on
which baseline and which task are chosen, so both must be fixed and written down **before** the
MVP is built, or the benchmark becomes a search for a task PRAXIS happens to win.

### D-0045 · The benchmark task is a login with KYC verification — accepted · 2026-08-06
**Context** — D-0044 makes its own validity conditional on the task being fixed in advance. The
task has to activate enough of the framework to be a fair test of what it claims, while staying
small enough that both runs can be repeated rather than measured once and believed.
**Decision** — a login with KYC verification, at tier **L2**. It exercises authentication and
authorisation, PII handling, an external provider with real failure modes, document upload,
regulatory constraints, an audit trail and a non-trivial state machine — and it puts every 5R
pillar in play rather than a subset.
**Rejected** — (a) a CRUD endpoint or similar small task: it activates almost nothing PRAXIS is
for, so a good result would prove nothing and a bad one would be unfair; (b) a full system: it
cannot be run twice, which turns the benchmark into an anecdote; (c) choosing after the MVP is
built, which D-0044 already rules out.
**Consequences** — the comparison runs on the tier where the measured friction was worst, so the
framework is tested on the case it is most likely to lose rather than the one it handles best.
Against it: a single task cannot generalise — a security-heavy task plausibly favours a framework
whose differentiators are security-heavy, and that bias must be stated when the result is reported
rather than discovered by a reader.

### D-0051 · The benchmark is pre-registered, and the harness is the instrument — accepted · 2026-08-06
**Context** — D-0044 makes its own validity conditional on the baseline being fixed in advance, and
D-0045 fixed only the task. "A lightweight baseline" is not a fixed baseline: it does not say which
harness, which model generation, when an arm is finished, who counts the tokens, how many runs, or
what the reviewer is allowed to see. Each of those moves the result more than the difference being
measured. Inspecting the candidate baseline made the gap concrete — it already implements canvas,
rubric, tiering, model routing, author/reviewer separation, the report-do-not-invent rule,
dependency scanning and mutation testing, so what remains under test is enforcement, not weight.
**Decision** — pre-register the whole protocol in `benchmark/` before the MVP is built: baseline
pinned by digest with every modification diffed, both arms on one harness and one model generation,
a Gherkin stopping condition signed before any run and owned by neither framework, a measurement
boundary that includes retries, the harness transcript as the sole instrument with cost reported
both as-run and normalised, three runs per arm reported as median and range, and blind product-only
scoring by a reviewer that produced neither output. Record limitations before the result, not after.
**Rejected** — (a) fixing the baseline later, which D-0044 already rules out and which turns every
subsequent parameter into a choice made with the answer in view; (b) measuring PRAXIS with its own
telemetry, which is cheaper and makes a contestant its own referee — the same defect D-0014 forbids
for review, one layer down; (c) giving the reviewer the full output including process artifacts,
which re-measures documentation using the framework that produces the most of it; (d) a single run
per arm, which D-0045 already calls an anecdote; (e) neutralising per-phase model routing to remove
a variable, which would measure less than either framework actually is.
**Consequences** — the central claim becomes falsifiable by an instrument neither side controls,
and a cut, if it comes, is directed by evidence. The protocol also costs six full L2 runs before
any of it can be read, and it forecloses arguments that would otherwise be available afterwards:
process artifacts cannot be credited late, the boundary cannot be narrowed to a favourable phase,
and a run cannot be discarded for being unrepresentative. Against it: with a baseline this close in
methodology, quality will likely converge and the decision will fall to cost, which raises the
chance the kill criterion fires — accepted, because a benchmark that cannot fail measures nothing.

### D-0062 · `compile-acceptance` lands at step 7, not step 17 — accepted · 2026-08-07
**Context** — the ladder ordered every step by dependency, which put `engine compile-acceptance` —
the REASONS canvas §R compiled into `.feature` files with zero model involvement — at position 17,
behind sixteen migration steps it does not depend on. Its real prerequisites are the `engine/`
skeleton and the canvas, both finished at step 3. The effect was that **the most falsifiable claim
in the design sat at the end of the queue**: compiling acceptance criteria from a structured canvas
either produces usable Gherkin or it does not, and nothing about the migration changes that answer.
**Decision** — `compile-acceptance` moves to step 7, immediately after `doctor`. Every step between
7 and 16 shifts up by one; no step changes content, and the MVP stays at 77% because the reordering
happens inside the 1–29 band that the cumulative total is taken over. Step 7 is also the first
position at which the command is verifiable as it is written, since `doctor` exists by then.
**Rejected** — (a) leaving it at 17 on dependency-ordering grounds. Dependency order is the right
default and the wrong rule when it defers falsification: the constraint this ladder already
publishes is that every step must be verifiable when written, which is a statement about evidence
rather than about prerequisites; (b) moving it ahead of `doctor`, which would place the most novel
component in the one window where nothing checks it; (c) splitting it into a stub now and the real
compiler later, which buys an earlier date by making the early version unfalsifiable.
**Consequences** — the design's most distinctive claim becomes testable eight steps earlier, and if
it fails it fails while the surrounding work can still absorb the answer. The renumbering
propagated to this document, `harness-adapters.md`, `guardrails.md`, `pyproject.toml` and both
check scripts. Against it: guardrails work now begins before the migration finishes, so two tracks
are open at once; and this is the second renumbering of a published ladder that readers have had to
absorb, after the reweighting in D-0057.

---

## Related

- [`roadmap.md`](roadmap.md) — what v2 is and why, in dependency order
- [`decisions.md`](decisions.md) — why each of these choices was made, and what was rejected
- [`design/deterministic-engine.md`](design/deterministic-engine.md) — Phase 0 in full
- [`design/harness-adapters.md`](design/harness-adapters.md) — Phase 1 in full
- [`design/interaction-model.md`](design/interaction-model.md) — Phase 2, and the benchmark that motivated it
- [`design/guardrails.md`](design/guardrails.md) · [`design/review-rubric.md`](design/review-rubric.md) — Phase 3 in full
- [`design/observability.md`](design/observability.md) — Phase 4 in full
- [`design/adaptive-plan.md`](design/adaptive-plan.md) — Phase 5 in full
- [`design/pdcl-loop.md`](design/pdcl-loop.md) — Phase 6 in full
- [`design/brownfield.md`](design/brownfield.md) — Phase 7 in full
