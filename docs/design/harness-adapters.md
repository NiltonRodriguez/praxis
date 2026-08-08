# Design — Harness Adapters

**Status: designed, not built.** Moves PRAXIS off Gemini CLI and onto two harnesses at once —
Antigravity CLI and Claude Code — so that "the harness is replaceable" stops being a claim and
becomes a property that something checks.

The file was previously called `antigravity-migration.md`. The name contradicted the thesis: it
put a vendor at the centre of a document arguing that no vendor is at the centre.

---

## Why

**The forcing event.** Google retired Gemini CLI for free, Pro and Ultra tiers on **2026-06-18**,
replaced by Antigravity CLI (`agy`) — a Go binary sharing architecture with the Antigravity 2.0
desktop app, released 2026-05-19. Enterprise access to Gemini CLI continues; the tiers this
framework was developed against do not.

PRAXIS was built explicitly *Gemini-native*: "every capability uses the native mechanism, TOML for
commands, `settings.json` for governance, hooks for automation." That was a reasonable bet and it
is now a liability. TOML commands do not exist in Antigravity CLI.

**The right response is not to take the same bet again.** Rebuilding *Antigravity-native* would
set up the identical bill at the next retirement. The harness is an execution surface, not the
framework.

**And one adapter proves nothing.** A core described as portable, with exactly one adapter, is a
hypothesis — every accidental coupling to the one harness is invisible, because nothing exercises
the seam. Two adapters make the `≤40 lines of non-invocation prose` check mean something, and they
make the write-scoping guarantee in [`guardrails.md`](guardrails.md) real on more than one
substrate. This is why the second adapter is inside the MVP and not after it.

The mapping turns out to be close to 1:1, which is what makes it affordable.

---

## Concept mapping

| Core concept | Antigravity CLI (`agy`) | Claude Code |
|---|---|---|
| Context file | `AGENTS.md` — also reads `GEMINI.md` for compatibility | `CLAUDE.md` → a pointer to `AGENTS.md` |
| Commands | Markdown skills with YAML frontmatter, in `.agents/skills/` | `.claude/commands/*.md` with YAML frontmatter |
| Command namespacing | Hyphens: `/build-story` | Subdirectories become colons: `commands/build/story.md` → `/build:story` |
| Agents | `agents/` in the plugin | `.claude/agents/*.md` subagents |
| Per-agent model | Agent definition | `model:` in subagent frontmatter — this is where D-0014 is configured |
| Hooks | `hooks.json` in `.agents/` or `~/.gemini/config/`; **5 events** — `PreToolUse`, `PostToolUse`, `PreInvocation`, `PostInvocation`, `Stop` | `.claude/settings.json` → `PreToolUse`, `PostToolUse`, `SessionStart`, `Stop` |
| **Write scoping** | `hooks.json` matcher denying the write | `permissions.deny` |
| MCP | `mcp_config.json`; remote servers use `serverUrl`, not `url` | `.mcp.json` |
| Packaging | **Plugin**: `plugin.json`, `hooks.json`, `skills/`, `agents/`, `rules/`, `mcp_config.json` | `.claude/` directory, committed to the repo |
| Subagents | Dynamic — the main agent spawns focused subagents | `.claude/agents/`, invoked by the main agent |
| Migration aid | `agy plugin import gemini` | — |

Claude Code's subdirectory-to-colon namespacing happens to reproduce the Gemini CLI naming
(`/build:story`), so command names survive the migration on that side and change on the
Antigravity side. Neither is a reason to prefer a harness; it is a reason for the core never to
hard-code a command name.

### Verified against the vendors, 2026-08-07

The mapping above was written from research. These rows were then checked against
[Antigravity's own documentation](https://antigravity.google/docs/home), and the exact paths matter
because they are what the adapter has to produce:

| Primitive | Antigravity workspace path | Claude Code |
|---|---|---|
| Rules | `.agents/rules/` (back-compat `.agent/rules`), Markdown, 12 000-char limit | `CLAUDE.md` |
| Skills | `.agents/skills/<name>/SKILL.md`, YAML frontmatter `name` + `description` | `.claude/skills/<name>/SKILL.md`, same two fields |
| Subagents | `.agents/agents/<name>.md`, frontmatter with `subagent: true` | `.claude/agents/<name>.md` |
| Hooks | `hooks.json` under `.agents/` or `~/.gemini/config/` | `.claude/settings.json` |
| Plugin | `~/.gemini/antigravity-cli/plugins/<name>/` — `plugin.json`, `hooks.json`, `skills/`, `agents/`, `rules/` | `.claude/`, committed |

**`workflows/` is not a primitive of the Antigravity CLI.** The plugin specification lists
`skills/`, `agents/` and `rules/` and nothing else; the CLI compiles `.agents/skills/` into slash
commands. The repository's existing `.agents/workflows/` — eleven files — is surface built for the
Antigravity *IDE*, and `agy` does not read it. `.agents/skills/`, `.agents/rules/` and
`.agents/agents/` are correct and stay.

**The two harnesses have converged, and it cuts both ways.** `SKILL.md` with `name` +
`description`, subagents as Markdown with frontmatter, and three of the five hook events —
`PreToolUse`, `PostToolUse`, `Stop` — are byte-identical names across both. That is adoption of an
existing convention, not coincidence, and it makes the second adapter far cheaper than this
document budgeted.

It also **narrows what the second adapter proves**. D-0024 justified two adapters as evidence: with
one, an accidental coupling and a genuine necessity look identical. That argument assumes the two
harnesses differ. Where they have converged, a coupling to the shape *both* share is invisible to
both, so the seam is not exercised. The decision stands — it got cheaper, not wrong — but its
evidentiary claim is smaller than written, and the honest consequence is that
**`adapters/generic/` rises in value**: `AGENTS.md` alone is now the only surface that assumes no
primitive at all, which makes it the one that still tests neutrality.

None of this weakens D-0023. What exists here is a *de facto* convention with no governing body,
no versioning and no deprecation commitment. `AGENTS.md` has multi-vendor adoption and no
specification; the `SKILL.md` shape is one vendor's format that others adopted. A convergence that
fast can reverse that fast. The correct posture is to exploit it for cost without writing it down
as an assumption — which is what D-0023 already says. The convergence did not change the strategy;
it lowered its price.

### How other frameworks solve portability

Checked before designing ours, so the strategy is chosen rather than invented:

| | Primitive relied on | Harnesses | Mechanism | Enforcement |
|---|---|---|---|---|
| [AI-DLC](https://github.com/awslabs/aidlc-workflows) (AWS) | rules / steering only | 7+ | `cp` the same Markdown into each harness's path, commit the copies | none — prose |
| [Spec Kit](https://github.com/github/spec-kit) (GitHub) | commands + rules | 30+ | a CLI generates per-agent command files from a template stack | none — prose |
| **PRAXIS** | rules + skills + subagents + **hooks that deny** | **2** | see D-0054 | `PreToolUse: deny` |

The pattern is a trade, not a ranking:

> **The number of harnesses supported is inversely proportional to the depth of the primitive
> relied on.**

AI-DLC reaches seven harnesses because it uses the shallowest primitive every agent has, and it
installs *only* rules — no hooks, no subagents, no skills. Its "blocking constraints" are prose the
model is asked to honour. Two adapters is therefore not a shortfall against AWS; it is the price of
D-0010 and D-0014. That is worth stating without flattery in either direction: **AWS, with more
resources than this project will ever have, chose prose.** That is real evidence that the industry's
answer to portability is to give up enforcement, and it is precisely the hypothesis the benchmark
in [`../mvp.md`](../mvp.md) exists to test — kill criterion included.

Two things are worth taking from them rather than re-deriving:

- **AI-DLC's `common/` rule** — *"Do not duplicate content across rules — place shared guidance in
  `common/` and reference it"* — is the same repair this framework independently chose for the
  promotion rule that had drifted across three files.
- **AI-DLC's extension shape** — each extension is a rules file plus a matching `<name>.opt-in.md`
  holding a structured question — is D-0036 arrived at by another route, and its categories
  (security, property-based testing, resiliency) land on the 5R rubric. The pairing is a concrete
  mechanism to adopt rather than design.

### Correction to the source research

`Mejoras SDD.markdown`, the external research this design draws on, classifies Antigravity as an
opaque harness with no hooks and recommends wrapping the process. **That is out of date:**
Antigravity 2.0 ships `hooks.json` with five checkpoints. Both harnesses use the same hook pattern,
so no process wrapper is needed — which is a large part of why two adapters are affordable at all.

---

## Target structure

**Two states, because the difference is eight ladder steps wide.** A destination tree with no step
attached reads as the current layout, and someone builds against it. What step 2 creates is a
straight move; what step 10 leaves is the consolidated shape.

```
AFTER STEP 2 — a move, nothing renamed     AFTER STEP 10 — consolidated
core/                                      core/
  workflows/    31 files                     methodology/  the 10 phases
  agents/       16 definitions                agents/       12 definitions
  governance/   8 files                       governance/   process rules
  guidelines/   18 files                      guidelines/   technical standards
  templates/    10 files                      templates/
  helpers.md                                  helpers.md
  config.yaml                                 config.yaml
                                              extensions/   opt-in modules
                                              transitions.yaml
```

`guidelines/` is its own directory rather than folding into `governance/`: an agent loads a
guideline by technical domain — frontend, agentic security, NIST AI RMF — and a governance rule by
cycle phase. Merging them makes anyone looking for one read the other. `helpers.md` sits at the
root of `core/` for the same reason `config.yaml` does: both workflows and agents resolve against
it. `extensions/` and `transitions.yaml` do not exist yet; they are created at steps 9 and later.

**Step 2 moves without renaming, and that is deliberate.** `workflows/` → `methodology/` waits for
step 10, where the surface is being consolidated anyway and the rename has context. The reason is
mechanical: **a commit that moves and renames at once cannot be bisected** — if something breaks,
the path and the name are indistinguishable as causes. One change per commit is cheap here and
expensive to retrofit.

```
engine/                    ← Python, deterministic (see deterministic-engine.md)

adapters/                  ← INPUT to the generator. No harness reads this.
  antigravity/profile.yaml ← paths, frontmatter shapes, capabilities
  claude-code/profile.yaml
  generic/profile.yaml     ← the degenerate profile: context file, nothing else

.agents/                   ← GENERATED and committed. Antigravity reads this.
.claude/                   ← GENERATED and committed. Claude Code reads this.
AGENTS.md                  ← canonical entry point
```

**The two halves of that tree are not the same kind of thing, and the previous version of this
document conflated them.** `adapters/` is input the generator reads; the dot-directories are output
a harness reads. Nothing under `adapters/` is ever loaded by a harness, and nothing in a
dot-directory is ever edited by hand. See D-0054 and D-0055.

**There is no `gemini-cli/` adapter.** `.gemini/` is deleted, not archived — see D-0022.

`AGENTS.md` is canonical because it is the emerging cross-harness convention: Antigravity reads it,
and `CLAUDE.md` can be a two-line pointer to it. One context file, two harnesses.

### A harness is a profile, not an adapter

The first version of this design stated portability as a property — *"the harness is an execution
surface, not the framework"* — and then built it as a special case: two adapters, written by hand,
one per vendor. **The intent was declared and the mechanism was not.** That is the same defect as a
gate that was written and never run, applied to portability instead of to verification, and it
shows up as a specific cost: the third harness costs as much as the second.

That cost is the whole point of the exercise. New agents ship monthly; the licences a team holds
this year are not the ones it holds next year. A framework whose escape from vendor lock-in
requires writing a new adapter has not escaped it, it has bought two.

So the generator is harness-agnostic and each harness is a **declarative profile**:

```yaml
# adapters/cursor/profile.yaml
context_file:  .cursor/rules/praxis.mdc
primitives:
  skill:     {path: ".cursor/commands/{name}.md",   frontmatter: [description]}
  subagent:  null                       # not supported
  rule:      {path: ".cursor/rules/{name}.mdc",     frontmatter: [description, globs]}
capabilities:
  write_scoping:   unavailable          # D-0010 degrades to convention here
  distinct_judge:  unavailable          # D-0014 cannot be configured
  hook_events:     []
```

Three things this buys, and each one is checkable rather than asserted:

**Adding a harness is one file.** Not a new code path, not a new set of hand-written wrappers. This
is the same shape as `toolchain-profile.yaml` in [`guardrails.md`](guardrails.md) — the framework
declares what it needs, the profile binds it to a concrete implementation, and D-0007 already
established that pattern for languages. Extending it to harnesses is one idea reused, not a second
idea introduced.

**Degradation becomes honest instead of silent.** § Where the guarantees live already says write
scoping and the impartial judge cannot live in a neutral core. A profile turns that from a caveat
in prose into a field: `unavailable` is a value `doctor` reads, so running PRAXIS on a harness that
cannot deny a write reports *"D-0010 not enforced on this profile"* rather than appearing to work.
It is D-0020 — null, never estimated — applied to harness capability.

**Two adapters stop being the unit of work.** The MVP still ships two, but the marginal cost of the
third drops from *write an adapter* to *write a profile*, which is what makes the lock-in claim
true rather than aspirational. It also repairs what the convergence finding took away from D-0024:
a profile-driven generator is exercised by every profile, including `generic/`, so the seam is
tested by the degenerate case even when two real harnesses look alike.

**The honest limit, stated so it is not discovered later.** A profile declares *mechanics* — paths,
frontmatter keys, which primitives exist. It cannot declare *behaviour*. Two harnesses can both
accept a `PreToolUse` deny and still differ in what they do under context pressure, how aggressively
they compact, or whether a subagent really gets a clean context. So the trivial part is genuinely
trivial and the rest is declared and reported, not solved. **"Portable" here means the mechanical
translation is free and the behavioural difference is visible — not that a harness swap is a
non-event.** Claiming more than that would be the overclaiming this project exists to remove.

### The rule that makes it portable

**Adapters contain translation, never methodology.**

An adapter file names a workflow, sets an approval mode, and injects context. It does not explain
how to do the work — that lives in `core/methodology/`. When an adapter file grows past roughly
forty lines of non-invocation prose, methodology has leaked into it.

`engine doctor` enforces this as a check, so portability is verified rather than intended. **The
check only has teeth with two adapters**: with one, a leak and a legitimate necessity look
identical.

The same command, in Claude Code and in Antigravity:

```markdown
--- .claude/commands/build/story.md ---     --- adapters/antigravity/skills/build-story.md ---
---                                         ---
description: Generate code from an          name: build-story
  approved REASONS Canvas                   description: Generate code from an approved
argument-hint: <story-id>                     REASONS Canvas
---                                         ---
                                            Approval mode: auto_edit
Follow @core/methodology/build/
  implement-story.md.                       Follow @core/methodology/build/
Load @core/agents/backend-developer.md        implement-story.md.
  or frontend-developer.md by story type.   Load @core/agents/backend-developer.md
Resolve the canvas per                        or frontend-developer.md by story type.
  @core/helpers.md#canvas-location.         Resolve the canvas per
                                              @core/helpers.md#canvas-location.
On completion run:
  python -m engine verdict --gate 7         On completion run:
    --story $1                                python -m engine verdict --gate 7 --story ...
```

Everything substantive is behind an `@`-reference into `core/`. The two files differ in frontmatter
keys, argument syntax and approval declaration — and in nothing else. Porting to a third harness
means writing that wrapper again, not the methodology.

---

## Hooks

Antigravity collapsed eleven legacy hook events into five checkpoints, which forces a decision
overdue anyway: the current six `AfterTool` entries include a duplicate registration and three
scripts duplicated across `.sh` and `.ps1`.

| Function | Absorbs | Antigravity | Claude Code |
|---|---|---|---|
| `scope-guard` | *new* — enforces the three test layers | `PreToolUse` → `decision: "deny"` | `permissions.deny` |
| `security-scan` | `security-scan.py` | `PreToolUse` on write tools | `PreToolUse` on write tools |
| `audit` | `audit-log.py`, `audit-canvas.{sh,ps1}` | `PostToolUse` | `PostToolUse` |
| `drift` | `sync-check.{sh,ps1}` → `engine drift` | `PostToolUse` | `PostToolUse` |
| `telemetry` | *new* — span emission | `PostToolUse` + `Stop` | `PostToolUse` + `Stop` |
| `session-restore` | `session-restore.py` → `engine state` | **no equivalent** — see below | `SessionStart` |

**Corrected 2026-08-07, against the vendor documentation.** The previous version of this table
mapped `session-restore` to an Antigravity *"session-start checkpoint"*. **There is no such event.**
Antigravity's five are `PreToolUse`, `PostToolUse`, `PreInvocation`, `PostInvocation` and `Stop`;
`SessionStart` belongs to Claude Code. The parity table was written against an event that does not
exist, which is the same class of defect as a gate nobody ever ran — asserted, never checked.

The gap is real and stays open: `PreInvocation` fires before *every* model call, not once per
session, so restoring state through it means either an idempotent restore or a sentinel. It is
recorded here as unresolved rather than papered over, and it is the first place D-0024's
"both adapters produce the same verdicts" will be tested for real.

Verified in the same pass, and better than assumed: `PreToolUse` accepts a `decision` field of
`allow` · `deny` · `ask` · `force_ask` · `deny_unless_prior_grant`, where `deny` hard-blocks the
call. **D-0010's write scoping is available on Antigravity with more granularity than this document
credited**, and on the same event name Claude Code uses.

**The gate verdict is not in this table, and the previous version of this document was wrong to
put it there.** `engine verdict` is argument-driven: it must be told which gate ran and against
what tool output. An event hook does not know that — it knows a tool finished. The framework
already documented this in `helpers.md` Rule VERDICT-WRITE-1 and in
[`deterministic-engine.md`](deterministic-engine.md), so listing `verdict` as a hook here
contradicted two other documents. **The verdict is invoked by the workflow, at the end of the
phase, with arguments.**

Net effect: ten scripts in three languages become one Python package plus six thin hook
declarations per adapter.

## Where the guarantees live

Two properties are enforced by the harness rather than by the neutral core. That has to be stated
plainly rather than assumed, because a harness that cannot provide them loses them:

| Guarantee | Antigravity | Claude Code | If a harness cannot do it |
|---|---|---|---|
| **Write scoping** (D-0010) — the developer cannot write layer 2 or 3 test paths | `hooks.json` matcher | `permissions.deny` | The three-layer architecture degrades to convention. Reported, never silently lost |
| **Impartial judge** (D-0014) — the reviewing model differs from the authoring model | agent definition | `model:` in subagent frontmatter | Reviewer bias returns. `doctor` reports the property as unavailable |

This is the honest cost of D-0023: a neutral core cannot own a guarantee that only a harness can
enforce.

---

## Execution modes

Both harnesses support subagents. Gemini CLI did not, which is why an "agent" in PRAXIS is
currently **a context configuration rather than a process**: `orchestration-rules.md` §6 has the
command load an agent definition into the main context. Every phase therefore runs in one
accumulating context, and the artifact chain — each phase reads only its predecessor's output —
controls the *inputs* without controlling that accumulation.

The temptation is to give each agent a subagent and let them collaborate. **That would reintroduce
exactly the failure mode v1.1 removed.** Rule DISPATCH-1 exists because agents invoking agents
produces emergent routing nobody controls; both harnesses making it easy does not make it correct.

What v1.1 rejected was **a model deciding the sequence**. It did not reject delegation, which was
never available. The distinction matters because the two costs are different: peer agents that must
*agree* pay a negotiation cost, while a subagent that receives a closed task and returns an
artifact negotiates with nobody. DISPATCH-1 — read the artifact, do not invoke the agent — is the
anti-negotiation rule, written before the mechanism that makes it cheap existed.

| Mode | When | Who runs it |
|---|---|---|
| **inline** | The phase produces, accumulates state, has wide inputs, or has a human in the loop | Main context, agent definition loaded — today's behaviour |
| **delegated** | The phase judges or verifies: closed inputs, deep independent work, returns an artifact | Subagent, clean context. `parallel: true` when several are independent |

**Delegate judgement; inline the making.** A phase that produces runs in the main context because
production accumulates state — splitting one story across negotiating agents is the failure mode
above. A phase that judges runs isolated, because judgement must not inherit the producer's
reasoning.

That second half is a **correctness** requirement, not a performance one. A test-engineer that
shared the context in which the developer reasoned *"this edge case cannot happen, the input is
always validated"* is already compromised — even with no write access (D-0010) and a different
model (D-0014). It inherited the conclusion without the scrutiny. Context isolation is the third
independent leg the three-layer test architecture in [`guardrails.md`](guardrails.md) rests on.

**Rule DISPATCH-2:** a subagent receives artifacts and returns artifacts. It never receives
conversation history, and never returns a routing decision. The execution mode is set by
`transitions.yaml`, not chosen by the model.

**The heuristic, when a new phase appears:** delegate when inputs are narrow and the work is deep;
do not delegate when inputs are wide and the work is shallow. A subagent re-reads its inputs, so
delegating a wide-input task pays twice for the same context. This is a green question as much as
an architectural one, and the telemetry in [`observability.md`](observability.md) measures it
directly.

**The honest cost:** `delegated` duplicates input tokens the main context already paid. The bet is
that an uncontaminated judgement is worth more than the re-read. If telemetry refutes it, the fix
is to narrow the subagent's input set — not to return to inline, which would give the bias back.

---

## Model tiers

Tiering by task class is standard practice. The question is what decides the class, and for this
framework there is a principled answer rather than a preference:

> **The tier a task needs is inversely proportional to the strength of the check that follows it,
> and proportional to the cost of a retry.**

A strong automated gate downstream makes a cheaper model safe: a worse output is caught and the
loop retries for the price of one retry. Where the only check is a human, or where there is no
check at all because the task *is* the check, a miss is silent and the retry is expensive.

This means the deterministic floor pays twice. It does not only catch defects — **it licenses
cheaper models upstream of itself.** Which is also why the framework's cheapest worker is not a
small model at all: `engine` already absorbed the lookups, comparisons, counts and schema
validation, and it costs zero tokens.

| Tier | The task's property | Not the name |
|---|---|---|
| **heavy** | A wrong answer is structural, silent, or checked only by a human | Deep reasoning, key decisions |
| **executor** | The output is immediately checked by the deterministic floor | Production under a gate |
| **light** | The answer is closed and a failure is obvious | Search, extraction, presence checks |

### Assignment

| Work | Check that follows it | Tier |
|---|---|---|
| Discover · Plan · Architect · Design · Canvas §R | Human at the gate. Errors propagate to everything downstream | **heavy** |
| Build — code | Gate 7: compile, lint, types, complexity, full suite. Automated, cheap retry | **executor** |
| Test authoring — layer 2 | Gate 8 + mutation score. Automated | **executor** |
| Acceptance — layer 3 | *No model at all* | **engine** |
| Review — ① Architecture, ② Risk, threat modelling | **Nothing. The review is the check** | **heavy** |
| Review — ✳ Consistency, ③ readability nits | Largely tool-checkable | **executor** |
| Exploration, locating code, extraction | Closed answer, obvious failure | **light** |
| Retro aggregation | Reads a structured ledger; the engine does the arithmetic | **light** |
| Routing | — | **engine, no model** |

Two consequences worth naming. The reviewer sits at **heavy** because the review is the last line,
not because it is delegated — and since the author sits at **executor**, D-0014's "reviewer differs
from author" is satisfied by construction rather than by configuration. And exploration sits at
**light**: running a search at frontier tier is paying reasoning prices for retrieval.

### Tier → model is profile, not framework

The framework declares tiers. The harness profile maps them to concrete models, the same pattern as
the per-language toolchain matrix in [`guardrails.md`](guardrails.md): the framework ships a
reference table, the profile is what binds. Model names age in months; a tier does not.

Reference mapping, **as of 2026-08** — a suggestion, and dated so its staleness is visible:

| Tier | Anthropic | OpenAI | Google |
|---|---|---|---|
| heavy | Opus 5 | GPT-5.6 Sol | Gemini 3.1 Pro |
| executor | Sonnet 5 | GPT-5.6 Terra | Gemini 3.5 / 3.6 Flash |
| light | Haiku 4.5 | GPT-5.6 Luna | Gemini Flash-lite |

`praxis.model_tier` goes on every LLM span, so "attempts per gate by tier" is a query. **The first
experiment is concrete:** run Build at executor tier and watch Gate 7 attempts. If the extra
retries cost more than the tier saved, the downgrade was a loss and the data says so. No tier
assignment is published as a saving before that is measured.

---

## Migration path

Seven stages, each leaving the framework usable.

| Stage | Work | Check |
|---|---|---|
| 1 | Extract `core/` — move `_praxis/` content, no rewriting | Everything below reads from its final home |
| 2 | Build `engine` with `state`, `verdict`, **`doctor`** | `doctor` runs clean |
| 3 | `transitions.yaml` from the Markdown table; `orchestration-rules.md` becomes prose about it | `doctor` confirms table ↔ config agreement |
| 4 | Consolidate the surface: 41 commands → 19 skills, 16 → 12 agents | `doctor` enforces the ceiling |
| 5 | Generate `adapters/antigravity/` | Each file ≤40 lines of non-invocation prose |
| 6 | Generate `adapters/claude-code/` from the same core | Same, **and** both resolve to identical `core/` paths |
| 7 | `AGENTS.md` canonical; **delete `.gemini/`** | Both adapters produce the same verdicts on the same repo |

**Stage 2 precedes every adapter, and that is the load-bearing part of this ordering.** Stages 5
and 6 have an acceptance criterion — no adapter file over ~40 lines of non-invocation prose — and
only `doctor` can evaluate it. Writing the adapters first means writing them with no way to check
the one property that makes them adapters, then verifying in retrospect. That is exactly how the
State Engine came to be designed, written and never exercised.

Stage 4 comes before either adapter on purpose: converting 41 commands and *then* consolidating to
19 would mean doing the conversion twice, once per harness. Consolidate first, translate second.

Stages 5 and 6 are mostly mechanical, and stage 6 is where the design is actually tested — the
first adapter is a translation, the second is a proof. Any methodology that leaked during stage 5
shows up in stage 6 as something that cannot be translated.

**The cost, stated plainly:** nothing runs on a harness until stage 5. Stages 1–4 produce a tested
Python package and no user-visible capability. Accepted deliberately — the alternative is building
the migration on top of checks that do not exist yet.

`agy plugin import gemini` may help with mechanics. It will not do stages 2–4, which are the
substance.

---

## What is deliberately not being done

**Rebuilding native to either harness.** Being *Gemini-native* is what made this migration
expensive. The adapters are allowed to be thin and slightly less idiomatic than a native
implementation; that is the price of portability and it is worth paying.

**Waiting for the harnesses to settle.** They will not. The response is to keep the framework's
value in `core/` and `engine/`, where a harness release cannot reach it.

**A third adapter.** Two is what makes the seam observable; three is maintenance for a property
already proven. `adapters/generic/` — `AGENTS.md` alone — is the answer for anything else.

---

## Decisions

### D-0022 · `.gemini/` is deleted, not archived — accepted · 2026-08-06
**Context** — Gemini CLI was retired for the tiers this framework targets. The prior plan was to
freeze `adapters/gemini-cli/` as a legacy adapter.
**Decision** — delete `.gemini/` outright at the end of the migration. No legacy adapter.
**Rejected** — keeping it frozen and labelled: a dead adapter is surface that `doctor` must keep
checking, that readers must keep classifying, and that will silently rot against a core it no
longer follows. Git history and tag `v1.1.0` are the archive, and they are a better one.
**Consequences** — the repository stops carrying a second, obsolete way to do everything, and the
adapter-purity check stops needing an exception. Against it: anyone still on Gemini CLI must check
out `v1.1.0`, so from the working tree's point of view the migration is one-way.

### D-0057 · Legacy is extracted and removed, never deprecated in place — accepted · 2026-08-07
**Context** — D-0022 settled `.gemini/` and left the general case open, and the general case is
larger than it looked. `docs/reference/` holds 9 272 lines — **roughly 29% of the repository's
Markdown** — describing the v1.1 Gemini-era framework: 41 commands, TOML, the `max()` promotion
rule, the old skip rules. Exactly three links point into it. Migrating it to v2 would mean
rewriting ~7 800 lines of manual against 56 decisions and producing a *second* v2 manual beside
`docs/design/`, which is D-0004's failure at the largest scale available and fails D-0043's test:
two manuals for one product are not both read, they disagree.
**Decision** — no obsolete artifact survives inside the product as history. The decision register
and the git tags are the archive. **Removal is preceded by extraction**: before a legacy document
is deleted, it is read for anything still true and not yet captured in `docs/`, and that content is
ported forward. Step 14 of the ladder carries the extraction and the deletion of `docs/reference/`,
`.gemini/` and `.agents/workflows/`; step 44 composes `docs/reference/` v2 — a neutral `core.md`
plus one document per harness, mirroring the profile model of D-0055, with `praxis-docs.html`
rendered from it. The criterion a reader can apply: **no new reader should be able to find two
answers to the same question.**
**Rejected** — (a) migrating the reference manuals in place, which costs more than all of step 0
and yields a duplicate of `docs/`; (b) keeping them labelled *legacy* or *archived*: a dead
document inside a live product is surface every check must keep classifying and every reader must
keep discounting, and D-0022 already rejected exactly this for `.gemini/`; (c) deleting without the
extraction pass — fast, and it discards the parts that are still correct, which is destroying the
past rather than moving past it; (d) writing the v2 reference before the engine and adapters exist,
which is documenting behaviour that has not been built — the defect the refoundation removed from
the README.
**Consequences** — the product carries one description of itself, and `doctor` can assert the
absence of the retired surfaces once step 14 has run. Against it: between step 14 and step 44 the
framework has no deep reference manual at all, only `README.md` and `docs/`; the extraction pass is
manual judgement over 7 792 lines and nothing verifies that it caught everything; and deleting
documentation is the one action here that git history makes recoverable but that a reader landing
on a stale link will experience as loss.

### D-0023 · The core is harness-neutral; adapters translate and nothing else — accepted · 2026-08-06
**Context** — being Gemini-native turned a harness retirement into a framework rewrite. The value
is in the methodology, the governance and the engine, none of which is vendor-specific.
**Decision** — `core/` and `engine/` hold everything substantive; adapters hold invocation,
approval mode and context injection. Enforced by `doctor`: no adapter file exceeds ~40 lines of
non-invocation prose.
**Rejected** — rebuilding natively for Antigravity to get the most idiomatic result: it optimises
for today's harness and re-incurs the same cost at the next retirement.
**Consequences** — a harness change becomes a wrapper rewrite instead of a framework rewrite.
Against it: adapters are less idiomatic than native implementations, and two guarantees (write
scoping, impartial judge) cannot live in the neutral core — which must be declared in the adapter
contract rather than assumed.

### D-0024 · Two adapters from the MVP, not one — accepted · 2026-08-06
**Context** — the core is described as portable and has only ever run on one harness. Every
accidental coupling is invisible with a single adapter, and the ≤40-line purity check cannot
distinguish a leak from a genuine necessity.
**Decision** — Antigravity CLI and Claude Code both ship in the MVP, generated from the same core.
The e2e acceptance criterion is that both produce the same verdicts on the same repository.
**Rejected** — shipping Antigravity first and adding Claude Code after validation: that is the
order that produced the current coupling, and the second adapter is cheap precisely *because* it is
written while the first is fresh.
**Consequences** — portability becomes a tested property, and write scoping is demonstrated on two
different mechanisms. Against it: every surface change now costs two edits, and the MVP carries a
second adapter's maintenance from day one.

### D-0025 · Judgement is delegated to isolated subagents; production stays inline — accepted · 2026-08-06
**Context** — v1.1 removed the orchestrator agent because a model asked to dispatch models
hallucinates routing. Gemini CLI had no subagents, so "agent" became a context configuration and
every phase ran in one accumulating context. Both harnesses now have subagents, and two recent
lessons pull in apparently opposite directions: multiple agents are a token bottleneck, and clean
isolated context evaluates more reliably than a saturated one.
**Decision** — the two lessons measure different costs. Peer agents that must *agree* pay
negotiation; a subagent that receives a closed task and returns an artifact does not. Producing
phases run inline; judging and verifying phases run delegated in a clean context. The mode is data
in `transitions.yaml`, not a model decision. Rule DISPATCH-2 forbids passing conversation history
into a subagent or accepting a routing decision out of one.
**Rejected** — (a) keeping everything inline: the judge inherits the producer's reasoning, which
defeats D-0010 and D-0014 even when both hold; (b) a subagent per agent that collaborates: that is
the orchestrator antipattern with new packaging; (c) a main agent that *reasons* about which
subagent runs next, rather than dispatching what `engine route` computed.
**Consequences** — context isolation becomes the third independent leg of the three-layer test
architecture, and Phase 9's three reviewers parallelise for free. Against it: a delegated subagent
re-reads inputs the main context already paid for, so isolation costs duplicated tokens; if
telemetry shows the trade is bad, the fix is narrowing the subagent's inputs, never returning to
inline.

### D-0026 · Model tier is set by the strength of the downstream check — accepted · 2026-08-06
**Context** — tiering by task class is standard, but "which class" is usually decided by taste. An
early framing here — delegated work gets the heavier model because delegated work is judgement —
was wrong on two counts: it used delegation status as the axis, and it collapsed light verification
(search, extraction) together with deep judgement (architectural review).
**Decision** — tier is inversely proportional to the strength of the check that follows the task
and proportional to the cost of a retry. Strong automated gate → executor tier is safe. Human-only
check, or the task *is* the check → heavy. Closed answer with obvious failure → light. The
framework declares tiers; the harness profile maps tier to model, with a dated reference table.
`praxis.model_tier` is recorded on every LLM span.
**Rejected** — (a) frontier model everywhere: pays reasoning prices for retrieval and for work a
gate would catch anyway; (b) light models for all delegated work: it puts the cheapest model on the
review, which is the one task with no check after it; (c) naming concrete models in the framework:
they age in months, a tier does not.
**Consequences** — the deterministic floor pays twice, catching defects *and* licensing cheaper
models above itself, and D-0014 is satisfied by construction since the author sits at executor and
the reviewer at heavy. Against it: tier assignments are currently reasoned, not measured, and a
wrong one shows up as extra gate attempts rather than as a visible error — which is why no saving
is published before the Gate 7 experiment runs.

### D-0054 · The harness directories are the adapter output; `core/` is the source — accepted · 2026-08-07
**Context** — the target structure in this document placed the adapters at `adapters/antigravity/`
and `adapters/claude-code/`. **Neither harness reads those paths.** Antigravity reads `.agents/` at
the repository root and Claude Code reads `.claude/`; the paths are fixed by the harness, not by
us. Antigravity's plugin form installs to `~/.gemini/antigravity-cli/plugins/`, outside the
repository, which puts an installation step in front of something that works today by cloning.
Neither AI-DLC nor Spec Kit proposes a neutral directory a harness reads, because there is none —
AI-DLC copies into each harness's own path and Spec Kit generates into it.
**Decision** — `core/` is the source. `.agents/` and `.claude/` at the repository root are
**generated from it and committed**. `doctor` regenerates into a temporary directory and diffs, so
a hand-edited adapter fails a check instead of drifting. The `adapters/` directory holds the
per-harness *templates* the generator reads, not files any harness loads.
**Rejected** — (a) hand-copying at install as AI-DLC does: it is the same content in N places with
nothing comparing them, which is the drift this project has already found five times in its own
tooling; (b) generating without committing: it costs the clone-and-run property and adds a build
step to a framework that is currently `git clone`; (c) shipping as an Antigravity plugin: the
install lands outside the repository, so the framework's own configuration stops being versioned
with the framework it configures.
**Consequences** — single-source authorship and zero-install use hold at the same time, and
"the adapters agree with the core" becomes a computed gate rather than a convention — which neither
reference implementation has, and which follows from having an engine rather than from being
cleverer. Against it: generated files are committed, so reviewers see diffs in files nobody edited
and will be tempted to edit them directly; `doctor` becomes load-bearing for a property that is
otherwise invisible; and until `doctor` exists at step 6 the guarantee is intention, not mechanism.

### D-0055 · A harness is a declarative profile; the generator is harness-agnostic — accepted · 2026-08-07
**Context** — this document opened by asserting that the harness is replaceable, then implemented
replaceability as two hand-written adapters. Stating a property and building a special case is the
defect that left the State Engine inert, applied to portability: with hand-written adapters the
third harness costs what the second cost, so the framework buys two vendors rather than escaping
lock-in. New agents ship monthly and the licences a team holds change between years, so the
marginal cost of a harness is the number that decides whether the claim is real.
**Decision** — each harness is a `profile.yaml` under `adapters/<name>/` declaring three things:
the path template for every primitive, the frontmatter shape each primitive takes, and a
`capabilities` block naming what the harness cannot do. The generator reads profiles and is
harness-agnostic. `capabilities: unavailable` is a value `doctor` reports, so a guarantee lost to a
weaker harness is announced rather than silently absent. Same shape as `toolchain-profile.yaml`
under D-0007, extended from languages to harnesses.
**Rejected** — (a) two hand-written adapters, which is the current design: correct output, and the
cost per additional harness never falls; (b) targeting only the shallowest primitive every harness
shares, as AI-DLC does — it makes portability free by removing the enforcement this framework
exists to provide; (c) deferring the generalisation until a third harness is actually needed: the
profile is cheap now and expensive after two adapters are written and depended on, which is the
whole argument for doing it at this point in the ladder rather than later.
**Consequences** — the marginal harness costs one declarative file, and D-0024's weakened
evidentiary claim is partly repaired, since a profile-driven generator is exercised by every
profile including the degenerate `generic/` one. Against it: a data-driven generator is more work
than one that hard-codes two harnesses, and it is work paid before any third harness exists; and a
profile declares mechanics but not behaviour, so two harnesses can agree on every field and still
differ in compaction, context isolation or how a deny is surfaced — which means "portable" here
means the mechanical translation is free and the behavioural difference is visible, not that a
harness swap is a non-event.

### D-0059 · Path coupling is managed by generation and coverage, never by indirection — accepted · 2026-08-07
**Context** — measured before the `core/` move. 597 references to the methodology directory across
80 files resolve to only **59 distinct targets**, and the distribution is extreme: `helpers.md` is
cited **98 times**, `orchestration-rules.md` 54, and the top twelve account for roughly 58% of all
citations. Renaming one directory therefore touches 80 files. The instinct is to add an alias layer
so that a path is written once.
**Decision** — no indirection layer. References stay literal paths, and their correctness rests on
two mechanisms already in this design: `doctor`'s path check, **extended to every authored surface**
rather than the three directories it scans today, and the generator of D-0054, which makes the
harness surfaces regenerate from `core/` so a path change propagates instead of being copied.
**The generator is the indirection**, and inventing a second one would be paying twice.
**Rejected** — (a) a `core/index.yaml` mapping logical names to paths, with documents citing
`{helpers}`: it costs more than it saves across 59 targets, and it breaks D-0053, because
`@core/helpers.md` is an instruction a model executes while `@{helpers}` is not until something
expands it — and that something does not exist until the engine does; (b) cutting the citation
count by inlining shared content into each consumer, which trades one coupling for duplication,
the exact defect that had to be removed from the classification rule; (c) leaving check coverage
where it is — `.agents/` holds 116 of these references and nothing scans it, which is the real
exposure. **A path cited 597 times and checked is safe; one cited ten times and unchecked is not.**
**Consequences** — a path change costs one scripted substitution plus a check that catches misses,
and it costs less again once the adapters are generated rather than written. Against it: until
`doctor`'s coverage is extended at step 6, hand-written harness surfaces can carry stale paths and
still pass green; and the concentration itself is untouched — 98 citations of one file is a
coupling this decision *manages* rather than removes, which is why whether that content belongs in
the always-on layer is deferred to the surface consolidation at step 10 rather than answered here.

### D-0060 · The repository holds the framework, not a sample project — accepted · 2026-08-07
**Context** — found while moving `_praxis/` to `core/`. The repository versioned `backend/`,
`frontend/` and `tests/`, each containing exactly one file: a `GEMINI.md` demonstrating how a
consuming project places per-directory context. It also versions `_praxis-output/` — eight empty
`README.md` placeholders plus a context template and `status.yaml` — which is the output tree a
consuming project writes into. None of it is methodology, profile or engine, and two agent
definitions cited the sample files as though they were framework assets.
**Decision** — what is versioned is **methodology, profiles and engine**. User-side scaffolding —
source directories, per-folder context files, output trees — is created by the installer or by the
engine, never shipped as repository content. `backend/`, `frontend/` and `tests/` are removed now;
`_praxis-output/` waits for step 4, where `state.py` becomes the single writer of `status.yaml` and
can create the tree it needs. Removing it earlier would break that writer's destination before the
writer exists.
**Rejected** — (a) keeping them as examples: a sample project inside the framework is surface that
`doctor` must classify, that every reader must discount, and that ages against the framework it
illustrates — D-0057's argument applied to examples instead of to legacy; (b) moving them under
`docs/` as documentation: it converts a stale artifact into a stale document and keeps the same
maintenance; (c) removing `_praxis-output/` in the same pass, which would leave `status.yaml`
without a home for two ladder steps.
**Consequences** — the repository stops describing two things at once, and the boundary is stated
rather than inferred, so the next scaffolding question has an answer already. Against it: cloning
no longer shows what a configured project looks like, which was a real if accidental benefit — the
installer at step 12 has to provide it or it is simply lost; and eight versioned placeholder files
survive until step 4 purely because something depends on their existence.

### D-0061 · A path substitution rewrites navigation, never history — accepted · 2026-08-07
**Context** — step 2 moved `_praxis/` to `core/` and rewrote 560 references across 77 files. Four
of those references were not navigation: they were sentences describing the move itself, in which
the old path names the *source*. They became self-referential — `mvp.md` instructed the reader to
"move `core/` content unchanged" and to "rewrite `core/` with the trailing slash", and
`deterministic-engine.md` spoke of "extracting `core/` from `core/`". Both suites passed: every
string resolved to a directory that exists, and the retired-value blacklist looks for values a
decision dropped, not for sentences a substitution flattened. The worst of the four destroyed a
stated acceptance criterion — the ladder cell anchoring the `_praxis-output/` trap, placed there
precisely because the finding register lives outside the repository.
**Decision** — a bulk path substitution applies to **navigational** references only. A reference
naming a path as the origin or the prior state of a change is evidence, and is excluded by hand.
The ladder step performing a substitution names the documents that describe the move *before*
running it, and those are reviewed rather than rewritten. What makes this checkable rather than
advisory: a document recording a change must keep naming the prior state, so the source path is
asserted **present** in those documents — the mirror of the retired-value blacklist, which asserts
absence. `tools/consistency.py` carries both tables.
**Rejected** — (a) substituting everywhere and reviewing afterwards, which is what happened: the
review passed green because no tool distinguishes a path that resolves from a sentence that means
something; (b) detecting the self-referential *shape* — `move X content`, `extract X from X`.
Tested against the four real defects it misses the worst one, whose line also carries
`_praxis-output/` and therefore does contain two distinct paths. A heuristic that fails on the
severe case is worse than none, because it grants apparent coverage; (c) an alias layer making
paths substitution-proof, already rejected by D-0059 and for its reason — `@core/helpers.md` is
executable by a model and `@{helpers}` is not.
**Consequences** — the record of a migration survives the migration, and D-0058's line between
evidence and navigation now covers substitutions as well as anchors. The check names the offending
files rather than reporting a count, so a future move fails loudly at the document that lost its
source path. Against it: every bulk substitution now carries a manual review list, a cost that does
not shrink with tooling; and the presence table is only as good as its rows — a move whose
recording documents are never declared is a move this check cannot see.

---

## Related

- [`deterministic-engine.md`](deterministic-engine.md) — the engine this depends on, and why the verdict is not a hook
- [`guardrails.md`](guardrails.md) — the write scoping each adapter enforces
- [`review-rubric.md`](review-rubric.md) — the impartial-judge configuration
- [`../architecture.md`](../architecture.md) — the structure being reorganised
- [`../agents-and-commands.md`](../agents-and-commands.md) — the surface being consolidated, then translated
- [`../decisions.md`](../decisions.md) — global decision index
