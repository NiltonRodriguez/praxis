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

**This frontmatter is input to the generator. It never ships verbatim.** A generated file carries
only the fields **its own target schema** defines — and the targets do not share a schema. What a
skill accepts, a subagent does not, and vice versa. That is why the authored form is ours and the
generated form is theirs.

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

The standard makes the match a rule rather than a habit — `name` **must** equal the parent
directory name — and constrains it further: at most 64 characters, only lowercase `a-z`, digits
and hyphens, never leading, trailing or doubled. `praxis-build-story` is legal;
`praxis--build-story` and `Praxis-Build-Story` are not, and a subagent name may not contain `:` at
all.

The prefix is not decoration. A harness puts every skill from every source into one flat command
namespace, so an unprefixed `/status` or `/sync` collides with whatever else the user installed,
and a mixed surface where some commands announce their origin and others do not is a surface
nobody can reason about.

The command comes from the **directory name** — that is why the directory carries the prefix and
why the two must match. Packaging PRAXIS as a harness plugin would yield a `praxis:` namespace
without prefixed directories, but that is a distribution choice, and the prefix is what works
identically whether or not it is made. A profile declares how its harness spells the command; no
component outside a profile writes a harness-specific spelling.

### What each target actually accepts

Taken from the specification and the vendor documentation, not inferred.

**Both harnesses declare conformance to the Agent Skills standard**, so the standard — not either
vendor — is the contract a skill is written against. On top of it each may add its own fields, and
a vendor that does documents them as extensions and warns that they do not travel. That gives three
layers, and knowing which one a field belongs to is what decides where it may be written:

| Layer | Written in |
|---|---|
| **Standard** — the six fields, the directory conventions, progressive disclosure | `core/` |
| **Harness extension** — fields one vendor adds and documents as its own | **only a `profile.yaml`**, when it buys something |
| **Invented** — anything else | nowhere |

**Subagents are outside the standard.** Agent Skills covers skills. Both harnesses have subagents
and each defines its own schema for them, which is why the two tables below share almost nothing.

**Skill — the Agent Skills standard. Six fields, and no others.**

| Field | Required | Constraint |
|---|---|---|
| `name` | Yes | 1–64 chars, lowercase `a-z0-9` and `-`, no leading, trailing or doubled hyphen, **must match the parent directory name** |
| `description` | Yes | 1–1024 chars, non-empty; says what it does *and* when to use it |
| `license` | No | Licence name or a bundled licence file |
| `compatibility` | No | ≤500 chars, environment requirements |
| `metadata` | No | **A map from string keys to string values** |
| `allowed-tools` | No | Space-separated tool string. **Experimental — support varies** |

**Subagent — a vendor primitive on both sides, and the two schemas differ.** Neither has a
`metadata` field, so nothing of ours travels in either.

Only two fields mean the same thing in both:

| Field | Required | Both |
|---|---|---|
| `name` | Yes | Unique identifier. In Claude Code it may not contain `:` |
| `description` | Yes | When to delegate to it. This is what the planner matches against |

Four field names appear in both **with different vocabularies**, which is exactly why they are
profile territory and never written in `core/`:

| Field | Claude Code | Antigravity |
|---|---|---|
| `tools` | Its own tool names, `Agent(...)` and `mcp__<server>` patterns | Its own tool names; **an array, and a misspelling is a documented hang, not an error** |
| `model` | `sonnet` · `opus` · `haiku` · `fable` · a full ID · `inherit` | `flash` · `pro` · `inherit` |
| Command policy | `permissionMode`: `default` · `acceptEdits` · `auto` · `dontAsk` · `bypassPermissions` · `plan` | `commandExecutionPolicy`: `off` · `auto` · `eager` · `sandbox` |
| `skills` · `mcpServers` | Preloaded at startup | Skill paths and server configs |

And the rest exist on one side only — Claude Code adds `disallowedTools`, `maxTurns`, `hooks`,
`memory`, `background`, `effort`, `isolation`, `color` and `initialPrompt`; Antigravity adds
`mainAgent`, `subagent` and `plugins`.

Files live at `.claude/agents/<name>.md`, and at `.agents/agents/<name>.md` or
`.agents/agents/<name>/agent.md`.

**One subagent surface serves both the editor and the command line**, verified rather than assumed:
the command-line documentation lists the same discovery paths and defers to the same schema, and
`subagent: true` is what exposes an agent to invocation by the primary one. This is worth checking
per primitive rather than per vendor — the same vendor's `workflows/` directory is editor-only and
the command line never reads it, so "the vendor supports X" and "every surface of that vendor
supports X" are different claims.

**The consequence for authoring is the whole reason this table is here.** A `core/` agent declares
*intent* — `tier`, `reads`, `writes`, `phases` — and a profile maps intent onto that harness's
vocabulary. Writing `model: opus` or a literal tool name into `core/` would encode one vendor's
dictionary into the harness-neutral tree, and the same word means nothing, or something else, next
door.

**The generator validates tool names against the vocabulary its profile declares.** One harness
documents that a misspelled tool name makes a subagent *hang* rather than fail. A typo that
produces no error and no output is the worst failure mode available, and the only place to catch
it is before the file is written.

**Rules and supporting files carry no frontmatter.** A rule file is Markdown a harness loads whole.
Templates, guidelines and governance are not harness primitives at all: they travel as supporting
files under `references/` or `assets/` and are referenced by relative path from the component that
uses them.

**Where an invented field lands:**

| | Skill | Subagent |
|---|---|---|
| Claude Code | **Hard error** on packaging or upload | Ignored |
| Antigravity | Undocumented | Undocumented |

One target rejects outright and the others are silent, and silence is not permission — treating it
as permission is how this framework once mapped a hook to an event that did not exist. Writing to
the standard removes the question: it is the layer both vendors committed to, so it is the only one
where conformance is a promise rather than an observation.

Two of the six spec fields are worth a caveat even so. `allowed-tools` is marked **experimental**
by the standard itself, with support varying by implementation, so a guarantee must never rest on
it. And Antigravity's documentation names only `name` and `description`; the other four are covered
by its declared conformance rather than by its own pages, which is a weaker guarantee and should be
treated as one until a profile exercises them.

### The authored schema — ours, and generator input only

These fields exist in `core/` and are read by the generator. They are **not** what ships.

| Field | Every type carries it |
|---|---|
| `name` | Matches the file's directory once generated. Renaming is a consumer-visible break |
| `description` | One sentence: what it does and when to use it. Quoted if it contains a colon |
| `type` | `agent` · `workflow` · `template` · `guideline` · `governance` |
| `load` | `always` or `jit` — see § C |

| Type | Adds |
|---|---|
| `agent` | `phases` · `tier` · `writes` · `reads` |
| `workflow` | `phase` · `agent` · `inputs` · `outputs` · `gate` |
| `template` | `produces` — the artifact path pattern it fills |
| `guideline` | `domain` |
| `governance` | `applies_to` — the levels it binds |

**There is no `command` field, and its absence is the rule working.** The command is the directory
name, the directory name is `name`, and a value that exists once cannot disagree with itself. A
`command` field would be a second copy of `name` with a slash in front, and the first time the two
drifted, nothing would be able to say which was right.

**`writes` is a contract, not documentation.** It compiles into the permissions block that denies
the agent every path it did not declare, so an out-of-scope write is refused by the harness before
it happens rather than reported after. That only works if the field is exact.

**`tier` is intent, not a model.** It says how much capability the work needs; the profile maps it
onto whatever that harness calls its models. The mapping belongs there because the vocabularies do
not overlap, and because a tier that named a model would go stale with every vendor release.

### What survives generation

```yaml
# core/workflows/task/classify.md  — authored. Rich, typed, ours
---
name: praxis-classify
description: "Classify a task into a PRAXIS level: hazard first, then size"
type: workflow
load: jit
phase: pre-routing
agent: task-classifier
inputs: [description]
outputs: [last_classification]
gate: null
---
```

```yaml
# adapters/<harness>/.../praxis-classify/SKILL.md  — generated
---
name: praxis-classify
description: "Classify a task into a PRAXIS level: hazard first, then size"
metadata:
  praxis-type: "workflow"
  praxis-phase: "pre-routing"
  praxis-gate: ""
---
```

Three things in that mapping are the whole point, and each is a constraint the spec imposes:

1. **`metadata` values are strings.** `gate: null` becomes `praxis-gate: ""`; a list becomes a
   space-separated string. A nested map or a bare `null` under `metadata` is outside the spec, and
   a validator is entitled to reject it.
2. **Keys are prefixed `praxis-`.** The spec recommends unique key names to avoid collisions with
   whatever else writes into that map.
3. **Everything else is dropped, not relocated.** `type`, `load`, `inputs`, `outputs`, `agent`
   exist for the generator and for `doctor`. A field the target has no schema for does not get
   smuggled to the top level.

For a subagent the mapping is narrower still: `name` and `description` cross, execution controls
come from the profile, and **no PRAXIS metadata travels at all** — that schema has nowhere to put
it. Anything `doctor` needs about an agent, it reads from `core/`, which is the authority anyway.

---

## C · Progressive disclosure

**Every component declares when it is loaded, and the budget follows from that.**

| `load` | Meaning | Budget |
|---|---|---|
| `always` | In context for every session, whatever the task | **100 lines, hard** |
| `jit` | Pulled in when the phase, level or domain calls for it | **500 lines** |

**The unit of loading is the file, not the section.** The standard defines three stages: `name` and
`description` load at startup for everything (~100 tokens); the body loads whole on activation
(under 5 000 tokens recommended); referenced files load only when required. A harness keeps an
activated component in the conversation for the rest of the session — not re-read, not evicted.

So numbering sections buys nothing: a large component costs its full size from the first moment any
part of it is needed. **The 500-line ceiling is the standard's own guidance for a loadable unit**,
not a number invented here.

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

### Declarative enforcement comes first; a hook is what is left over

**Both harnesses scope file writes declaratively, and neither needs a hook to do it.** One takes
`permissions.deny`; the other takes a `permissions` object with `allow`, `deny` and `ask` lists of
`action(target)` rules — `write_file(src/)`, `command(git)`, `mcp(server/*)` — evaluated
**deny before ask before allow**, with directory prefixes granted recursively.

So an agent's `writes` declaration compiles into **a permissions block on both sides**, not into
code. That matters beyond convenience: a declarative deny is enforced by the harness before the
tool call happens, while a hook is a process that has to run, succeed and answer in time. Anything
expressible as a rule is written as a rule, and a hook is reserved for what rules cannot say.

### The hook contract

A hook is configured, not compiled: an event name and a command with a timeout. What differs is
the payload and the vocabulary, and both are declared in the profile.

| | |
|---|---|
| Events | `PreToolUse` · `PostToolUse` · `PreInvocation` · `PostInvocation` · `Stop` on one side; `PreToolUse` · `PostToolUse` · `SessionStart` · `Stop` on the other |
| Configured in | `hooks.json` under the customization directory · or the harness settings file |
| Transport | JSON on stdin, JSON on stdout. One harness uses **camelCase** field names |
| Blocking verbs | `allow` · `deny` · `ask` · `force_ask` · `deny_unless_prior_grant` |
| Timeout | Declared per handler, **defaulting to 30 seconds** |

Three consequences bind every shim we generate:

1. **It must finish well inside the timeout.** A shim that calls the engine, which reads a file and
   returns, is milliseconds. A shim that grows work is a hook that intermittently does not answer,
   and a guardrail that sometimes does not answer is worse than none.
2. **It reads the payload by field name, and field names are a profile fact.** A shim that hardcodes
   one vendor's casing is a shim that silently receives nothing on the other.
3. **Only the event names overlap partially.** Three names match across the two; the rest do not,
   and one has no counterpart at all. A profile that cannot express a guarantee declares the
   capability `unavailable` rather than approximating it.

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

**Granting a subagent an MCP server is a profile decision.** Both harnesses can attach servers to a
subagent and both can gate them through permissions, with their own syntax for naming a server and
its tools. A `core/` agent never names one: it declares what it needs to do, and a profile decides
what that harness hands it.

---

## Related

- [`conventions.md`](conventions.md) — Python, documentation, tests and commits
- [`decisions.md`](decisions.md) — why the framework is the way it is
- [`design/harness-adapters.md`](design/harness-adapters.md) — how a profile becomes an adapter
