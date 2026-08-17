# Conventions

How this repository is written. Every rule here is either enforced by a check or stated as a
judgement nothing can enforce — and which of the two it is, is written next to it.

**This governs PRAXIS itself.** [`../core/guidelines/dev-guidelines.md`](../core/guidelines/dev-guidelines.md)
governs the code PRAXIS helps a consumer build. They are separate because the audiences are
separate: a consumer does not need to know how our reason codes are named, and we need rules
about our own verifiers that do not apply to anyone else.

Where this document is **stricter** than what the framework asks of consumers, it says so and
why. A framework that publishes a floor it does not stand on is publishing an opinion.

---

## A · Documentation

### The rule that decides everything else

> **An artifact states what is true and why it is true. The register states what changed and
> why it changed.**

Code, design documents and workflow prose are read by someone who was not here when the decision
was made. They describe the system as it is. [`decisions.md`](decisions.md) is the one place that
may speak about the past, because recording change is its entire purpose.

The operational test, and it is mechanical: **delete every `D-NNNN` reference from a docstring. If
what remains no longer explains itself, the docstring was leaning on a document the reader does
not have.**

### What may not appear in code or in `core/`

| Banned | Because |
|---|---|
| A date | It dates the comment, not the behaviour, and reads as stale the day after |
| `ladder step N`, `step N` | A plan position is not a property of the code |
| `used to`, `until`, `no longer`, `was`, `previously` | Migration narrative — belongs to the register |
| A `D-NNNN` carrying the explanation | The reference is attribution; the explanation is the text |

A `D-NNNN` may appear as a **trailing attribution**, never as the reason itself.

```python
# Wrong — the reader must fetch two documents to understand one line.
# It used to be a versioned template, which the ladder step 4 deletion
# removed. See D-0043.

# Right — complete on its own; the reference only says who ruled.
# The shape lives in code because a template is copyable, and anything
# copyable can be filled in by hand, which turns "single writer" from a
# fact into a convention. (D-0043)
```

The same applies to a forward pointer. `unavailable="no session configuration yet; ladder step 22"`
names a plan; `unavailable="mutation testing is not wired yet"` names a state, and a state is what
a reader can act on.

### Comment density

**Docstring on everything public.** What it does, its arguments, what it returns, what it raises.
Google style. This is not negotiable and Ruff enforces it.

**Inline comment only where the code is correct and surprising.** The code already says *what*. A
comment earns its line by saying *why this way and not the obvious way* — and if the obvious way
is not wrong, there is nothing to explain and no comment.

```python
# Earns its line: the obvious call is wrong for a non-obvious reason.
# UNKNOWN_GATE already carries `last_run: None`, so setdefault finds
# the key and leaves the None. A verdict without a run time reads as
# one that never ran.
if block.get("last_run") is None:

# Does not: restates the line below it.
# Load the document
document = load(ws)
```

Design rationale that is longer than the code it explains belongs in
[`design/`](design/), and the module docstring links to it.

### Prose

- Authored Markdown prose wraps at **100 columns**. Tables, links and code fences are exempt.
- Python code at **79 columns**, docstrings at **72**.
- **British or American spelling — pick one per document and hold it.** The repository is
  American outside quoted vendor terminology.
- **No self-assigned quality claims anywhere.** Describe the mechanism; never adjective the
  result. No efficiency figure is published before it is measured.
- **Never invent a threshold. Report the gap.** A number that nobody set is a number nobody can
  defend.

### Diagrams

Mermaid fences are **read** by the verifiers, unlike other fences. A shell transcript illustrates;
an architecture diagram asserts, and an assertion that drifts is a defect.

---

## B · Naming

| Thing | Form | Note |
|---|---|---|
| Python module | `snake_case.py` | **Never a hyphen.** A hyphenated file cannot be imported, which forces a test to reach into module globals instead of calling a function |
| Python function, variable | `snake_case` | |
| Python constant | `SCREAMING_SNAKE` | Module level, immutable, documented with `#:` so it appears in generated docs |
| Python class | `PascalCase` | Exceptions end in `Error` |
| Private helper | `_leading_underscore` | Not exported, not part of any contract |
| Markdown under `core/` | `kebab-case.md` | |
| Design document | `docs/design/<topic>.md` | Singular topic, no `-design` suffix |
| Phase | lowercase verb — `discover`, `build` | The phase *is* the activity |
| Gate key | `gate_N` | `N` is the gate number, never a name |
| Reason code | `SCREAMING_SNAKE` | Stable strings; renaming one is a consumer-visible break |
| Decision | `D-NNNN` | Four digits, global, continuous, never reused |

**The canonical command form is `/praxis-<verb>`** — `/praxis-classify`, `/praxis-build-story` —
and the skill directory carries the same name. See
[`authoring.md`](authoring.md) for why the prefix has no exceptions.

---

## C · Structure

### The four trees, and what each one is allowed to be

```
core/        methodology a model executes. Harness-neutral. No harness path appears here
engine/      the deterministic engine. Pure core, all I/O by parameter
adapters/    one directory per harness: its profile, and the output generated from it
docs/        design, decisions and reference, for people
```

**Nothing under `adapters/` is ever read by a harness in place.** A harness reads its own
directory at the root of the *consumer's* project; installation puts it there. Keeping the
generated tree beside the profile that produced it means one directory holds everything about a
harness — it can be inspected, diffed against another harness, and deleted whole.

### Rules the structure has to keep true

1. **One writer per artifact.** Exactly one module may write a given file. A second writer makes
   the first one's guarantee a convention.
2. **The core computes; the entry point composes.** No module below the CLI resolves a path,
   reads a clock, or finds a configuration file. It receives them.
3. **No default for a required value.** A missing key fails by name. A default turns a missing
   key into a plausible value, and the mistake never surfaces.
4. **A count lives in one place.** Before writing a check that reconciles two copies of a number,
   delete one of the copies. A number that exists once cannot disagree with itself.
5. **No exclusion without a death condition.** Every skip, ignore or omit names what must become
   true for it to be removed, and a check fails when that becomes true. An exclusion outlives the
   reason it was added, silently.

### Budgets

| Surface | Limit | Enforced by |
|---|---|---|
| Python file | 500 lines | `check-docs` |
| `README.md` | 200 lines | `check-docs` |
| Cognitive complexity, per function | 15 | `complexipy` |
| Adapter file, non-invocation prose | 40 lines | `doctor` |
| User-facing commands | 6 | `doctor` |

**A budget is met by splitting the thing, never by raising the number.** Raising a limit so the
code that imposes limits fits inside it is how a gate stops meaning anything.

---

## D · Quality gates

One command runs all of them: `python -m engine.gates`, launched with the interpreter that owns
the toolchain. A gate that cannot be executed is reported as `exit 127`, never skipped —
omitting a gate makes "everything passed" true by absence.

### Binding or report

> **A gate is binding when a failure means exactly one thing and the action is obvious. It is a
> report when the number needs interpretation before anyone can act on it.**

| Gate | What it catches | |
|---|---|---|
| `ruff check` | Lint, imports, docstring style, security triage | binding |
| `ruff format` | Formatting | binding |
| `mypy --strict` | Types | binding |
| `complexipy` | Cognitive complexity over the ceiling | binding |
| `pylint duplicate-code` | Copied blocks | binding |
| `bandit` | Full static security analysis | binding |
| `pip-audit` | Known vulnerabilities in dependencies | binding |
| `pytest + coverage` | Behaviour, and the coverage floor | binding |
| `check-docs` | Structure and consistency of the documents | binding |
| `radon cyclomatic` | Cyclomatic complexity | **report** |
| `cosmic-ray` | Mutation score | not wired |

`radon` is a report because high cyclomatic complexity in a dispatch table is correct, and a
threshold nobody set is a number to look at rather than a verdict. It stays in the run because a
report that disappears is a report nobody reads: the run prints its block count, and a count that
ever reads zero is the check announcing it stopped covering anything.

**Every tool here runs on every platform the framework supports.** A gate that only runs on one
operating system is a gate that only runs sometimes, which is why duplication and mutation are
measured by the tools listed above rather than by the better-known alternatives. The alternatives
and the reason each was rejected are in [`decisions.md`](decisions.md).

---

## E · Tests

**The framework holds itself to the standard it publishes.**
[`../core/guidelines/qa-guidelines.md`](../core/guidelines/qa-guidelines.md) is what PRAXIS asks
of a consumer's test suite; our own suite meets it or exceeds it, and where it exceeds it, that is
deliberate — the engine computes everyone else's verdicts.

### Structure

Every test is **Arrange → Act → Assert**, in that order, once. A test with two Act steps is two
tests wearing one name, and when it fails you cannot tell which behaviour broke.

The three parts are marked by **structure, not by comments**: a fixture or a few setup lines,
one blank line, the call, one blank line, the assertions. Label them with `# Arrange` / `# Act` /
`# Assert` only when a test is long enough that the boundaries stop being obvious — and treat
that as a signal the test is doing too much.

```python
def test_require_refuses_a_bool_where_an_int_was_asked_for(
    cfg: Config,
) -> None:
    """``bool`` is a subclass of ``int`` and must not pass as one."""
    with pytest.raises(ConfigError) as caught:      # Act
        cfg.require("gates.strict", int)
    assert "found bool" in str(caught.value)        # Assert
```

Names describe the behaviour, not the function: `test_{subject}_{condition}_{expected}`, written
as a readable sentence. `test_a_gate_outside_the_defined_range_is_refused` says what breaks when
it goes red; `test_set_gate_2` does not.

### Design techniques

At least one black-box technique per unit under test, chosen because it fits the input — not one
technique applied everywhere:

| Technique | Required where |
|---|---|
| **Equivalence Partitioning** | Any input with valid and invalid classes |
| **Boundary Value Analysis** | **Every numeric limit, length or range.** Test max, max+1, min, min−1 |
| **Decision Table** | An outcome that depends on more than one condition |
| **State Transition** | Anything with a lifecycle — phases, gates, decision status |
| **Error Guessing** | Always, as a complement: null, empty, wrong type, a subclass that lies |

**BVA is the one most easily skipped and the one that pays.** A limit tested only well past its
edge cannot distinguish `>` from `>=`, and neither can 100% branch coverage: both directions of
the branch are exercised, and the off-by-one survives. Where the code says `> MAX`, a test asserts
that `MAX` passes and `MAX + 1` fails.

### Rules

1. **Assert behaviour, never internals.** A test that names a private function has to be rewritten
   by every refactor, which turns the suite into a reason not to refactor.
2. **A new check is proved in both directions before it counts.** Introduce the defect, see the
   check fail and name it; remove it, see it pass. **A freshly written green check and a check
   that does nothing are indistinguishable until you make it fail on purpose.**
3. **Coverage of `engine/` and `tools/` is 100% with branches** — and coverage is a floor, not
   evidence. It proves every line ran, never that an assertion would have noticed if the line were
   wrong.
4. **The mutation score is the evidence coverage is not.** It is the framework's own argument for
   the adversarial test layer, and a suite that has never been mutated has never been measured.
5. **A fixture with no executor is a specification, not a test.** Acceptance vectors count as
   coverage only once something runs them.
6. **Every field in a fixture is computed or clearly marked as not.** A hand-written field sitting
   beside a computed one will be read as computed six months later. A field that *looks* verified
   and is not is worse than one that does not exist.
7. **Tests are independent and order-free.** Own data per test, throwaway directories, no shared
   mutable state.

---

## F · Commits

Conventional commits: `type(scope): subject`, imperative, lower case, no trailing period.
Types in use: `feat`, `fix`, `docs`, `chore`, `refactor`, `test`.

**The subject says what is now true, not what was done.** `set_gate refuses a status the schema
does not define` beats `fixed set_gate validation`.

**Never leave staged what will not be in the next commit.** `git commit` without paths commits the
whole index, so anything staged early rides along with whatever lands next. Staging a directory
has the same failure in miniature: `git add docs/` is not a list of files, it is a guess.

One commit is one reviewable idea, and its tests travel with the code they test.

---

## What no check can enforce

Three things here are judgement, and naming them is the only protection they get:

- **Marking a decision superseded in the first place.** A verifier can confirm that a decision
  marked superseded names a successor that exists. Nothing can notice that a decision nobody
  marked has quietly become false.
- **Whether a comment earns its line.** Density is a limit, not a formula.
- **Whether an artifact has a reader.** An artifact exists only if something computes against it
  or a person actually reads it. Both halves are observations about the world.

---

## Related

- [`decisions.md`](decisions.md) — why the framework is the way it is, and what was rejected
- [`design/`](design/) — how each mechanism works
- [`../core/guidelines/dev-guidelines.md`](../core/guidelines/dev-guidelines.md) — the standards
  PRAXIS asks of the projects it builds
