# Design — Deterministic Engine

**Status: designed, not built.** A single cross-platform Python package that takes mechanical
decisions out of the model.

---

## Why

Three problems with one cause.

**The State Engine does not run.** `gate-verdict.{sh,ps1}` writes gate verdicts and phase status.
It was never invoked: no hook called it, no command called it, and agents were explicitly
forbidden from writing those keys. Gates stayed `unknown`, and Rule STATE-1 correctly refuses to
guess — so routing stalls. The framework's most distinctive component was inert. The invocation
contract has since been documented (`helpers.md` Rule VERDICT-WRITE-1), but the deeper issue
remains: a mechanism whose correctness depends on every workflow author remembering to call it
will break again.

**Verdicts are judged, not computed.** Coverage percentages, lint exit codes and finding counts
are numbers produced by tools. Comparing them to thresholds is arithmetic. Today a model does it,
which means two runs of the same gate over the same artifacts can disagree — and a disagreeing
gate sends the whole cycle around again.

**Routing is described as deterministic and is not.** `/praxis:next` is a model reading a
Markdown table with an instruction not to reason about it. That is a good mitigation. It is not
determinism, and the documentation claiming zero tokens were spent was wrong.

Underneath all three: **the framework's efficiency argument depends on determinism it does not
have.** Each mechanical decision left with the model costs tokens directly, and costs far more
indirectly when inconsistency forces a retry. See
[`../green-and-efficiency.md`](../green-and-efficiency.md) § Determinism as the principal green
mechanism.

---

## Shape

```
engine/
  __init__.py
  cli.py              # single entry point: python -m engine <command>
  state.py            # status.yaml read/write, the only writer
  transitions.py      # loads transitions.yaml, performs the lookup
  verdict.py          # computes verdicts from tool output
  canvas.py           # resolution by tier, schema validation, drift
  acceptance.py       # canvas §R → .feature, deterministic
  telemetry.py        # OTLP span emission; the ledger is a query over this
  doctor.py           # framework self-consistency checks
```

Python because the hook scripts are already Python and it is already a prerequisite. **Single
source, cross-platform** — this removes the three `.sh`/`.ps1` pairs (`gate-verdict`,
`sync-check`, `audit-canvas`), which are duplicated implementations of the same logic and will
drift apart. They already differ in dependency (`yq` versus `powershell-yaml`) and in silent
failure behaviour.

---

## Commands

| Command | Does | Replaces |
|---------|------|----------|
| `route` | Reads `status.yaml` + `transitions.yaml`, prints the next command, its execution mode and its model tier. No model | `/praxis:next` as a model call |
| `verdict` | Computes pass/fail from tool output, writes `status.yaml`, counts attempts | `gate-verdict.{sh,ps1}` — and makes it reliable |
| `compile-acceptance` | Canvas §R → `.feature` files. **Zero model** | A model writing Gherkin in Phase 8 |
| `check-batch` | Counts diff lines against `batch_limits` → `BATCH_LIMIT_EXCEEDED` | Nothing. The reason code exists and nothing computes it |
| `validate-canvas` | Schema-checks the REASONS Canvas | An agent reading it and forming an opinion |
| `drift` | Canvas ↔ code drift detection | `sync-check.{sh,ps1}` |
| `telemetry` | Emits OTLP JSON Lines spans | The YAML ledger, and all four things it was going to be duplicated for |
| `dashboard` | Renders a self-contained HTML from the telemetry | Nothing exists |
| `trace` | Requirement → story → canvas → test matrix | Nothing exists |
| `plan` | Computes the tier-default phase set as the seed of an execution-plan proposal | Hard-coded `phase_skip_rules` application |
| `doctor` | Validates the framework against itself | Nothing — this is how the defects got in |

There is no `ledger` command. It was in an earlier version of this design and it is gone: the
per-cycle ledger is now a **projection over the telemetry**, not a second file that can disagree
with it. Same reasoning that makes `state.py` the only writer of `status.yaml`. See
[`observability.md`](observability.md).

### `compile-acceptance` — the compiler that has no model in it

```bash
python -m engine compile-acceptance --story STORY-014
# → tests/acceptance/STORY-014.feature   (sha256: 3f2a…)
```

Parses the structured Given-When-Then of canvas §R and emits `.feature` files. It is deterministic
by construction and that is the whole point: layer 3 of the test architecture in
[`guardrails.md`](guardrails.md) cannot be softened because **no agent phrases it**. Two runs over
the same canvas produce the same bytes, which is also how `ACCEPTANCE_DRIFT` is detected — the
emitted hash is recorded, and a `.feature` whose hash no longer matches its canvas has been edited
by hand.

This is the clearest case in the framework of moving work from the model to code, and it is worth
naming why it is possible at all: the human already did the hard part at Gate 6. Compiling an
approved criterion is transcription, and transcription is not inference.

### `verdict` — computed, not judged

```bash
python -m engine verdict --gate 8 \
    --coverage-report coverage.xml \
    --test-exit-code 0
```

Reads the coverage report, compares against `config.yaml` → `gates.test_coverage`, emits
`COVERAGE_BELOW_THRESHOLD` with the actual number if it falls short, writes the verdict, sets
phase status, increments the attempt counter.

Not every gate reduces to arithmetic. Gate 1 ("problem articulated") is a judgement and should
stay one. The split:

| Gate | Computable from tool output | Notes |
|------|------------------------------|-------|
| 1 Discover | No | Judgement |
| 2 Plan | Partly | Presence of acceptance criteria per requirement is checkable |
| 3 Validate | Partly | Atomicity and conflict detection are judgement; structural completeness is not |
| 4 Architect | No | The readiness score is a judgement; the ≥90 comparison is not |
| 5 Design | No | Judgement |
| 6 Stories | **Yes** | Canvas schema validity, traceability, approval signature present |
| 7 Build | **Yes** | Compile, lint, type, complexity, batch size, full suite green |
| 8a Test — computed | **Yes** | Suite, coverage, mutation score, acceptance scenarios |
| 8b Test — exploratory | **Partly** | Charter and findings *present* is computable; their worth is not |
| 9 Review | **Yes** | Finding counts by severity against thresholds |
| 10 Retro | **Yes** | Three outputs exist and are non-empty |

Where a model still judges, it supplies the score and the engine applies the threshold — so at
minimum the comparison stops being re-litigated. Gate 8b is the one case where the judgement is a
**human's**, and the engine's job there is narrow on purpose: it verifies that a charter and an
outcome exist, and refuses to grade them.

### `route` — the table becomes data

`orchestration-rules.md` stops being the source of the transition table. The source becomes
`transitions.yaml`, which now carries two more columns:

```yaml
- when: {phase: architect, gate: 4, status: pass, min_score: 90, levels: [3, 4]}
  then: {command: "/design:ux", agent: ux-designer, approval: approve_always,
         execution: inline, tier: heavy}
- when: {phase: build, gate: 7, status: pass, levels: [1, 2, 3, 4]}
  then: {command: "/test", agent: test-engineer, approval: auto_edit,
         execution: delegated, tier: executor}
- when: {phase: test, gate: 8a, status: pass, levels: [2, 3, 4]}
  then: {command: "/review", agents: [code-reviewer, security-reviewer, quality-reviewer],
         execution: delegated, parallel: true, tier: heavy}
```

`execution` and `tier` are **data, not judgement** — that is the whole reason they are here rather
than in an agent's prompt. A model that decides whether to spawn a subagent is a model making a
routing decision, which is the antipattern v1.1 removed. See
[`harness-adapters.md`](harness-adapters.md) § Execution modes, rules DISPATCH-1 and DISPATCH-2.

The Markdown becomes prose *about* the table, and `doctor` verifies the two agree. This is the
root fix for the class of defect where the table said L2 skips Design and `config.yaml` said it
does not — a contradiction that survived because both were prose.

### `doctor` — the framework checks itself

This is the command that matters most for the stated goal of having no inconsistencies, because
it makes consistency executable rather than dependent on discipline.

```
$ python -m engine doctor

✗ transitions.yaml row 8 skips `design` at L2, but config.yaml
  phase_skip_rules.level_2 does not list it
✗ core/agents/process-analyst.md references
  core/templates/course-correction.md — file does not exist
✗ README.md states "38 TOML commands"; found 41
✗ reason code BATCH_LIMIT_EXCEEDED declared in orchestration-rules.md §3
  but no verdict computation emits it
✗ adapters/antigravity/skills/build-story.md contains methodology content
  (>40 lines of non-invocation prose)

5 problems found.
```

Every one of those is a defect that was actually present. They were found by reading, which does
not scale and does not repeat. Checks:

1. Transition table ↔ `phase_skip_rules` agreement
2. Declared counts ↔ files on disk
3. Referenced template, workflow and agent paths exist
4. Every declared reason code has a producer
5. Relative links in `README.md` and `docs/` resolve
6. Adapters contain no methodology (see [`harness-adapters.md`](harness-adapters.md))
7. Every `Works` row in the README status table names a verifiable file; every
   `Designed, not built` row links a document that exists
8. The decision register: no duplicate `D-NNNN`, no gaps, four non-empty fields per entry,
   `docs/decisions.md` indexes exactly what is on disk, and the total entry count never decreases
9. Surface budget: at most 20 skills and 13 agents, reporting the distance to the 19/12 target
10. Encoding: UTF-8, no BOM, no mojibake across every Markdown file
11. The classification criteria resolve: no two cells of a criterion overlap, and every
    observation maps to exactly one level
12. A document that records a change still names the prior state — the mirror of the
    retired-value blacklist, which asserts absence ([D-0061](../mvp.md))
13. The retired-value blacklist itself: no number or name a decision superseded survives outside
    the documents that record the retirement — the assertion of absence entry 12 mirrors
14. No temporary tool exclusion outlives the cause it was granted for ([D-0050](guardrails.md))
15. Only the listed documents under `core/` instruct writing `status.yaml` ([D-0069](guardrails.md)),
    and a listed document that has stopped instructing fails too, so the list can only shrink
    ([D-0070](guardrails.md))

**This list is the single source, and `doctor` reads it rather than restating it.** No other
document publishes the count: `mvp.md` links here instead of repeating a number, because a count
duplicated in two places needs a check to reconcile them and a count that exists in one place
cannot disagree with itself ([D-0004](../decisions.md)). The published string *"doctor — 10
checks"* went stale twice — once inside the blacklist that exists to catch stale values — which is
what a restated count does rather than an argument against counting. The obligation this creates on
the engine: every check `doctor` runs appears here, and every entry here has an implementation, so
the list can be trusted as the inventory rather than read as prose.

Check 7 keeps the README honest as the framework changes.

Check 11 exists because the published criteria table was ambiguous in two ways for as long as the
promotion rule was `max()`, and neither mattered until it stopped being `max()` — see D-0052 and
D-0056. Rewriting the table removes today's ambiguity; the check is what stops the next editor
reintroducing it, and it is the D-0050 pattern applied here: a fix that does not carry a check
outlives its own correctness.

**Checks 2, 5, 8, 10 and 12–15 already run**, under [`../../tools/`](../../tools/): `check-docs.py`
is the runner and owns the structural checks, `register.py` owns the decision register, and
`consistency.py` owns 2 and 12–15 — stated values against reality — with its tables held apart in
`rules.py`. They fold in here and are deleted at that point.

The rest have no implementation yet, and the gap is stated rather than left to be inferred from a
range: check 1 needs `transitions.yaml`, which arrives at ladder step 9, and checks 9 and 11 need
the surface consolidation and the classification rewrite of step 10. **An inventory that reads as
if everything in it runs is worse than no inventory**, because the entries with no code behind
them are exactly the ones nobody thinks to write.

They are split rather than appended for a reason worth keeping: `check-docs.py` reached the 500-line
limit this framework publishes, and **raising a limit to fit the code that enforces limits is how
a gate stops meaning anything.** The suite also demonstrates the three gate states on itself — a
link to a document not yet written is `report`, not `fail`.

Check 2 is the one that pays for itself fastest. It was deferred at first as "hard to do in prose"
and in the meantime seven counts went stale in one document — a skills total, an MVP percentage, a
count of these very checks, and four references to a `ledger` that a decision had already removed.
An external audit found four of them by reading; the check finds all seven in under a second, and
finds them again every time. Its design is narrow on purpose: it asserts that a stated number
corresponds to *something* real rather than to one particular directory, because "30 workflows"
and "11 workflows" are both true sentences about this repository. A check that fires on legitimate
text is a check people switch off.

### `telemetry` — making the efficiency claim falsifiable

```bash
python -m engine telemetry --span phase.build --end --attrs lines_generated=214
```

Appends OTLP JSON Lines to `_praxis-output/telemetry/`. This is the input to the Learn step in
[`pdcl-loop.md`](pdcl-loop.md), and it is what converts
[`../green-and-efficiency.md`](../green-and-efficiency.md) from an argument into evidence.

The per-cycle ledger is a **query over this**, not a second artifact. A written ledger can disagree
with what happened; a projection cannot. The full span model, the `gen_ai.*` attributes and the
tiering to Phoenix or Langfuse are in [`observability.md`](observability.md).

**Harness dependency, stated plainly.** Token counts must come from the harness. If a harness does
not expose per-invocation usage, wall-clock time, attempt counts and reason codes are still
recorded and the token fields stay **null rather than estimated**. An estimated token count would
be exactly the kind of unsupported number this whole effort exists to remove — and it would corrupt
the one dataset meant to make claims checkable.

---

## What stays with the model

Naming this is as important as naming the rest, because "deterministic where possible" becomes
meaningless if it quietly means "everywhere".

The model keeps: understanding a problem space, writing requirements, designing architecture,
producing a canvas, generating code and tests, assessing whether a requirement is ambiguous,
judging whether a finding is real. Everything that is genuinely inference.

The engine takes: lookups, comparisons, counts, schema validation, file existence, aggregation,
persistence, and transcription of an already-approved criterion. Everything that has one right
answer.

The human keeps exactly one thing the other two cannot do: deciding whether the thing built was the
thing worth building. That is gate 8b in [`guardrails.md`](guardrails.md), and it is the only place
in the framework where information enters that did not descend from the canvas.

---

## Classification is arithmetic that was written as prose

`/task:classify` scores a task against six criteria and promotes on `max()`: *"If ANY criterion
matches a higher level, the task is classified at that higher level."* One of the six is *files
affected > 40 → L4*, so scaffolding a project classifies as Enterprise and routes to
`/plan:prfaq`.

The obvious repair — take the median instead — inverts the error rather than removing it. A
one-line change to a cross-system public contract scores L0 on five criteria and L4 on one, and
the median of six is L0: a breaking change enters through the door built for typos. `max()`
inflates size; a plain median deflates risk, and risk is the expensive direction to be wrong in.

The six criteria are not one kind of thing. Three measure **size** — files affected, new
dependencies, projected stories — and three measure **hazard** — public contract, schema change,
new architecture component. A median is the right operation over magnitudes and the wrong one over
a risk signal, because one hazard does not average away against five non-hazards.

```text
size   = median(files, dependencies, stories)   3 determined -> the middle
                                                2 determined -> the lower
if reversible: size = min(size, 1)
hazard = max(contract, schema, architecture)
level  = max(size, hazard)
```

Three consequences worth naming, because each one removed a rule instead of adding one:

- **The median of three *is* the two-criteria minimum.** The middle of three values is by
  definition the level that at least two criteria reach. The separate *"two or more criteria
  before promoting"* rule becomes redundant once the groups are split.
- **Three is odd, so there is no tie-break to specify.** Six criteria needed one; three do not.
- **Reversibility caps size only**, which is what its own wording says — *regardless of file
  count*, and file count is a size criterion. A spike wrongly marked reversible that touches the
  schema still lands on the hazard floor, so both mechanisms have to fail together to
  under-classify it.

An undetermined criterion is excluded from its group rather than defaulted to zero. That is
D-0020 applied here: a default is an invented measurement, and inside a median it moves the
position and not only the value. The hazard group goes further and refuses outright — see D-0056,
and the two resolution rules the acceptance vectors forced into the open:

- **A criterion takes the lowest level whose cell its observation satisfies.** The published table
  needs this and never said it. Four criteria — contract, dependencies, schema, architecture —
  read *"No"* in both the L0 and L1 columns, and the story ranges overlap between L2 (`2–8`) and L3
  (`5–15`). Under `max()` neither mattered; under a median both move the middle value.
- **The hazard criteria measure blast radius into a running system, not importance.** Greenfield
  work reads zero on all three, because nothing depends on it yet and nothing can break. That is
  what puts scaffolding at L2 while adding the same component to a live system sits at L3, and it
  is self-limiting: the moment something depends on the work, it is no longer greenfield.

The emitted record carries every criterion, both group levels, and which one bound:

```yaml
last_classification:
  level: 2
  confidence: HIGH        # HIGH all six · MEDIUM one null · LOW two or more
  criteria:
    files_affected: 2
    new_dependencies: 1
    projected_stories: 2
    public_contract: 0
    schema_change: null
    new_architecture: 0
  size_level: 2
  hazard_level: 0
  level_source: size_median   # or hazard_floor, or reversibility_cap
```

That record is what makes this an engine concern and not only a better paragraph. With the
intermediates written down, `doctor` recomputes `level` from `criteria` and catches a model that
skipped the procedure and answered from impression; without them a classification is an assertion.
The arithmetic lands as `engine classify` once the package exists. Until then it is prose that a
model executes, which is the honest description of where it currently is.

---

## Sequencing

1. `state.py` + `verdict` — the framework's state stops being fiction
2. `doctor` — stops new inconsistencies entering while the rest is built
3. `transitions.yaml` + `route` — routing becomes actually deterministic
4. `compile-acceptance` — layer 3 exists before any adapter can weaken it
5. `check-batch`, `validate-canvas`, `drift` — retire the `.sh`/`.ps1` pairs
6. `telemetry`, then `dashboard` — efficiency becomes measurable, then visible
7. `trace`, `plan`

Steps 1 and 2 come before anything else in the v2 programme, including the harness adapters:
`doctor` is what stops the migration itself introducing new drift, and what makes the adapters'
purity check meaningful **while they are being written** rather than six steps later.

The one thing that precedes even this: extracting `core/` from `_praxis/`, so the engine reads
from its final home from the first line. The ordering is in
[`../mvp.md`](../mvp.md) § Full priority ladder.

---

## Decisions

### D-0028 · One Python engine; the `.sh`/`.ps1` pairs are retired — accepted · 2026-08-06
**Context** — three pieces of logic (`gate-verdict`, `sync-check`, `audit-canvas`) exist twice, once
per shell. They already differ in dependency — `yq` versus `powershell-yaml` — and in silent-failure
behaviour, so they are not two implementations of one thing but two things with one name.
**Decision** — a single cross-platform Python package. Python because the hook scripts are already
Python and it is already a prerequisite, so this adds no dependency.
**Rejected** — (a) keeping the pairs and testing both: duplicated logic drifts, and the cost is
paid at every change forever; (b) a compiled binary, which would add a build step and a
distribution problem to a framework that is currently `git clone`.
**Consequences** — ten scripts in three languages collapse into one package that can be unit
tested. Against it: Python becomes a hard runtime requirement for the framework itself, not just
for its hooks, and any harness environment without it loses the engine entirely.

### D-0029 · The gate verdict is invoked by the workflow, never by a hook — accepted · 2026-08-06
**Context** — `gate-verdict.{sh,ps1}` was never called by anything: no hook, no command. Gates
stayed `unknown`, Rule STATE-1 correctly refused to guess, and routing stalled. The framework's most
distinctive component was inert. The instinct is to fix it by wiring it to a hook.
**Decision** — it stays argument-driven and is invoked explicitly at the end of a phase. Rule
VERDICT-WRITE-1 in `helpers.md` is the contract; an agent never hand-edits `gates.*`.
**Rejected** — making it a hook: an event hook knows that a tool finished, not *which gate* ran or
against what output. The information it would need is not present at the event. An earlier version
of `harness-adapters.md` listed it as a hook and contradicted two other documents.
**Consequences** — the verdict has all the arguments it needs and cannot fire spuriously. Against
it: correctness now depends on every workflow author remembering the call — which is why `doctor`
check 4 verifies that every declared reason code has a producer, and why the invocation is part of
the workflow template rather than a convention.

### D-0030 · Execution mode and model tier are columns of the transition table — accepted · 2026-08-06
**Context** — with subagents available on both harnesses, something has to decide whether a phase
runs inline or delegated, and at which model tier. The obvious place is the agent's own prompt.
**Decision** — both live in `transitions.yaml` alongside command, agent and approval mode. `route`
returns them; the adapter executes them.
**Rejected** — letting the agent choose: a model deciding whether to spawn a subagent is a model
making a routing decision, which is precisely the orchestrator antipattern v1.1 removed. It would
also make the choice unreproducible across runs, which is the cost determinism exists to avoid.
**Consequences** — the delegation and tiering strategy is auditable in one file and changeable
without touching a prompt, and `doctor` can check it. Against it: the table grows two columns and
becomes harder to read as prose, which is acceptable now that the prose is generated *from* it
rather than being the source.

### D-0052 · Classification takes the median of size and the maximum of hazard — accepted · 2026-08-07
**Context** — `/task:classify` promotes on `max()` over six criteria, so *files affected > 40*
alone classifies a scaffolding task as Enterprise. The repair the ladder recorded — replace `max()`
with a median over all six — inverts the failure rather than removing it: a one-file cross-system
contract break scores L0 on five criteria, L4 on one, and a median of L0.
**Decision** — split the criteria by what they measure. Size (files, dependencies, stories) takes
the median; hazard (public contract, schema, new architecture component) takes the maximum; the
level is the greater of the two. Reversibility caps the size half at L1. An undetermined criterion
is excluded from its group, never defaulted. The emitted record carries every criterion, both group
levels and which one bound, so the arithmetic is recomputable by `doctor`.
**Rejected** — (a) a plain median over all six: it deflates hazard, which is the costly direction,
and the file count that motivated the fix is only one of six inputs to it; (b) weighting hazard
double inside a single median — five size criteria at L0 still outvote one hazard at L4, and a
weighted median over a duplicated multiset is exactly the operation a model computes differently
between runs; (c) keeping `max()` and only excluding generated files: it fixes the scaffolding case
and leaves every other size criterion still able to promote on its own.
**Consequences** — two rules the fix was going to need disappear, because the median of three
already *is* the two-criteria minimum and an odd count needs no tie-break; and a wrongly-set
reversibility flag cannot under-classify a hazard on its own. Against it: two groups are more to
state than one list, and the split is a judgement about which criteria carry risk — a criterion
filed in the wrong group fails silently, in the direction of the group it was filed in.

### D-0056 · The hazard group measures blast radius, and an unanswered hazard blocks — accepted · 2026-08-07
**Context** — writing the acceptance vectors for D-0052 exposed two gaps in it. First, D-0052 said
an undetermined criterion is excluded from its group and specified the insufficiency rule for size
only; a reference implementation therefore defaulted an all-unknown hazard group to zero, which is
the invented measurement D-0020 forbids, in the one direction that is expensive. Second, applying
`new_architecture` to a greenfield scaffold put it at L3 by the hazard floor, which is heavier than
the work deserves — and lowering the level to avoid phases would have used the classification as a
proxy for the execution plan, which D-0034 separated on purpose.
**Decision** — the hazard criteria measure **blast radius into a running system**, not importance,
so greenfield work reads zero on all three: nothing depends on it and nothing can break. And **any
undetermined hazard criterion blocks** — the classifier refuses, reports `hazard_undetermined`, and
asks. The three questions it asks are the hazard questions, which replaces the generic three the
workflow already prompted for.
**Rejected** — (a) excluding an undetermined hazard as the size group does: symmetric, and it
classifies as though no hazard existed, which is the failure the floor was added to prevent; (b)
blocking only when two or more hazard criteria are unknown: one unknown contract change is enough
to route a breaking change to `/build:quick`; (c) mapping `new_architecture: yes` to L2 to get
scaffolding down: it would lower the level for genuine architectural additions to running systems
too, trading a correct answer in one case for a wrong one in a more dangerous case; (d) blocking on
undetermined *size* criteria as well — those need estimates, and blocking on an expensive question
is friction where blocking on a cheap one is diligence.
**Consequences** — the cheap closed questions are asked before the expensive estimate, the hazard
floor stops being silently satisfiable by ignorance, and scaffolding lands at L2 through a rule
that generalises rather than an exception that does not. Against it: `/task:classify` now refuses
more often, and it refuses at the first command of the cycle, which is the worst place in the loop
to add friction; and "greenfield" is a judgement a model makes, so a task wrongly called greenfield
loses the hazard floor entirely — the mitigation is that the moment anything depends on the work
the reading is no longer available, not that the judgement is verified.

### D-0065 · The engine is a pure core behind four rules, not a layered architecture — accepted · 2026-08-08

**Context** — the engine had no stated structure, and step 4 adds the first module that composes
with another. Two failure modes were available. One is drifting into whatever each module happens
to do, which is how `ROOT` ended up resolved at import time in `check-docs.py` and why testing it
requires rebinding module globals. The other is importing a layered architecture — domain,
application, ports, adapters — onto a package that will be roughly two thousand lines. The second
is the more expensive mistake here, because this engine must pass the maintainability gates it
publishes: indirection costs files, call depth and duplication, and a structure that fails
`complexipy` or `duplicate-code` is not defensible by taste.

**Decision** — four rules, and no directory that exists to name a layer.

1. **The core is pure.** Anything that computes a verdict, a level or a check result takes data
   and returns data. No file reads, no printing, no clock.
2. **All I/O enters as a parameter.** Root, configuration, clock and process runner are passed in
   and never resolved at import. `engine/gates.py` is the first module written under this rule:
   its interpreter and its process runner are arguments, which is why every gate can be enumerated
   and driven in a test without launching one.
3. **One writer per artifact.**
4. **The CLI is the only place that composes, and holds no logic.**

A `Workspace` — root, `Config`, clock — is constructed once at the entry point and passed down.
One object, not a layer. Structure beyond this arrives when a third module needs it, per D-0043:
directories named for layers before anything fills them are the scaffolding this ladder already
rejected at step 3.

**Rejected** — (a) hexagonal or clean architecture with explicit `ports/` and `adapters/`
packages: the seams that genuinely vary here are three — the filesystem, the harness (already a
port by D-0023) and the process boundary — and three seams do not need four packages; (b) passing
`root` to every function separately, which is the same information threaded by hand and reproduces
the coupling the `Workspace` removes; (c) leaving it undecided until the engine is larger, which
is how the import-time `ROOT` happened the first time.

**Consequences** — every module from step 4 on is testable without monkeypatching, and step 6 can
turn `check-docs.py` into `doctor` by making its root a parameter rather than by restructuring it.
The rules are few enough to check in review, which a layered architecture on this scale is not.
Against it: rule 2 makes signatures longer, and "the core is pure" is a convention no linter
enforces — nothing fails the build when a module reads a file it should have been handed.

### D-0066 · One command runs every gate, and an unwired gate is reported — accepted · 2026-08-08

**Context** — the toolchain lived as a comment in `pyproject.toml`, executed by hand, one command
at a time. Two of the commands only work with an argument nobody would guess: `complexipy` needs
`PYTHONIOENCODING` on Windows and cannot be reached by `python -m` at all. Running them one by one
also means reading output rather than exit codes, which is how a `bandit` run that exited 1 was
summarised as green in the same session this was written.

**Decision** — `engine/gates.py` holds the commands as a table and runs all of them. Three states,
the same three the framework defines for any gate: **binding** fails the run, **report** is shown
and never judged — `radon` has no configured threshold, and D-0020 forbids inventing one — and
**unavailable** is declared and printed, never omitted. `cosmic-ray` is unavailable today, and
listing it is what stops "every gate passed" from being true by omission.

**Rejected** — (a) the `pre-commit` framework, which installs each hook in its own isolated
environment: `uv.lock` exists so that a gate result means the same thing on two machines, and a
second resolver gives that up; (b) a git `pre-commit` hook as the primary mechanism, which is
skippable with `--no-verify` and, in `.git/hooks/`, is not versioned — a hook may call this runner
later, but the runner is what has to exist; (c) waiting for `doctor` at step 6, which confuses two
responsibilities: `doctor` is a set of checks and becomes one entry in this table.

**Consequences** — every step close from here runs one command, and the environment traps recorded
in the working notes become configuration instead of memory. The runner found two real defects on
its first execution. Against it: the table is a second place the toolchain is written down, so it
can drift from the runbook comment — which is why a test asserts every documented gate has an
entry, and why the comment now points at the table rather than repeating it.

### D-0064 · The engine reads configuration by required key, with no default — accepted · 2026-08-08

**Context** — `config.yaml` is the single source for tier skips (D-0004) and for a growing share
of what the engine must not invent. In phase 1.3 a workflow document cited `generated_paths` in
that file and the key did not exist; the citation read as if it resolved and nothing failed. The
prose half of that defect is closed by a doctor check on cited keys. The code half had no owner
yet, and the first module to read the file decides which failure mode the rest inherit.

**Decision** — `engine/config.py` exposes `require(path, kind)` and nothing else. It raises when
the path is absent, when it traverses a non-mapping, or when the value is of another type, and
every message names the file, the dotted path and the reason. There is no `get`, no default
parameter, and `bool` is rejected where an `int` was asked for, because `bool` subclasses `int`
and a threshold written `true` would otherwise reach a gate comparison as the number 1. Typed
accessors for individual settings are added when a consumer arrives, not in advance.

**Rejected** — (a) `get(path, default)`, which turns a missing key into a plausible value and is
precisely the phase 1.3 defect expressed in code; (b) modelling the whole document as dataclasses,
which mypy rewards but which fixes the shape of keys nothing reads yet — a key with no consumer
has only the shape we would have assumed for it; (c) validating the file once at startup against
a schema, which moves the failure away from the caller that needed the key and reports it as a
document error rather than as a missing input.

**Consequences** — a gate can no longer run against a value the configuration never supplied, and
`state.py`, `verdict.py` and `doctor.py` inherit that without deciding it again. The bool guard
makes one silent coercion impossible in the one place where a wrong number is invisible. Against
it: every consumer must name the type at the call site, and a genuinely optional setting will have
to be expressed as a key with an explicit value rather than as an absence.

---

## Related

- [`observability.md`](observability.md) — what `telemetry` emits and what the dashboard reads
- [`guardrails.md`](guardrails.md) — the guardrails `verdict` computes, and layer 3's compiler
- [`pdcl-loop.md`](pdcl-loop.md) — the Learn step that consumes the telemetry
- [`adaptive-plan.md`](adaptive-plan.md) — `plan` as the seed of a negotiated proposal
- [`harness-adapters.md`](harness-adapters.md) — why the engine must be harness-neutral, and who executes `execution`
- [`../green-and-efficiency.md`](../green-and-efficiency.md) — determinism as an efficiency mechanism
- [`../decisions.md`](../decisions.md) — global decision index
