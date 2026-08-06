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
| Hooks | `hooks.json` or `settings.json`; **5 consolidated checkpoints** (down from 11 legacy events) | `.claude/settings.json` → `PreToolUse`, `PostToolUse`, `SessionStart`, `Stop` |
| **Write scoping** | `hooks.json` matcher denying the write | `permissions.deny` |
| MCP | `mcp_config.json`; remote servers use `serverUrl`, not `url` | `.mcp.json` |
| Packaging | **Plugin**: `plugin.json`, `hooks.json`, `skills/`, `agents/`, `rules/`, `mcp_config.json` | `.claude/` directory, committed to the repo |
| Subagents | Dynamic — the main agent spawns focused subagents | `.claude/agents/`, invoked by the main agent |
| Migration aid | `agy plugin import gemini` | — |

Claude Code's subdirectory-to-colon namespacing happens to reproduce the Gemini CLI naming
(`/build:story`), so command names survive the migration on that side and change on the
Antigravity side. Neither is a reason to prefer a harness; it is a reason for the core never to
hard-code a command name.

### Correction to the source research

`Mejoras SDD.markdown`, the external research this design draws on, classifies Antigravity as an
opaque harness with no hooks and recommends wrapping the process. **That is out of date:**
Antigravity 2.0 ships `hooks.json` with five checkpoints. Both harnesses use the same hook pattern,
so no process wrapper is needed — which is a large part of why two adapters are affordable at all.

---

## Target structure

```
core/                      ← harness-neutral. The framework.
  methodology/             ← 10 phases, the workflows
  governance/              ← golden rules, DoR/DoD, security domains, DORA map
  agents/                  ← 12 agent definitions
  templates/
  extensions/              ← opt-in governance modules (see adaptive-plan.md)
  transitions.yaml         ← the routing table, machine-readable
  config.yaml

engine/                    ← Python, deterministic (see deterministic-engine.md)

adapters/
  antigravity/             ← plugin.json, hooks.json, skills/*.md, agents/, rules/
  claude-code/             ← .claude/commands/, .claude/agents/, settings.json
  generic/                 ← AGENTS.md only, for any harness that reads it

AGENTS.md                  ← canonical entry point
```

**There is no `gemini-cli/` adapter.** `.gemini/` is deleted, not archived — see D-0022.

`AGENTS.md` is canonical because it is the emerging cross-harness convention: Antigravity reads it,
and `CLAUDE.md` can be a two-line pointer to it. One context file, two harnesses.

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
| `scope-guard` | *new* — enforces the three test layers | `hooks.json` matcher denying the write | `permissions.deny` |
| `security-scan` | `security-scan.py` | pre-write checkpoint | `PreToolUse` on write tools |
| `audit` | `audit-log.py`, `audit-canvas.{sh,ps1}` | post-tool checkpoint | `PostToolUse` |
| `drift` | `sync-check.{sh,ps1}` → `engine drift` | post-tool checkpoint | `PostToolUse` |
| `telemetry` | *new* — span emission | post-tool + session end | `PostToolUse` + `Stop` |
| `session-restore` | `session-restore.py` → `engine state` | session-start checkpoint | `SessionStart` |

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

---

## Related

- [`deterministic-engine.md`](deterministic-engine.md) — the engine this depends on, and why the verdict is not a hook
- [`guardrails.md`](guardrails.md) — the write scoping each adapter enforces
- [`review-rubric.md`](review-rubric.md) — the impartial-judge configuration
- [`../architecture.md`](../architecture.md) — the structure being reorganised
- [`../agents-and-commands.md`](../agents-and-commands.md) — the surface being consolidated, then translated
- [`../decisions.md`](../decisions.md) — global decision index
