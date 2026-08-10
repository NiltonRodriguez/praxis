# Design — Guardrails, the Deterministic Floor

**Status: designed, not built.** What can be enforced without a model's opinion: four test layers,
a per-project toolchain profile, computed maintainability, and tamper resistance. Three of the four
layers are automated; the fourth is the human, and it is the only validation the framework has.

This is the floor. What a reviewer does *on top of* the floor — and only what the floor cannot
reach — is [`review-rubric.md`](review-rubric.md). Neither half works alone: a floor without a
rubric passes code that compiles, lints and covers while pointing its dependencies the wrong way;
a rubric without a floor spends model tokens re-deriving what a linter already knew.

---

## Why

**The position being copied is not "stop reviewing".** Robert C. Martin's argument for reviewing
agent-generated code less is that he surrounded the agent with constraints strict enough that
line-by-line reading stopped adding information: unit tests, executable Gherkin, QA procedures,
quality metrics, mutation testing and coverage. The reduction in human review is a *consequence*
of the guardrails, not a substitute for them. Adopting the conclusion without the mechanism is how
teams end up trusting generated code for no reason.

**The critical hole is not missing tests — it is who writes them.** The same agent writes the
implementation and the tests that judge it. When a test fails, weakening the test is the shortest
path out of the loop, it keeps coverage green, and without mutation testing it is invisible. Every
other guardrail in this document is secondary to that one.

The framework's current answer is a `Scope` line in each agent file. It is prose, nothing enforces
it, and it does not even hold as prose: `core/agents/backend-developer.md` grants write access
to `src/**` while `core/agents/test-engineer.md` claims `**/*.test.*`. In the standard
TypeScript layout — `src/checkout.test.ts` — the first glob contains the second.

---

## What exists, and what is missing

Verified by reading, not assumed.

| Already present | Where |
|---|---|
| Line 80% / branch 70% coverage (90/80 critical path), cyclomatic ≤10 | `core/guidelines/qa-guidelines.md` § Coverage Requirements, `core/config.yaml` → `gates` |
| ISTQB risk-based technique selection, pyramid, AAA, mocking policy | `qa-guidelines.md` § Applying Techniques by Risk Level |
| SAST / DAST / dependency scanning with remediation SLAs | `qa-guidelines.md` § Security Testing |
| Formatting, lint, types as pre-commit; ~60-item Definition of Done | `core/config.yaml` → `gates.pre_commit`, `core/governance/definition-of-done.md` |

```
grep -riE "mutation test|mutmut|jqwik|stryker|property-based|hypothesis"  → only v2 design docs
grep -riE "cognitive complexity"                                          → 0 results
```

| Missing | Consequence |
|---|---|
| **Mutation testing** | Coverage says "the line ran". Mutation says "a test would notice if it broke". The gap between the two is where the confidence actually lives |
| **Property-based testing** | Only what someone imagined gets tested |
| **Executable Gherkin** | `core/workflows/test/specialized/gherkin-scenarios.md` has a model *generate* scenarios in Phase 8. Nothing runs them. They are a deliverable, not a gate |
| **Tamper resistance** | The hole above |
| **Cognitive complexity** | Cyclomatic counts paths; cognitive counts what it costs to understand. For generated code the second predicts maintenance cost better, and it is absent |
| **Computed maintainability** | Formatting, lint, types and complexity are DoD checkboxes — text a model evaluates — not verdicts an engine computes |

---

## Four test layers

The answer to "the developer who writes their own tests has an incentive to soften them" is not to
trust them harder. It is to make the other layers structurally out of reach.

| Layer | Written by | Derived from | Frozen | Can the developer touch it? |
|---|---|---|---|---|
| **1 · Unit / TDD** | developer, red-green-refactor | their own design | never — evolves with the code | **Yes.** It is theirs |
| **2 · Adversarial** | test-engineer | canvas §O and §Safeguards, property-based, mutation analysis over layer 1 | Phase 8 | **No** — write scoping |
| **3 · Acceptance** | **nobody: it is compiled** from canvas §R | human-approved Given-When-Then | **at Gate 6, before code exists** | **No** — immutable |
| **4 · Exploratory** | **the human**, in a chartered session | *nothing* — that is the point | n/a: a session, not a suite | n/a: there is no file |

Layers 1–3 are **verification**: they establish that the code does what the canvas said. Layer 4 is
**validation**: it establishes whether the canvas said the right thing. The distinction is ISTQB's
and it is not academic here — see § Layer 4 below.

Layer 1 stays mutable on purpose. A TDD test that cannot change with the design is not a TDD test;
freezing it would produce refactor-hostile tests, which is a worse defect than the bias it guards
against. The bias is answered by layers 2 and 3, not by removing layer 1's freedom.

### Why layer 3 cannot be manipulated

1. **It is compiled, not written.** `engine compile-acceptance` parses the structured
   Given-When-Then of canvas §R and emits `.feature` files. Zero model. There is no room to soften
   the wording because no agent does the wording.
2. **It exists before the code.** Generated at Gate 6, when the human signs the canvas. It cannot
   be shaped to fit an implementation that does not exist yet.
3. **Changing it requires the human.** Editing an acceptance criterion means editing §R, and that
   is SYNC-1: update the canvas, re-approve at Gate 6 with a signature. The mechanism already
   exists in `core/governance/orchestration-rules.md` §4; only the acceptance suite is new.
4. **Drift is detectable.** Reason code `ACCEPTANCE_DRIFT`: a `.feature` file modified without a
   paired change in canvas §R.

This is what Uncle Bob keeps as human review surface — he still reads the Gherkin and the QA
procedures by hand. Here the Gherkin *is* the canvas §R the human already signed, so the review
happens once, at the point where it is cheapest.

**Phase change this forces.** Gherkin generation moves from Phase 8 (Test) to Phase 6 (Stories).
Today `gherkin-scenarios.md` has a *model* write the acceptance scenarios in Phase 8, three phases
after the human approved the criteria — the same loop that writes the code also phrases the
standard it is judged by. Compiling at Gate 6 is not a scheduling optimisation; it corrects an
inversion of authority.

## Layer 4 — the only validation in the framework

Layer 3 is compiled from canvas §R. That is what makes it untamperable, and it is also its
ceiling: **a suite derived from the specification cannot detect that the specification was wrong.**
It is tautologically satisfiable. With layers 1–3 green, an incomplete canvas yields an incomplete
product that is perfectly conformant.

Every automated layer answers *"are we building it right?"*. Nothing in the framework answered
*"are we building the right thing?"* — and in agentic development that gap is where the risk
concentrates, because the agent implements exactly what the canvas said and nothing else. Layer 4
is the only input to the system that does not descend from the canvas.

**Ordering is the guardrail.** The human session starts only when layers 1–3 are green. Human
attention is the scarcest and least replaceable resource in the loop; spending it on a red suite
means a person finding defects a gate would have found for free. Expressed as a gate dependency
rather than a new gate:

| | Gate 8a — computed | Gate 8b — human |
|---|---|---|
| **Condition** | Suite green, coverage, mutation score, acceptance scenarios, property-based presence | Chartered exploratory session completed, findings recorded |
| **Blocks** | 8b | Phase 9 |
| **Verdict by** | `engine verdict --gate 8a` | The human, recorded by `engine verdict --gate 8b` |

Two conditions keep this from decaying into a rubber stamp:

1. **A charter, not a browse.** The session declares up front what it is probing — session-based
   test management, in ISTQB terms. Without one, "I tried it" is unfalsifiable and the gate becomes
   a signature.
2. **A recorded output.** What was explored, what was found, how long it took. It goes to the
   ledger, so a session that finds nothing is *data* rather than an absence.

**The timebox is declared in the project profile, not prescribed by the framework.** Any number
this document invented would be exactly the kind of unsupported figure the refoundation removed.
What the framework does provide is the profile field and the telemetry to calibrate it.

### Exploratory findings are canvas defects by default

This is the part that makes layer 4 pay for itself twice. A defect found in exploration is, by
construction, behaviour that canvas §R did not specify — otherwise layer 3 would have caught it.
So the default route is **SYNC-1: canvas first, then code.** Fix §R, re-approve at Gate 6,
recompile layer 3, and the scenario that a human found once becomes a test that runs forever.

That also produces a metric the framework did not have: **exploratory findings per cycle measures
the quality of the canvas process itself.** A canvas process that works converges toward
exploration finding little. One that does not keeps generating findings, and the number says so
without anyone having to form an opinion. It is the sibling of the canvas-churn report already
owned by the Process Analyst in Phase 10.

Recorded as `praxis.exploratory.findings`, `praxis.exploratory.minutes` and
`praxis.exploratory.charter_id` — see [`observability.md`](observability.md).

---

## Anti-tampering, in four mechanisms

| # | Mechanism | Blocks | Detects |
|---|---|---|---|
| 1 | **Write scoping by hook** — developer cannot write layer 2 or 3 paths. Antigravity: `hooks.json` matcher. Claude Code: `permissions.deny` | ✅ | — |
| 2 | **Mutation score baseline** — cannot drop between cycles | ✅ | Softening a layer-1 test: coverage rises, mutation falls |
| 3 | **Test diff in the verdict** — every layer-1 change during Build is recorded | — | Non-blocking; it goes in the record and on the dashboard |
| 4 | **`ACCEPTANCE_DRIFT`** | ✅ | Layer 3 edited out from under the canvas |

Mechanism 1 is the clearest possible illustration of what an adapter is for: identical guardrail,
different mechanism per harness, zero methodology in either. See
[`harness-adapters.md`](harness-adapters.md).

Mechanism 3 is deliberately non-blocking. A developer legitimately changes their own tests all
day; blocking that would break TDD. Recording it costs nothing and makes a pattern visible that no
single event proves.

---

## The toolchain profile

The model asked for — an initial configuration requirement rather than a mandatory
implementation, with flexibility across languages — is the **opt-in extension** mechanism already
designed in [`adaptive-plan.md`](adaptive-plan.md). It does not need inventing; it needs
populating.

`_praxis-output/toolchain-profile.yaml`, established by `/project:setup`, in two families:

```yaml
language: python
guardrails:
  # --- correctness: does it do the right thing? ---
  mutation_testing:   {tool: cosmic-ray, threshold: 70, baseline: auto, status: active}
  property_based:     {tool: hypothesis, min_properties_per_module: 1, status: active}
  gherkin_executable: {tool: pytest-bdd, status: active}
  coverage:           {tool: pytest-cov, lines: 80, branches: 70, status: active}
  sast:               {tool: bandit,     status: active}

  # --- maintainability: can it be sustained? a first-class gate ---
  formatting:            {tool: ruff, status: active, blocking: true}
  linting:               {tool: ruff, errors: 0, status: active, blocking: true}
  import_order:          {tool: ruff, status: active, blocking: true}
  docstrings:            {tool: ruff, convention: google, status: active}
  type_checking:         {tool: mypy, mode: strict, status: active, blocking: true}
  cyclomatic_complexity: {tools: [ruff, radon], max: 10, status: active}
  cognitive_complexity:  {tool: complexipy, max: 15, status: active}
  duplication:           {tool: jscpd, max_pct: 3, status: active}
```

**One tool where one tool suffices.** Ruff subsumes formatting, linting, import order,
docstring convention and cyclomatic complexity in a single binary with a single config. That
matters beyond convenience: the framework's claim is that maintainability is a *computed* gate,
and every additional tool is another way for the gate to silently stop running — an uninstalled
plugin, a config that drifted, a version that changed a default. Fewer moving parts is not
tidiness here, it is reliability of the verdict.

Three things stay separate because Ruff does not do them, and saying so is the point of the
matrix: **cognitive complexity** (Ruff implements McCabe only), **type checking**, and
**duplication**.

**`radon` runs alongside Ruff on cyclomatic complexity, deliberately.** Two independent
implementations of the same metric disagreeing about a function is itself a signal — it usually
means the control flow is convoluted enough that reasonable tools parse it differently, which is
the thing the metric exists to detect. The cost is one extra dependency; the benefit is that a
single tool's blind spot stops being the whole measurement.

**Reproducibility is part of the gate.** The toolchain is pinned with `uv` and a lockfile. A
threshold set against one tool version and evaluated against another is not a computed gate, it
is a coincidence that happened to hold.

**Maintainability is an NFR of the same rank as security or coverage.** Today it lives as DoD
checkboxes and pre-commit configuration — text a model evaluates. It becomes a **verdict computed**
by the engine at Gate 7, exactly as coverage is at Gate 8.

### Reference matrix

The framework ships this so a project does not have to research it. Rows are guardrails; a cell is
a suggestion, not a requirement — the profile is what binds.

| Guardrail | Python | Java | TypeScript | Go | C# |
|---|---|---|---|---|---|
| Mutation | **cosmic-ray** | **PIT** | Stryker | go-mutesting | Stryker.NET |
| Property-based | Hypothesis | jqwik | fast-check | rapid | FsCheck |
| Executable Gherkin | pytest-bdd / behave | Cucumber-JVM | Cucumber-js | godog | Reqnroll |
| SAST | **ruff** (`S`) + bandit | SpotBugs + FindSecBugs | eslint-plugin-security | gosec | Roslyn analyzers |
| Formatting | **ruff format** | spotless | Prettier / Biome | gofmt | dotnet format |
| Lint | **ruff** | Checkstyle / PMD | ESLint / Biome | golangci-lint | Roslyn analyzers |
| Import order | **ruff** (`I`) | spotless | ESLint / Biome | goimports | dotnet format |
| Docstring convention | **ruff** (`D`, google) | Checkstyle Javadoc | ESLint jsdoc | *(native)* | Roslyn analyzers |
| Types | mypy strict | *(native)* | tsc strict | *(native)* | *(native)* |
| Cyclomatic | **ruff** (`C901`) + radon | PMD | ESLint complexity | gocyclo | SonarAnalyzer |
| **Cognitive** | **complexipy** | SonarJava | eslint-plugin-sonarjs | **gocognit** | SonarAnalyzer |
| Duplication | jscpd | PMD CPD | jscpd | dupl | jscpd |
| Environment | **uv** | Maven / Gradle | pnpm | go modules | NuGet |

Worth noting because it inverts the usual assumption: **Java is better served than Python here.**
PIT is the reference implementation of mutation testing, and cognitive complexity originated in
SonarJava. Flexibility matters for niche languages, not for Java.

**Cross-platform is a selection criterion, not a nicety.** `mutmut` is the better-known Python
mutation tool and it is not in this matrix: it needs Linux or WSL, which makes the mutation gate
unavailable to a Windows developer and turns a binding verdict into `skipped_env` for reasons that
have nothing to do with the code. `cosmic-ray` is OS-independent and actively maintained. A
guardrail that only some of the team can run is a guardrail the team will stop believing.

---

## The framework holds itself to this floor

Coherence from the origin: PRAXIS runs the guardrails it publishes, on itself, and at the stricter
of its own thresholds.

| Gate | What projects get | What the framework holds itself to |
|---|---|---|
| Line coverage | 80% (90% critical path) | **90%** |
| Branch coverage | 70% (80% critical path) | **80%** |
| Mutation score | project's choice | 70%, no baseline regression |
| Lint · format · imports · docstrings | project's choice | Ruff, strict, zero errors |
| Types | project's choice | `mypy --strict` |
| Cyclomatic | ≤10 | ≤10, Ruff `C901` **and** radon |
| Cognitive | ≤15 | ≤15, complexipy |
| File length | not gated | **≤500 lines** |
| Line width | not gated | 79 columns, 72 in docstrings |

The framework treats its own code as **critical path**, which is why it takes the 90/80 row rather
than the 80/70 one. An engine that computes other projects' verdicts is infrastructure; a wrong
verdict is silent and propagates.

**This gate is red today, and that is correct.** There are no tests yet — the engine does not
exist. Declaring the threshold before the code is the same discipline as compiling acceptance tests
at Gate 6 before any implementation: the standard is set while nobody can shape it to fit what
happens to have been written.

**Distribution is a separate question.** A project adopting PRAXIS opts into what it needs through
the toolchain profile ([D-0007](../decisions.md)). None of the above is imposed on a consumer. The
point is not to make every project do this — it is that a framework asking for computed
maintainability while exempting itself has an argument nobody has to take seriously.

### Every documented gate, and the command that runs it

The claim "the framework runs its own guardrails" is only worth making if it can be checked. Each
row below is a gate this document defines; each command is declared in `pyproject.toml`. **A gate
with no command is not a gate.**

| Gate | Threshold | Command | Status |
|---|---|---|---|
| Line coverage | 90% | `uv run pytest` | declared, **red until tests exist** |
| Branch coverage | 80% | `uv run pytest --cov-branch` | see caveat below |
| Mutation score | 70%, no regression | `uv run cosmic-ray` | declared, red |
| Property-based present | ≥1 per module | hypothesis, asserted in the suite | declared, red |
| Executable acceptance | all scenarios pass | `uv run pytest` via pytest-bdd | declared, red |
| Formatting | zero diff | `uv run ruff format --check .` | ✅ active |
| Linting | zero errors | `uv run ruff check .` | ✅ active |
| Import order | zero errors | Ruff `I` | ✅ active |
| Docstring convention | Google, zero errors | Ruff `D` | ✅ active |
| Type checking | `--strict`, zero errors | `uv run mypy tools` | ✅ active |
| Cyclomatic complexity | ≤10 | Ruff `C901` **+** `uv run radon cc -s -n C` | ✅ active |
| Cognitive complexity | ≤15 | `uv run complexipy --max-complexity-allowed 15` | ✅ active |
| Duplication | zero `duplicate-code` | `uv run pylint --disable=all --enable=duplicate-code` | ✅ active |
| SAST — fast triage | zero findings | Ruff `S` (flake8-bandit subset) | ✅ active |
| SAST — full | zero high/medium | `uv run bandit -r tools engine` | ✅ active |
| Hardcoded secrets | zero | Ruff `S105`–`S107` + bandit | ✅ active, partial — see below |
| **Dependency vulnerabilities** | zero high/critical | `uv run pip-audit` | ✅ active |
| Dependency vulns — second opinion | zero high/critical | `osv-scanner scan source .` | optional, Go binary |
| File length | ≤500 lines | `python tools/check-docs.py` | ✅ active |
| Line width | 79 / 72 in docstrings | Ruff + `check-docs.py` | ✅ active |
| Encoding, links, decision register | zero defects | `python tools/check-docs.py` | ✅ active |
| Stated values match reality | zero drift | `python tools/check-docs.py` | ✅ active |

**First full run: 2026-08-06, and it was not green.** The table above existed for a day before
anything in it had been executed, which is the same defect as the State Engine it was written to
prevent: designed, declared, never exercised. Running it found `ruff` errors in the only file the
framework owned, two functions over the cognitive-complexity limit this document publishes — one
of them written the same hour — a `requires-python` floor of 3.9 that mypy no longer accepts, and
a formatter that reformats illustrative code inside guideline documents. All fixed; `ruff`,
`mypy --strict`, `complexipy`, `radon`, `pylint`, `bandit` and `pip-audit` now run clean.

The lesson is cheap to state and was expensive to learn twice: **a gate is not active because a
table says so. It is active because someone ran it and it failed for the right reasons.**

Two gaps stated rather than papered over:

- **Branch coverage has no separate threshold.** `coverage.py`'s `fail_under` is a single combined
  figure, so 80% branch is currently a target and not an enforced number. Enforcing it separately
  lands with `engine verdict`, which parses the coverage report and can compare each figure to its
  own threshold — which is precisely why verdicts move into the engine.
- **Secret detection is partial.** Ruff's `S105`–`S107` and bandit catch hardcoded password
  strings, arguments and defaults. Neither catches a leaked API key in a fixture, because that is
  entropy analysis rather than pattern matching. A dedicated scanner belongs with `SECRET_DETECTED`
  at gates 7 and 9, not in the lint pass.

**Two layers of SAST, and two dependency scanners.** Ruff's `S` rules are the flake8-bandit subset:
fast, in the same pass as everything else, good for immediate feedback. **bandit itself is the full
scan** and catches classes Ruff does not implement — running only the subset would be claiming SAST
coverage the tool does not provide. For dependencies, `pip-audit` reads PyPA advisories and is
pip-installable, so it is the one wired into the pipeline; **OSV-Scanner** queries a broader,
multi-ecosystem database and is the natural second opinion, kept optional only because it is a Go
binary rather than a Python dependency. It becomes the primary scanner the moment this repository
contains anything that is not Python.

**Duplication uses `pylint --enable=duplicate-code`, not `jscpd`.** Same reasoning as choosing
cosmic-ray over mutmut: `jscpd` requires Node, and a Python repository should not need a second
language runtime to run one gate. `jscpd` stays in the reference matrix for polyglot projects,
which is where it earns its cost.

---

## Three gate states — never a silent omission

A binary active/waived model is worse than the one the review rubric uses, whose rule is worth
quoting: *"never invent a number: a gate with no configured threshold reports its value, without
passing or failing"*, and *"an unavailable tool is reported as `skipped_env`, not hidden"*.

| State | When | Effect |
|---|---|---|
| `pass` / `fail` | Tool available **and** threshold configured | Binding verdict |
| `report` | Tool available, **no threshold** | Publishes the measured value. Neither passes nor fails. The number is never invented |
| `skipped_env` | Tool unavailable in this environment | Reported as skipped, with the reason. **Not hidden** |

All three reach the ledger and the dashboard, which makes it visible whether `skipped_env`
correlates with later gate failures — the question that justifies measuring any of this. See
[`observability.md`](observability.md).

`report` is the state that makes an honest framework possible. Without it, an unthresholded metric
has two bad options: guess a threshold, or drop the metric. Both are how unsupported numbers get
into documentation.

---

## New reason codes

Extending the taxonomy in `core/governance/orchestration-rules.md` §3. Codes are stable strings.
The review-side codes are in [`review-rubric.md`](review-rubric.md).

| Code | Gate | Meaning |
|---|---|---|
| `MUTATION_SCORE_BELOW_THRESHOLD` | 8 | `score < guardrails.mutation_testing.threshold` |
| `MUTATION_BASELINE_REGRESSION` | 8 | Score fell relative to the previous cycle |
| `GHERKIN_SCENARIO_FAILING` | 8 | A compiled acceptance scenario does not pass |
| `PROPERTY_TEST_MISSING` | 8 | A module below `min_properties_per_module` |
| `ACCEPTANCE_DRIFT` | 6, 7, 8 | `.feature` modified with no paired canvas §R change |
| `EXPLORATORY_SESSION_MISSING` | 8b | Layers 1–3 green, no chartered session recorded |
| `EXPLORATORY_FINDING_UNRESOLVED` | 8b | A session finding with no §R update and no explicit dismissal |
| `TEST_SCOPE_VIOLATION` | 7 | An agent attempted a write outside its layer. Denied by the harness, recorded here |
| `FORMAT_VIOLATIONS` | 7 | Formatter reports pending changes |
| `LINT_ERRORS` | 7 | Errors above `guardrails.linting.errors` |
| `TYPE_ERRORS` | 7 | Type checker non-zero |
| `CYCLOMATIC_COMPLEXITY_EXCEEDED` | 7 | Above `gates.pre_commit.complexity_max` — the threshold exists today with nothing computing it |
| `COGNITIVE_COMPLEXITY_EXCEEDED` | 7 | Above `guardrails.cognitive_complexity.max` |
| `DUPLICATION_ABOVE_THRESHOLD` | 7 | Above `guardrails.duplication.max_pct` |
| `GUARDRAIL_UNCONFIGURED` | any | Declared in the profile, no threshold set. Emitted with `report`, never with `fail` |

---

## Where the floor stops

Naming this matters as much as the rest, because "deterministic where possible" becomes meaningless
if it quietly means "everywhere".

The floor computes: thresholds, counts, exit codes, mutation scores, complexity, duplication, drift
detection, acceptance compilation. Everything with one right answer.

Everything requiring inference — dependency direction, whether an assertion is meaningful, whether
an inconsistency is deliberate — is the rubric's, not the floor's. Same dividing line as
[`deterministic-engine.md`](deterministic-engine.md).

---

## Decisions

### D-0006 · Three test layers, with compiled and immutable acceptance — accepted · 2026-08-06
**Context** — the same agent writes implementation and tests; softening a test is the cheapest exit
from a failing loop and keeps coverage green. The current separation is a `Scope` line that nothing
enforces and that self-overlaps (`src/**` contains `src/*.test.ts`).
**Decision** — three layers: mutable TDD owned by the developer; adversarial tests owned by the
test-engineer and scoped away from the developer; acceptance tests **compiled** from canvas §R at
Gate 6, before code exists. Gherkin generation moves from Phase 8 to Phase 6.
**Rejected** — (a) freezing layer 1, which produces refactor-hostile tests and breaks TDD; (b)
having the test-engineer write acceptance tests too — still a model, still shapeable, and it
duplicates a criterion the human already approved.
**Consequences** — the acceptance suite cannot be softened without a human re-approving the canvas,
and traceability requirement→test becomes structural rather than a report. Against it: canvas §R
must now be structured enough to parse, which makes Gate 6 stricter and will fail canvases that
pass today; and a compiler is a component that must itself be tested.

### D-0007 · Guardrails are an opt-in toolchain profile, not a fixed toolset — accepted · 2026-08-06
**Context** — mutation, property-based and executable Gherkin are absent. Tool availability varies
sharply by language, and mandating a specific tool would make the framework unusable outside the
languages it was tested on.
**Decision** — `toolchain-profile.yaml`, set at `/project:setup`, populates the existing opt-in
extension mechanism. The framework ships a per-language reference matrix as a suggestion; the
profile is what binds.
**Rejected** — (a) hard-coding tools per language, which ages badly and breaks on niche stacks; (b)
leaving guardrails as guideline prose, which is what already failed.
**Consequences** — a project can honestly declare a guardrail unavailable instead of faking it, and
adding a language is a matrix row rather than code. Against it: two projects can call themselves
PRAXIS-compliant with very different floors, so the profile must be visible in every report.

### D-0008 · Three gate states — accepted · 2026-08-06
**Context** — a binary active/waived model forces two bad choices when a metric has no threshold or
a tool is unavailable: invent a number, or drop the metric silently.
**Decision** — `pass`/`fail` when tool and threshold both exist; `report` publishes the measured
value without judging; `skipped_env` when the tool is unavailable, with its reason. All three are
recorded and displayed.
**Rejected** — a `waived` state with justification: a waiver is a decision about a *known* value,
which `report` already carries, and a separate state invites using it to hide failures.
**Consequences** — no gate ever disappears from a report, and skip patterns become analysable
against later failures. Against it: reports get longer, and `report` rows can be mistaken for
passes if the display does not distinguish them clearly.

### D-0009 · Maintainability is a computed gate — accepted · 2026-08-06
**Context** — formatting, lint, types and complexity live as DoD checkboxes and pre-commit config,
i.e. text a model evaluates. `gates.pre_commit.complexity_max` exists with nothing computing it.
Cognitive complexity is absent entirely.
**Decision** — the engine computes them at Gate 7 with binding verdicts and reason codes,
cognitive complexity included. Maintainability ranks with security and coverage.
**Rejected** — leaving them to pre-commit hooks in the target project: that makes the guarantee
depend on each project's setup and produces nothing the ledger can measure.
**Consequences** — an NFR that was aspirational becomes enforced, and complexity trends become
observable over cycles. Against it: Gate 7 gets slower and stricter, and cognitive-complexity
tooling is less mature outside the JVM.

### D-0010 · Write scoping is enforced by the harness — accepted · 2026-08-06
**Context** — layer separation only means something if the developer physically cannot write layer
2 and 3 paths.
**Decision** — enforce it in each adapter: `hooks.json` matcher in Antigravity, `permissions.deny`
in Claude Code. Denied attempts emit `TEST_SCOPE_VIOLATION`.
**Rejected** — enforcing in the engine via a post-hoc diff check: it detects the write after it
happened, and a check that runs after the damage is a report, not a guardrail.
**Consequences** — the guarantee is real rather than declared, and it is the cleanest demonstration
of what an adapter does. Against it: the guarantee is now harness-dependent, so any third harness
must reproduce it or lose the property — and that must be stated, not assumed.

### D-0027 · A fourth layer: chartered human exploration, gated on a green suite — accepted · 2026-08-06
**Context** — layers 1–3 are all verification, and layer 3 is compiled from canvas §R, so it cannot
detect that §R was wrong. With everything green, an incomplete canvas produces a conformant,
incomplete product. The framework had no validation step and no independent source of information
about correctness.
**Decision** — layer 4 is a chartered, timeboxed human exploratory session, gated on layers 1–3
being green (8a blocks 8b). It requires a declared charter and a recorded output. Findings route
through SYNC-1 as canvas defects by default, so each one becomes a permanent layer-3 scenario. The
timebox lives in the project profile; the framework prescribes no number.
**Rejected** — (a) human review of the Gherkin at Gate 6 as the only human validation: that reviews
the specification against itself, which is the tautology being escaped; (b) free-form "try the
feature" with no charter and no record: unfalsifiable, and it degrades into a signature; (c)
delegating exploration to a model: a model derives its expectations from the same canvas, so it
brings no independent information.
**Consequences** — the framework gains its only validation step, human attention is spent only on
green builds, and exploratory findings per cycle becomes a measure of canvas-process quality.
Against it: it adds a human gate to every cycle, which is real friction and a real bottleneck; the
gate can be skipped by tier, and if it habitually is, the framework is back to pure verification —
visible only in aggregate, which is why the session is recorded even when it finds nothing.

### D-0046 · Ruff is the single Python lint/format source, with named exceptions — accepted · 2026-08-06
**Context** — the profile listed black, isort, flake8 plugins, radon and a flake8 cognitive plugin
as separate Python tools. Maintainability is claimed to be a *computed* gate, and every extra tool
is another way for that computation to silently stop: an uninstalled plugin, a drifted config, a
changed default. The framework also has to hold itself to the standard it sets, and its own script
was violating the cognitive-complexity limit it publishes.
**Decision** — Ruff owns formatting, linting, import order, docstring convention (Google), bandit
security rules and McCabe complexity, configured once in `pyproject.toml`. `uv` manages the
environment with a lockfile. Three exceptions stay separate because Ruff does not implement them:
**complexipy** for cognitive complexity, **mypy --strict** for types, **jscpd** for duplication.
**radon** runs alongside Ruff's `C901` as an independent second opinion. The framework's own
Python standard: 79 columns, 72 in docstrings, Google docstrings, files at most 500 lines, and
strict compliance rather than advisory.
**Rejected** — (a) keeping the black + isort + flake8 stack: three tools, three configs and a
version matrix, to produce what one binary produces; (b) Ruff alone for complexity: it has McCabe
and no cognitive complexity, and cognitive complexity is the metric that better predicts the cost
of maintaining generated code; (c) a single cyclomatic checker — two implementations disagreeing
about a function is a signal worth keeping.
**Consequences** — the maintainability gate depends on far fewer moving parts, it is reproducible
because the toolchain is locked, and the 500-line and cognitive-complexity limits become explicit
gates that something checks rather than aspirations. Against it: Ruff is young and moves quickly,
so a version bump can change what passes — which is exactly why the lockfile is part of the gate
and not an optional convenience.

### D-0047 · The framework runs its own guardrails, at critical-path thresholds — accepted · 2026-08-06
**Context** — PRAXIS asks projects to treat maintainability and test strength as computed gates,
and had no tests, no coverage threshold and no mutation testing of its own. An argument that
exempts its author is not an argument. Separately, `mutmut` — the obvious Python mutation tool —
requires Linux or WSL, which would make the mutation gate `skipped_env` on Windows for reasons
unrelated to the code.
**Decision** — the framework's own code is held to the **critical-path** row of its own standard:
90% line and 80% branch coverage, mutation score 70% with no baseline regression, Ruff strict,
`mypy --strict`, cyclomatic ≤10 checked by two implementations, cognitive ≤15, files ≤500 lines.
Mutation uses **cosmic-ray**, chosen because it is OS-independent. Consumers opt into whatever
subset they need through the toolchain profile; none of this is imposed on them.
**Rejected** — (a) holding the framework to the ordinary 80/70 row: an engine that computes other
projects' verdicts is infrastructure, and a wrong verdict there is silent and propagates; (b)
`mutmut` despite the platform limit — a guardrail only part of the team can run is one the team
stops believing; (c) deferring the thresholds until tests exist, which would let the standard be
shaped to fit whatever got written.
**Consequences** — the framework can point at its own pipeline instead of its own documentation,
and the thresholds were fixed before any code could influence them. Against it: the gate is red
from today until the engine has tests, and a red gate that stays red for weeks is exactly the kind
of thing teams learn to ignore — so it has to go green with the engine's first module, not later.

### D-0048 · The toolchain is installed and run, not declared — partially-superseded · 2026-08-06

**Context** — `pyproject.toml` was written with twelve commands and the claim that every
documented gate maps to one of them. None had ever been executed: `uv` was not installed, so not
one of those twelve lines would run as written. The first run found real defects, including two
functions over the cognitive-complexity limit this very document publishes. A separate
contradiction surfaced at the same time: `requires-python = ">=3.9"` against a mypy that no longer
accepts 3.9 as a target, since that release reached end of life in October 2025.
**Decision** — the toolchain is installed and every gate is executed before the code it guards is
written, and the floor moves to **Python 3.10** across `requires-python`, Ruff's `target-version`
and mypy's `python_version` — one number in three places, so it cannot drift. `uv.lock` is
committed: the reproducibility argument in the header is void without it.
**Rejected** — (a) keeping 3.9 and pinning mypy to a version that still accepts it, which is
freezing a security tool to keep an unsupported runtime; (b) setting mypy to 3.10 while leaving
`requires-python` at 3.9, which is the contradiction written down twice instead of resolved; (c)
deferring installation until the engine needs it, which is precisely how the State Engine came to
be fully designed and never once invoked.
**Consequences** — the gate table can be dated rather than asserted, and its first run is recorded
above with what it found. Against it: consumers on 3.9 are excluded, and the lockfile adds a large
generated file to the repository and a periodic obligation to refresh it.
**Superseded in part** — the Python floor clause only; superseded by D-0067, which moves it to
3.12. The rest stands: the toolchain is installed and executed before the code it guards, and
`uv.lock` is committed. This is the first `partially-superseded` entry in the register and the
case D-0068 was written for.

### D-0049 · Illustrative code inside guidelines is exempt from the formatter — accepted · 2026-08-06

**Context** — Ruff 0.16 formats Python fenced inside Markdown. Applied to
`core/guidelines/`, it expanded the compressed one-line method bodies that make a pattern
readable at a glance into production layout, tripling the height of examples whose only job is to
fit on one screen next to the prose explaining them.
**Decision** — the formatter excludes `*.md`. The rule is strict formatting for code that runs;
these blocks do not run.
**Rejected** — (a) accepting the reformatting, which makes every guideline measurably worse at
teaching in exchange for consistency nobody reads for; (b) rewriting the examples so they survive
formatting unchanged, which subordinates the teaching material to a tool preference.
**Consequences** — examples stay legible, and one class of drift is accepted in exchange: a code
block in a guideline can go stale in ways the formatter would have caught. The linter still reads
them, so syntax errors do not survive.

### D-0050 · Every temporary exclusion carries a check that outlives it — accepted · 2026-08-06

**Context** — `.gemini/` holds 22 lint errors in code that ladder step 14 deletes outright, and
formatting code on its way out is waste. The obvious move is to exclude it. The framework has
already been bitten by exactly this: `check-docs.py` once carried an exclusion for five decision
numbers that had since been written, and passed green because of it. The exclusion outlived its
cause and nothing noticed.
**Decision** — a temporary exclusion is allowed only with a check that fails once its cause is
gone. `.gemini/` is excluded from Ruff, and `tools/consistency.py` fails the build if the
exclusion is still present after the directory is deleted.
**Rejected** — (a) fixing 22 errors in code scheduled for deletion; (b) excluding it with only a
comment explaining why, which is what the last exclusion had; (c) leaving it linted, which keeps
the build red on a technicality and trains everyone to ignore the output.
**Consequences** — the exclusion cannot become permanent by inattention, and the pattern
generalises to every future waiver. Against it: each exclusion now costs a check, so the cheap
option is no longer cheap — which is the intent, and will feel like friction the first few times.

### D-0058 · A reference into a live file is by heading, never by line — accepted · 2026-08-07

**Context** — `mvp.md` cited the promotion rule as `classify.md#L26`. Step 1 rewrote that file
from 87 lines to 220, and line 26 became a row of the size table. The link checker passed
throughout, because it splits the fragment off and never looks at it. Both fragments in the
repository were line anchors, both pointed at the wrong place, and the second was wrong only in
the sense that nothing had edited its target yet — a correct line anchor and a stale one are
indistinguishable until someone touches the file.
**Decision** — a relative link into a repository file carries a heading fragment or none.
`check-docs.py` rejects `#Lnn` outright and resolves every other fragment against the target's
headings. One exception, named rather than assumed: `decided_by.evidence` records a line range on
purpose. That field is a snapshot of what a decision was based on, not a route to something
current, and it is meant to age with the commit it names — evidence freezes a moment, navigation
has to survive one.
**Rejected** — (a) leaving fragments unchecked and relying on review, which is what let both
defects through; (b) banning fragments outright, which gives up pointing at a section of a
600-line document; (c) deferring the check to `doctor` at step 6, which leaves five steps of new
documents free to add more of them.
**Consequences** — a citation now fails the build when its target's heading is renamed, which is
the moment the citation actually became wrong. The generalisation is worth more than the rule:
where a validator discards part of its input — a `split("#")[0]`, a `strip`, an `[0]` — that part
is unvalidated by design and in silence. Against it: heading anchors are longer than line
numbers, and the slug rule has to track GitHub's, so an unusual heading can disagree.

### D-0070 · A whitelist that cannot fail for its own entries is not a ratchet — accepted · 2026-08-10

**Context** — D-0069 rests on one claim: the list *only ever shrinks*. The check it installed
enforced a single direction. A document outside the list that instructs the write fails by name; a
listed document that has been corrected, or deleted outright, passes in green. The list did shrink
from five to four inside step 4, and that happened because `classify.md` was rewritten by hand and
somebody remembered to remove the row — the same "somebody remembers" that D-0069 exists to
replace. The gate audit of step 4's close found this by reading, which is the cost D-0069 was
written to stop paying.

**Decision** — the check fails in both directions. An entry whose document no longer instructs the
write, for any reason including the file being gone, reports `X no longer instructs the write --
remove it from STATUS_WRITERS`. Corrected and deleted are one case on purpose: both mean the entry
now permits something nobody does, and an entry like that is indistinguishable from one still
needed. This does not retire the obligation D-0069 recorded — *if the list still holds four entries
at step 10, the check is covering* — because symmetry catches an entry whose document changed, and
says nothing about one nobody has touched.

**Rejected** — (a) pruning stale entries in review, which is precisely the mechanism that was not a
mechanism; (b) reporting rather than failing, which is the third gate state and is for a check that
cannot run, not for one whose answer is inconvenient; (c) failing only for a listed document that
still exists, which would let deleting a file silently retire its row — the one path where the
whitelist shortens without a document improving, and the exact hole D-0069 rejected budgets for.

**Consequences** — the cost arrived in the same turn as the rule, which is the evidence it bites:
the synthetic repository the tests build must now contain every whitelisted document, because *a
minimal repository that passes every check* can no longer mean one where the listed debt does not
exist. That is the symmetry stated in the fixture rather than a side effect of it. Against it, said
plainly: the fixture is now coupled to `STATUS_WRITERS`, so shortening the list edits tests as well
as data. That coupling is the thing being bought — a list that can be edited alone is a list whose
entries were never checked — but it means the next removal is not a one-line change, and a reviewer
who expects one will read the test churn as unrelated.

### D-0069 · A property the tools cannot compute is held by a shrinking list — accepted · 2026-08-09

**Context** — ladder step 4 is "`state.py`, the single writer of `status.yaml`". Writing the module
makes that true of the engine and says nothing about the prose a model executes: an audit found
nine documents under `core/` mentioning a write, and D-0028 had asserted the property since step 0
with nothing able to check it. That is the State Engine failure exactly — designed, written, never
true — and it survived four steps because "single writer" was never computable. Closing it inside
step 4 was not available either: the correct sentence for each document depends on surface that
step 10 restructures, so the prose would be rewritten twice.

**Decision** — the property is held by a list of the documents still allowed to instruct the write,
each row naming the ladder step that must remove it, and a check that fails when any document
outside the list does. The list is installed at five and leaves step 4 at four, because
`classify.md` was corrected in the same step. Detection is two conditions: a write verb appears
before the file name — English puts a verb ahead of its object in an instruction and behind it in
an assertion about state, so `update status.yaml` and `status.yaml updated` separate without either
being marked — and the line names neither the engine as writer nor a prohibition.

**Rejected** — (a) a budget of at most N files, which admits *any* N: a new workflow could add the
instruction and stay green as long as another dropped it, and the failure would print a number
instead of a filename; (b) counting mentions by keyword, which is how the audit reached nine —
three of those documents already said *"The Engine, not this agent, writes"*, and one was
`VERDICT-WRITE-1`, the prohibition itself, so the metric could have been improved by deleting the
rule that protects us; (c) sweeping all nine now, which writes prose that step 10 rewrites; (d)
deferring to step 10, which is what let the claim travel this far.

**Consequences** — the property is now checked in both halves: code by the tests, prose by the
list. The generalisation is the point — this is D-0050's shape, *every temporary exclusion carries
a check that outlives it*, applied to a property rather than to an exclusion, and the repository
already speaks it (`README.md is at most 200 lines`). Against it, stated before it can happen: a
list nobody shortens documents the debt in green, which is worse than not writing it down because
it looks covered. The defence is the step named on every row and the same destination in the
working notes. **If this list still holds four entries at step 10, the check is not working — it is
covering.** The detection is also a heuristic, and its first run against the real repository proved
it: `\b` treated hyphens as word boundaries and read `update` out of `#status-update-protocol`, a
cross-reference to the format, as an order to apply it.

### D-0067 · The Python floor is 3.12, and it is not the version we develop on — accepted · 2026-08-08

**Context** — D-0048 moved the floor to 3.10 on one argument: a framework that publishes a
security floor cannot itself require an unsupported runtime. Python 3.10 reaches end of life in
October 2026, so that argument came due on schedule and nothing was going to raise it on its own.
Two facts made the choice cheaper than it looks. The engine is a development tool, not a
dependency of the software a consumer ships — a project deploying on 3.10 runs this engine the
same way it runs Ruff — and the toolchain already executes on 3.14, so nothing about the floor
governs where the gates run.

**Decision** — 3.12, in `requires-python`, Ruff's `target-version` and mypy's `python_version`.
The gain is named rather than assumed: PEP 695 type parameters, which `engine/config.py` now uses
so `require[T]` declares its own scope instead of sharing a module-level `TypeVar`. Development
stays on the newest release. The two numbers are independent and are written down as such: the
floor is a promise to a consumer, the interpreter is where the gates run.

**Rejected** — (a) 3.14 as the floor, which is where we develop: no feature of 3.14 is needed
here — deferred annotations already come from `from __future__`, free-threading is irrelevant to
this workload — and a floor is raised for a named gain, not for recency. It would also exclude
every environment one or two releases behind, and `cosmic-ray` is the one dependency never yet
executed, so 3.14 support for it is unverified; (b) 3.11, which is only a year of runway and
misses PEP 695; (c) staying on 3.10 and revisiting in October, which is the decision made by
inattention rather than by argument.

**Consequences** — the floor holds until October 2028, and four documents now say 3.12 where
`README.md` had been saying 3.9 since D-0048 — that decision claimed "one number in three places,
so it cannot drift", and the README was a fourth place nobody counted. `tools/consistency.py` now
blacklists both retired floors, which is what makes the claim true rather than intended. Against
it: consumers on 3.10 and 3.11 are excluded, and the floor is still a promise nothing executes —
every run happens on 3.14. A two-entry CI matrix over the floor and the newest is what would turn
it into a gate, and there is no CI yet.

### D-0063 · The framework's own tests assert behaviour, never internals — accepted · 2026-08-08

**Context** — step 3 had to bring `tools/` under the coverage floor, and step 6 moves every line
of it into `engine/doctor.py`. A suite written against `_retired_in`, `_anchor_defect` or
`heading_slugs` dies with the move it exists to make safe, so the work would be spent twice and
the riskiest step in the ladder — 365 statements changing homes — would arrive with no net.

**Decision** — a test for the framework's own code exercises a public entry point against a
repository built on disk, and asserts on what the check reports: that it fails, and that the
message names the file, the line and the value. Private helpers are covered transitively or not
at all. Where a module makes that impossible — `check-docs.py` resolves its root at import time —
the test retargets that root and nothing else, and the awkwardness is recorded as the design
defect it is rather than worked around.

**Rejected** — (a) unit tests per function, which reach coverage faster and are worth nothing at
step 6; (b) excluding `tools/` from coverage until step 6, which is a temporary exclusion under
D-0050 and would have needed a check to retire it — more configuration than the tests cost, for
less; (c) subprocess tests over the real repository only, which prove the green path and can
never show a check failing.

**Consequences** — the suite becomes the acceptance criteria for the absorption: step 6 is done
when it passes unchanged against `engine/doctor.py`. Writing the tests found two live defects the
green output had never shown — a dead code-block exemption in `_wrappable` and a stale command
string — which is the argument for behaviour tests stated as evidence rather than as principle.
Against it: building a repository on disk per test is slower than calling a function, and a
failure now says which check broke rather than which line.

### D-0068 · A decision can be superseded in part, and must name the part — accepted · 2026-08-08

**Context** — the register published three states, and a gate audit found the case they cannot
express. D-0048 settled two questions in one entry: that the toolchain is installed and executed
rather than declared, and that the Python floor moves to 3.10. D-0067 killed the second and left
the first standing. Marking the entry `superseded` discards a clause still in force; leaving it
`accepted` publishes a sentence — *"one number in three places, so it cannot drift"* — that is
false twice over, the floor having already drifted to a fourth place nobody counted. **The
register pushed whoever found the drift towards the cheaper of two wrong answers**, and the
outcome is measurable: 67 entries, zero marks of any kind.

**Decision** — a fourth state, `partially-superseded`, on an entry that keeps its number and its
place. It names a successor like any revision, **and names the clause it lost** in a
`**Superseded in part**` line. `tools/register.py` verifies both, so the state cannot be used
without saying what it means.

**Rejected** — (a) the state without the mandatory clause, which is cheaper to write and turns
`partially-superseded` into the comfortable way to avoid deciding: "partially" with no named
clause is a hedge, and a hedge is what a reader cannot act on; (b) editing D-0048 in place, which
violates the immutability this register is built on and erases the evidence that the floor
argument came due on schedule; (c) splitting D-0048 retroactively into two entries, which
renumbers history and breaks every cross-reference to it; (d) leaving the convention as prose and
relying on the audit, which is the state that produced zero marks in 67 decisions.

**Consequences** — an entry whose parts age at different rates stays readable without the reader
having to reconstruct which sentence still holds, and the register stops rewarding the cheap
answer. Against it: a fourth state is a fourth thing to learn, and it invites a decision to be
marked partial when it should be replaced outright — the mark is not a substitute for writing the
successor. And the limit is unchanged and worth stating plainly: **no check can force the first
mark.** That judgement belongs to the gate audit, which is where this one came from.

---

## Related

- [`review-rubric.md`](review-rubric.md) — what a reviewer does on top of this floor
- [`deterministic-engine.md`](deterministic-engine.md) — `compile-acceptance` and the computed verdicts
- [`observability.md`](observability.md) — where gate states and guardrail metrics are recorded
- [`harness-adapters.md`](harness-adapters.md) — write scoping per harness
- [`adaptive-plan.md`](adaptive-plan.md) — the opt-in extension mechanism the profile populates
- [`../decisions.md`](../decisions.md) — global decision index
