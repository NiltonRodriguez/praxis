# Design — Guardrails, the Deterministic Floor

**Status: designed, not built.** What tools can compute and enforce without a model: three test
layers, a per-project toolchain profile, computed maintainability, and tamper resistance.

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
it, and it does not even hold as prose: `_praxis/agents/backend-developer.md` grants write access
to `src/**` while `_praxis/agents/test-engineer.md` claims `**/*.test.*`. In the standard
TypeScript layout — `src/checkout.test.ts` — the first glob contains the second.

---

## What exists, and what is missing

Verified by reading, not assumed.

| Already present | Where |
|---|---|
| Line 80% / branch 70% coverage (90/80 critical path), cyclomatic ≤10 | `_praxis/guidelines/qa-guidelines.md` § Coverage Requirements, `_praxis/config.yaml` → `gates` |
| ISTQB risk-based technique selection, pyramid, AAA, mocking policy | `qa-guidelines.md` § Applying Techniques by Risk Level |
| SAST / DAST / dependency scanning with remediation SLAs | `qa-guidelines.md` § Security Testing |
| Formatting, lint, types as pre-commit; ~60-item Definition of Done | `_praxis/config.yaml` → `gates.pre_commit`, `_praxis/governance/definition-of-done.md` |

```
grep -riE "mutation test|mutmut|jqwik|stryker|property-based|hypothesis"  → only v2 design docs
grep -riE "cognitive complexity"                                          → 0 results
```

| Missing | Consequence |
|---|---|
| **Mutation testing** | Coverage says "the line ran". Mutation says "a test would notice if it broke". The gap between the two is where the confidence actually lives |
| **Property-based testing** | Only what someone imagined gets tested |
| **Executable Gherkin** | `_praxis/workflows/test/specialized/gherkin-scenarios.md` has a model *generate* scenarios in Phase 8. Nothing runs them. They are a deliverable, not a gate |
| **Tamper resistance** | The hole above |
| **Cognitive complexity** | Cyclomatic counts paths; cognitive counts what it costs to understand. For generated code the second predicts maintenance cost better, and it is absent |
| **Computed maintainability** | Formatting, lint, types and complexity are DoD checkboxes — text a model evaluates — not verdicts an engine computes |

---

## Three test layers

The answer to "the developer who writes their own tests has an incentive to soften them" is not to
trust them harder. It is to make the other two layers structurally out of reach.

| Layer | Written by | Derived from | Frozen | Can the developer touch it? |
|---|---|---|---|---|
| **1 · Unit / TDD** | developer, red-green-refactor | their own design | never — evolves with the code | **Yes.** It is theirs |
| **2 · Adversarial** | test-engineer | canvas §O and §Safeguards, property-based, mutation analysis over layer 1 | Phase 8 | **No** — write scoping |
| **3 · Acceptance** | **nobody: it is compiled** from canvas §R | human-approved Given-When-Then | **at Gate 6, before code exists** | **No** — immutable |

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
   exists in `_praxis/governance/orchestration-rules.md` §4; only the acceptance suite is new.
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
  mutation_testing:   {tool: mutmut,     threshold: 70, baseline: auto, status: active}
  property_based:     {tool: hypothesis, min_properties_per_module: 1, status: active}
  gherkin_executable: {tool: pytest-bdd, status: active}
  coverage:           {tool: pytest-cov, lines: 80, branches: 70, status: active}
  sast:               {tool: bandit,     status: active}

  # --- maintainability: can it be sustained? a first-class gate ---
  formatting:            {tool: "black+isort", status: active, blocking: true}
  linting:               {tool: ruff,   errors: 0, status: active, blocking: true}
  type_checking:         {tool: mypy,   mode: strict, status: active, blocking: true}
  cyclomatic_complexity: {tool: radon,  max: 10, status: active}
  cognitive_complexity:  {tool: "flake8-cognitive-complexity", max: 15, status: active}
  duplication:           {tool: jscpd,  max_pct: 3, status: active}
```

**Maintainability is an NFR of the same rank as security or coverage.** Today it lives as DoD
checkboxes and pre-commit configuration — text a model evaluates. It becomes a **verdict computed**
by the engine at Gate 7, exactly as coverage is at Gate 8.

### Reference matrix

The framework ships this so a project does not have to research it. Rows are guardrails; a cell is
a suggestion, not a requirement — the profile is what binds.

| Guardrail | Python | Java | TypeScript | Go | C# |
|---|---|---|---|---|---|
| Mutation | mutmut / cosmic-ray | **PIT** | Stryker | go-mutesting | Stryker.NET |
| Property-based | Hypothesis | jqwik | fast-check | rapid | FsCheck |
| Executable Gherkin | pytest-bdd / behave | Cucumber-JVM | Cucumber-js | godog | Reqnroll |
| SAST | bandit | SpotBugs + FindSecBugs | eslint-plugin-security | gosec | Roslyn analyzers |
| Formatting | black + isort | spotless | Prettier | gofmt | dotnet format |
| Lint | ruff | Checkstyle / PMD | ESLint | golangci-lint | Roslyn analyzers |
| Types | mypy strict | *(native)* | tsc strict | *(native)* | *(native)* |
| Cyclomatic | radon | PMD | ESLint complexity | gocyclo | SonarAnalyzer |
| **Cognitive** | flake8-cognitive-complexity | SonarJava | eslint-plugin-sonarjs | **gocognit** | SonarAnalyzer |
| Duplication | jscpd | PMD CPD | jscpd | dupl | jscpd |

Worth noting because it inverts the usual assumption: **Java is better served than Python here.**
PIT is the reference implementation of mutation testing, and cognitive complexity originated in
SonarJava. Flexibility matters for niche languages, not for Java.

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

Extending the taxonomy in `_praxis/governance/orchestration-rules.md` §3. Codes are stable strings.
The review-side codes are in [`review-rubric.md`](review-rubric.md).

| Code | Gate | Meaning |
|---|---|---|
| `MUTATION_SCORE_BELOW_THRESHOLD` | 8 | `score < guardrails.mutation_testing.threshold` |
| `MUTATION_BASELINE_REGRESSION` | 8 | Score fell relative to the previous cycle |
| `GHERKIN_SCENARIO_FAILING` | 8 | A compiled acceptance scenario does not pass |
| `PROPERTY_TEST_MISSING` | 8 | A module below `min_properties_per_module` |
| `ACCEPTANCE_DRIFT` | 6, 7, 8 | `.feature` modified with no paired canvas §R change |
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

---

## Related

- [`review-rubric.md`](review-rubric.md) — what a reviewer does on top of this floor
- [`deterministic-engine.md`](deterministic-engine.md) — `compile-acceptance` and the computed verdicts
- [`observability.md`](observability.md) — where gate states and guardrail metrics are recorded
- [`harness-adapters.md`](harness-adapters.md) — write scoping per harness
- [`adaptive-plan.md`](adaptive-plan.md) — the opt-in extension mechanism the profile populates
- [`../decisions.md`](../decisions.md) — global decision index
