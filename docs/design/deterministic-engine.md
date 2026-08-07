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
✗ _praxis/agents/process-analyst.md references
  _praxis/templates/course-correction.md — file does not exist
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

Check 7 keeps the README honest as the framework changes.

**Checks 1, 2, 5 and 8–10 already run**, as three scripts under [`../../tools/`](../../tools/)
written before the engine: `check-docs.py` is the runner and owns the structural checks,
`register.py` owns the decision register, and `consistency.py` owns checks 1–2 — stated values
against reality. They fold in here and are deleted at that point.

They are split across three files for a reason worth keeping: `check-docs.py` reached the 500-line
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

---

## Related

- [`observability.md`](observability.md) — what `telemetry` emits and what the dashboard reads
- [`guardrails.md`](guardrails.md) — the guardrails `verdict` computes, and layer 3's compiler
- [`pdcl-loop.md`](pdcl-loop.md) — the Learn step that consumes the telemetry
- [`adaptive-plan.md`](adaptive-plan.md) — `plan` as the seed of a negotiated proposal
- [`harness-adapters.md`](harness-adapters.md) — why the engine must be harness-neutral, and who executes `execution`
- [`../green-and-efficiency.md`](../green-and-efficiency.md) — determinism as an efficiency mechanism
- [`../decisions.md`](../decisions.md) — global decision index
