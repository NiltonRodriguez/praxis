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
  ledger.py           # cost, tokens, retries, reason codes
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
| `route` | Reads `status.yaml` + `transitions.yaml`, prints the next command. No model | `/praxis:next` as a model call |
| `verdict` | Computes pass/fail from tool output, writes `status.yaml`, counts attempts | `gate-verdict.{sh,ps1}` — and makes it reliable |
| `check-batch` | Counts diff lines against `batch_limits` → `BATCH_LIMIT_EXCEEDED` | Nothing. The reason code exists and nothing computes it |
| `validate-canvas` | Schema-checks the REASONS Canvas | An agent reading it and forming an opinion |
| `drift` | Canvas ↔ code drift detection | `sync-check.{sh,ps1}` |
| `ledger` | Appends tokens, cost, retries, reason codes per cycle | Nothing exists |
| `trace` | Requirement → story → canvas → test matrix | Nothing exists |
| `plan` | Computes the tier-default phase set as the seed of an execution-plan proposal | Hard-coded `phase_skip_rules` application |
| `doctor` | Validates the framework against itself | Nothing — this is how the defects got in |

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
| 8 Test | **Yes** | Suite result and coverage thresholds |
| 9 Review | **Yes** | Finding counts by severity against thresholds |
| 10 Retro | **Yes** | Three outputs exist and are non-empty |

Five of ten fully computable, two partly. Where a model still judges, it supplies the score and
the engine applies the threshold — so at minimum the comparison stops being re-litigated.

### `route` — the table becomes data

`orchestration-rules.md` stops being the source of the transition table. The source becomes
`transitions.yaml`:

```yaml
- when: {phase: architect, gate: 4, status: pass, min_score: 90, levels: [3, 4]}
  then: {command: "/design:ux", agent: ux-designer, approval: approve_always}
- when: {phase: architect, gate: 4, status: pass, min_score: 90, levels: [2]}
  then: {command: "/stories:breakdown", agent: scrum-master, approval: approve_always}
```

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
6. Adapters contain no methodology (see [`antigravity-migration.md`](antigravity-migration.md))
7. Every `Works` row in the README status table names a verifiable file; every
   `Designed, not built` row links a document that exists

Check 7 is the one that keeps the README honest as the framework changes.

### `ledger` — making the efficiency claim falsifiable

```yaml
- cycle: STORY-014
  gate_attempts: {gate_6: 2, gate_7: 3, gate_8: 1}
  reason_codes: [ABSTRACTION_FIRST_VIOLATED, EDGE_CASE_MISSING_FROM_SAFEGUARDS]
  tokens: {input: 184320, output: 21044}
  usd: 1.87
  wall_clock_minutes: 41
```

Written by hooks at cycle close. This is the input to the Learn step in
[`pdcl-loop.md`](pdcl-loop.md), and it is what converts
[`../green-and-efficiency.md`](../green-and-efficiency.md) from an argument into evidence.

Once it exists, claims that are currently asserted become measurable — including SPDD's
"patching costs several times more than regenerating", which is the justification for the
framework's highest-leverage rule and has never been checked.

**Harness dependency, stated plainly.** Token counts must come from the harness. If Antigravity
CLI does not expose per-invocation usage, the ledger records wall-clock time, attempt counts and
reason codes, and the token fields stay null rather than being estimated. An estimated token
count would be exactly the kind of unsupported number this whole effort exists to remove.

---

## What stays with the model

Naming this is as important as naming the rest, because "deterministic where possible" becomes
meaningless if it quietly means "everywhere".

The model keeps: understanding a problem space, writing requirements, designing architecture,
producing a canvas, generating code and tests, assessing whether a requirement is ambiguous,
judging whether a finding is real. Everything that is genuinely inference.

The engine takes: lookups, comparisons, counts, schema validation, file existence, aggregation,
persistence. Everything that has one right answer.

---

## Sequencing

1. `state.py` + `verdict` — the framework's state stops being fiction
2. `doctor` — stops new inconsistencies entering while the rest is built
3. `transitions.yaml` + `route` — routing becomes actually deterministic
4. `check-batch`, `validate-canvas`, `drift` — retire the `.sh`/`.ps1` pairs
5. `ledger` — efficiency becomes measurable
6. `trace`, `plan`

Steps 1 and 2 are worth doing before anything else in the v2 programme, including the harness
migration: `doctor` is what stops the migration itself introducing new drift.

---

## Related

- [`pdcl-loop.md`](pdcl-loop.md) — the ledger's consumer
- [`adaptive-plan.md`](adaptive-plan.md) — `plan` as the seed of a negotiated proposal
- [`antigravity-migration.md`](antigravity-migration.md) — why the engine must be harness-neutral
- [`../green-and-efficiency.md`](../green-and-efficiency.md) — determinism as an efficiency mechanism
