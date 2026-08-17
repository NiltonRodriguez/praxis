# Authoring

How a PRAXIS component is written. [`conventions.md`](conventions.md) governs the Python we
write and the documents we write for people; this governs **the prose a model executes** and the
wiring that carries it to a harness.

The two are different disciplines. Python is read by an interpreter that fails loudly on a
mistake. A workflow is read by a model that will do *something* with an ambiguous instruction and
never report that it was ambiguous. Authoring here is closer to designing an interface than to
writing documentation.

**One rule sits above all the others**: an authored instruction is written to be executed, not
only read. If two competent readers can follow it and produce different artifacts, it is not
finished.

---

## A · The two trees

```
core/     prose a model executes. No harness path, no executable, no vendor name
engine/   logic a machine executes. Typed, tested, gated
```

**`core/` contains no executable file.** Not shell, not PowerShell, not Python. Everything that
computes lives in `engine/`, and that is what lets `core/` travel to any harness without
translation. A check enforces it, because an invariant that is true today and unwatched is an
invariant with a date on it.

**`core/` names no harness.** No `.claude/`, no `.agents/`, no vendor product name, no
harness-specific command spelling. A profile translates; the core does not know who is reading.

---

## B · Every component declares itself

Each file under `core/` opens with YAML frontmatter. The generator reads it, `doctor` validates it
against the schema for its type, and no component may carry a field its type does not define — an
unknown key is a typo or a convention nobody agreed to, and both should fail.

**This frontmatter is input to the generator. It never ships verbatim.** A generated skill carries
only fields the Agent Skills standard defines, and everything PRAXIS needs travels inside
`metadata` — the standard's free-form map, read by our own tooling and not acted on by a harness.

The evidence for that rule differs by harness, and the difference is the reason for it:

| | Claude Code | Antigravity |
|---|---|---|
| Unknown top-level field | **Hard error** on packaging or upload | **Undocumented** |
| `metadata` free-form map | Documented and sanctioned | Not mentioned |

One harness rejects an invented field outright; the other does not say. Relying on an undocumented
behaviour to be tolerant is how this framework once mapped a hook to an event that did not exist.
The six standard fields are the only ones documented as safe in one and not contradicted in the
other, so they are the whole surface.

```yaml
# core/workflows/task/classify.md  — authored, read by the generator
name: praxis-classify
type: workflow
phase: pre-routing
gate: null

# generated skill  — only what the standard defines
name: praxis-classify
description: "Classify a task into a PRAXIS level"
metadata:
  type: workflow
  phase: pre-routing
  gate: null
```

Putting a PRAXIS field at the top level of a generated skill is not a style mistake: packaging or
upload fails outright. A check verifies that generated frontmatter carries standard fields only.

### Quoting

**Any value containing a colon is quoted.** Not only where YAML strictly requires it — everywhere,
without judgement calls.

```yaml
description: "Classify a task: hazard first, then size"   # quoted
description: Classify a task before routing                # no colon, bare is fine
```

An unquoted colon inside a value is read as the start of a new key, and the failure surfaces far
from its cause — a description that silently becomes a malformed mapping, most often on Windows.
The rule is stated as *any colon* precisely so nobody has to remember which colons are the
dangerous ones.

### Naming: everything carries the `praxis` prefix

**Every command is `/praxis-<verb>`, and every skill directory is `praxis-<verb>/`.** One prefix,
no exceptions, including the bare entry point `/praxis`.

| | |
|---|---|
| Skill directory | `praxis-classify/`, `praxis-build-story/`, `praxis-status/` |
| Command | `/praxis-classify`, `/praxis-build-story`, `/praxis-status` |
| Component `name` | matches the directory exactly |

The prefix is not decoration. A harness puts every skill from every source into one flat command
namespace, so an unprefixed `/status` or `/sync` collides with whatever else the user installed,
and a mixed surface where some commands announce their origin and others do not is a surface
nobody can reason about.

The command comes from the **directory name** — that is why the directory carries the prefix and
why the two must match. Packaging PRAXIS as a harness plugin would yield a `praxis:` namespace
without prefixed directories, but that is a distribution choice, and the prefix is what works
identically whether or not it is made. A profile declares how its harness spells the command; no
component outside a profile writes a harness-specific spelling.

### Fields every type carries

| Field | Purpose |
|---|---|
| `name` | Stable identifier, `kebab-case`. Renaming one is a consumer-visible break |
| `description` | One sentence, imperative, no marketing. Both harnesses surface this to a user |
| `type` | `agent` · `workflow` · `template` · `guideline` · `governance` |
| `load` | `always` or `jit` — see § C |

### Fields by type

| Type | Adds |
|---|---|
| `agent` | `phases` · `tier` · `writes` · `reads` |
| `workflow` | `phase` · `agent` · `command` · `inputs` · `outputs` · `gate` |
| `template` | `produces` — the artifact path pattern it fills |
| `guideline` | `domain` |
| `governance` | `applies_to` — the levels it binds |

```yaml
---
name: task-classify
description: Classify a task into a PRAXIS level before an implementation command is chosen
type: workflow
load: jit
phase: pre-routing
agent: task-classifier
command: /task:classify
inputs: [description]
outputs: [last_classification]
gate: null
---
```

**`writes` is a contract, not documentation.** It is the list a write-scoping hook is generated
from, so an agent that writes outside its declaration is denied by the harness rather than
reported afterwards. That only works if the field is exact.

---

## C · Progressive disclosure

**Every component declares when it is loaded, and the budget follows from that.**

| `load` | Meaning | Budget |
|---|---|---|
| `always` | In context for every session, whatever the task | **100 lines, hard** |
| `jit` | Pulled in when the phase, level or domain calls for it | **500 lines** |

**The unit of loading is the file, not the section.** A harness loads a component whole and keeps
it in the conversation for the rest of the session — it is not re-read and not evicted. Numbering
sections does not make them separately loadable, so a large component costs its full size from the
first moment any part of it is needed. The 500-line ceiling is the harness vendors' own guidance
for a loadable unit, not a number invented here.

Above 500 a component becomes **a directory: an index plus parts**, never an exception. The index
carries the frontmatter and a table saying what each part covers and when to load it; each part is
a loadable unit under the same ceiling.

```
core/guidelines/design-patterns/
  index.md      frontmatter, and a table of what each part covers
  creational.md
  structural.md
  behavioural.md
```

**This splits loading without splitting ownership.** One directory per domain is still one
maintenance surface per domain, and a consumer still sees one guideline per domain — the parts are
an addressing mechanism, not a reorganisation. Turning a domain into a scatter of loose files
would trade a context problem for a navigation problem, which is a worse trade.

**`always` is the expensive list and it is short by construction.** A component earns `always` only
if a session that never loaded it would take a wrong action — not if it is merely useful.
Everything else is `jit`, and a `jit` component says in its own first lines what makes it relevant,
so the decision to load it can be made without loading it.

This is also the answer to a component that is cited everywhere: heavy citation is evidence that
its content belongs in the always-on layer or that the file serves more than one consumer and
should be split by consumer. It is not evidence that the path is fragile.

---

## D · How each type is written

### Common to all

- **Imperative, present, second person.** *"Answer the three hazard questions"*, not *"the agent
  should answer"*. An instruction phrased as a description is one a model may narrate instead of
  perform.
- **Tables over paragraphs** wherever the content is a mapping. A table with disjoint cells cannot
  be read two ways; a paragraph describing the same mapping can.
- **Declare the order when the order is part of the rule**, and say that it is. Otherwise a reader
  is free to reorder and will.
- **State the refusal path.** Every instruction that can encounter an unanswerable input says what
  to emit when it does. Silence here is what produces a confident wrong answer.
- **Never invent a value; report the gap.** If a threshold, a count or a criterion is not
  available, the instruction says to stop and report — never to estimate.
- **An ambiguity is a defect to report, not a choice to make.** If an observation satisfies two
  cells of a table, the table is wrong: report it and stop.

### `agent`

A role, its phases, what it may read and write, and the verdict it emits. **An agent never routes.**
It does not decide what runs next and does not tell the user what to invoke. It produces an
artifact and a verdict block; the engine computes the route.

An agent does not write `status.yaml`. It emits the verdict; the engine persists it. An agent must
not state that a record was made unless the engine confirmed it — a claimed-and-missing record is
worse than none, because the next step trusts it.

### `workflow`

Purpose · inputs · procedure · output · worked examples. The procedure is numbered when order
binds, and the output block is shown **literally** — the exact shape to emit, with every field
present and `null` spelled as a value rather than left out.

A workflow that defines a rule carries at least one worked example per mechanism the rule
contains, and links to the fixture that holds the full set. A rule with no executable fixture is a
specification; it becomes a test when something runs it.

### `template`

Frontmatter the artifact will carry, then the sections, with `{placeholders}` in braces. A
template shows shape and never argues for it — the argument belongs in the design document.

### `guideline`

Knowledge the framework teaches. Sections are numbered (`§N.M`) so other components can cite a
part rather than the file. Guidelines are always `jit`.

### `governance`

Rules that bind, with the levels they bind at. Written as conditions that can be checked, not as
principles that must be interpreted.

---

## E · Executables and wiring

### The two layers

| | What it is | Where | Varies by harness |
|---|---|---|---|
| **Logic** | Classification arithmetic, verdict computation, state writes, routing | `engine/` | No |
| **Adhesion** | Read the harness payload, call the engine, return the shape that harness expects | generated shim | Yes |

**A shim may not branch on domain state.** It reads the payload, calls **one** engine entry point,
and maps the result. A conditional about levels, gates or phases inside a shim is logic that
escaped, and it is the only thing that can make two harnesses disagree about a rule.

Because what varies is declarative — input channel, response shape, verb vocabulary — the shim is
**generated from the profile**, not written twice.

### Invocation

The default form is `python -m engine.<module>`, and the profile declares the exact string.

`python -m` puts the working directory on the import path, so it runs against a copied tree with
nothing installed — which is how the framework arrives in a project. A console entry point is also
exposed for anyone who installs the package, but it is not the default: it requires the right
environment to be active at the moment a harness fires a hook, and that is not something the
framework controls.

### Skill-scoped scripts

A harness may expect a script beside the skill that uses it, in a `scripts/` directory. That file
is a **generated shim**. If a skill appears to need a computation of its own, the computation is a
module of `engine/` — the package is cheap to extend, and a rule with two homes diverges.

**Every shim answers `--help`.** A harness documents that an agent discovers a bundled script by
running it with `--help` rather than by reading its source, so `--help` is the script's interface,
not a courtesy: it names what the script does, its arguments and its exit codes. A shim whose
`--help` does not describe its own contract is a black box with nothing written on the outside.

### One executable language

Everything the framework ships that runs is **Python**. Hook adhesion, skill scripts, the engine,
the verifiers. Anything else requires a recorded decision naming why it was strictly necessary.

The reason is not preference. One language means one toolchain, one set of gates, one suite and
one coverage number. A second language means a second everything, and the parts written in it stop
being checked by the parts that check us.

---

## F · Adapters

```
adapters/<harness>/
  profile.yaml     the only file authored by hand
  <output>/        generated, committed, never edited in place
```

**A profile declares mechanics, not behaviour**: paths, frontmatter shape, event names,
invocation strings, and a `capabilities` block. A capability the harness lacks is declared
`unavailable`, so degradation is announced rather than discovered.

**An adapter translates and nothing else.** Any generated file carrying more than 40 lines of
non-invocation prose is methodology that leaked out of `core/`, and `doctor` fails it. A second
adapter is what makes that check mean something: with one, an accidental coupling and a genuine
need are indistinguishable.

**Adding a harness is a profile.** If it requires touching the generator, the generator is not yet
agnostic and that is the defect to fix.

---

## G · MCP

**PRAXIS ships no MCP server.** MCP appears in the guidelines as knowledge the framework teaches a
consumer, and two servers are named as suggestions because they are official and have earned it in
practice:

| Server | Suggested for |
|---|---|
| **context7** | Documentation for the dependencies a project actually uses |
| **playwright** | Browser execution and UI testing |

They are suggestions in a guideline, not requirements and not framework components. Shipping an
MCP server would be a new distribution surface with its own lifecycle, and that requires a
recorded decision rather than drift.

---

## Related

- [`conventions.md`](conventions.md) — Python, documentation, tests and commits
- [`decisions.md`](decisions.md) — why the framework is the way it is
- [`design/harness-adapters.md`](design/harness-adapters.md) — how a profile becomes an adapter
