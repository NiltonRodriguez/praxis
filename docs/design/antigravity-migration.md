# Design — Antigravity Migration and Harness Portability

**Status: designed, not built.** Moves PRAXIS from Gemini CLI to Antigravity CLI, and in doing
so makes the harness replaceable.

---

## Why now

Google retired Gemini CLI for free, Pro and Ultra tiers on **2026-06-18**, replaced by
Antigravity CLI (`agy`) — a Go binary sharing architecture with the Antigravity 2.0 desktop app,
released 2026-05-19. Enterprise access to Gemini CLI continues; the tiers this framework was
developed against do not.

PRAXIS was built explicitly *Gemini-native*: "every capability uses the native mechanism, TOML
for commands, `settings.json` for governance, hooks for automation." That was a reasonable bet
and it is now a liability. TOML commands do not exist in Antigravity CLI.

The right response is not to rebuild native to Antigravity and take the same bet twice. **The
harness is an execution surface, not the framework.** This migration is the occasion to make
that structurally true.

---

## What actually changes

| Concept | Gemini CLI (today) | Antigravity CLI (`agy`) |
|---|---|---|
| Context file | `GEMINI.md`, hierarchical, `@import` | `AGENTS.md` — also reads `GEMINI.md` for compatibility |
| Commands | 41 `.toml` under `.gemini/commands/` | **Markdown skills with YAML frontmatter** |
| Skill location | — | `.agents/skills/` (workspace), `~/.gemini/antigravity-cli/skills/` (global) |
| Settings | `.gemini/settings.json` | `~/.gemini/antigravity-cli/settings.json`, plus `.agents/` for workspace |
| Hooks | 5 `AfterTool` entries + 1 `SessionStart` | `hooks.json` or `settings.json`; **5 consolidated checkpoints** (down from 11 legacy events) |
| MCP | `settings.json` → `mcpServers` | `mcp_config.json`; remote servers use `serverUrl`, not `url` |
| Packaging | — | **Plugins**: `plugin.json`, `hooks.json`, `skills/`, `agents/`, `rules/`, `mcp_config.json` |
| Subagents | Not available | Dynamic — the main agent spawns focused subagents for parallel work |
| Migration aid | — | `agy plugin import gemini` |

A skill's frontmatter is minimal:

```yaml
---
name: build-story
description: Generate code from an approved REASONS Canvas
---
```

The description is what the agent matches intent against, so it does real work and is not
decoration.

Naming differs: Antigravity uses hyphens (`/build-story`) where Gemini CLI used colons
(`/build:story`).

---

## Target structure

```
core/                      ← harness-neutral. The framework.
  methodology/             ← 10 phases, 30 workflows
  governance/              ← golden rules, DoR/DoD, security domains, DORA map
  agents/                  ← 16 agent definitions
  templates/               ← 10 templates
  extensions/              ← opt-in governance modules (see adaptive-plan.md)
  transitions.yaml         ← the routing table, machine-readable
  config.yaml

engine/                    ← Python, deterministic (see deterministic-engine.md)

adapters/
  antigravity/             ← plugin.json, hooks.json, skills/*.md, agents/, rules/
  gemini-cli/              ← frozen, labelled legacy
  generic/                 ← AGENTS.md only, for any harness that reads it

AGENTS.md                  ← canonical entry point
```

### The rule that makes it portable

**Adapters contain translation, never methodology.**

An adapter file names a workflow, sets an approval mode, and injects context. It does not
explain how to do the work — that lives in `core/methodology/`. An adapter skill should be
short; when one grows past roughly forty lines of non-invocation prose, methodology has leaked
into it.

`engine doctor` enforces this as a check, so portability is verified rather than intended.

Concretely, a skill becomes:

```markdown
---
name: build-story
description: Generate code from an approved REASONS Canvas
---
Approval mode: auto_edit

Follow @core/methodology/build/implement-story.md.
Load @core/agents/backend-developer.md or @core/agents/frontend-developer.md
by story type. Resolve the canvas per @core/helpers.md#canvas-location-resolution.

On completion run:
  python -m engine verdict --gate 7 --story {story-id} ...
```

Everything substantive is behind an `@`-reference into `core/`. Porting to another harness means
writing that wrapper again, not the methodology.

`AGENTS.md` becomes the canonical entry point because it is the emerging cross-harness
convention — Antigravity reads it, and so do other agent CLIs. `GEMINI.md` and any future
`CLAUDE.md` become thin pointers to it.

---

## Hook consolidation

Antigravity collapsed eleven legacy hook events into five checkpoints, which forces a decision
that is overdue anyway — the current six `AfterTool` entries include an unnecessary duplicate
and three scripts duplicated across `.sh` and `.ps1`.

| Target hook | Absorbs | Notes |
|---|---|---|
| `security-scan` | `security-scan.py` | Unchanged in purpose |
| `verdict` | `gate-verdict.{sh,ps1}` | Becomes `engine verdict`; single Python implementation |
| `audit` | `audit-log.py`, `audit-canvas.{sh,ps1}` | One audit writer, event-typed |
| `drift` | `sync-check.{sh,ps1}` | Becomes `engine drift` |
| `ledger` | — | New: cost, tokens, retries per cycle |

`gate-checkpoint.py` and `session-restore.py` fold into the engine: checkpointing is a
harness-specific capability that belongs behind an adapter interface, and state restoration is
`engine state` plus a session-start invocation.

Net effect: ten scripts in three languages become one Python package plus five thin hook
declarations.

---

## Subagents

Antigravity supports dynamic subagents. This is genuinely new capability and deserves a caution.

The natural temptation is to give each of the 16 agents a subagent and let them collaborate.
**That would reintroduce exactly the failure mode v1.1 removed.** Rule DISPATCH-1 exists because
agents invoking agents produces emergent routing that nobody controls; the fact that the harness
now makes it easy does not make it correct.

Where subagents are legitimate: parallelising work that is already independent under the current
design. The Phase 9 reviews — security, accessibility, docs, observability — read the same
inputs, write to separate files and do not depend on one another. Running them concurrently is a
latency win with no routing implication.

Where they are not: anything that would let one agent decide what another does next.

---

## Migration path

Six stages, each leaving the framework usable.

| Stage | Work | Check |
|---|---|---|
| 1 | Build `engine` with `state`, `verdict`, `doctor` | `doctor` runs clean |
| 2 | Extract `core/` — move `_praxis/` content, no rewriting | `doctor` finds no broken references |
| 3 | `transitions.yaml` from the Markdown table; `orchestration-rules.md` becomes prose about it | `doctor` confirms table ↔ config agreement |
| 4 | Generate `adapters/antigravity/` skills from the 41 TOML commands | 41 skills; each ≤40 lines of non-invocation prose |
| 5 | Consolidate hooks to five; retire `.sh`/`.ps1` pairs | Every hook fires on Antigravity |
| 6 | Freeze `adapters/gemini-cli/`; `AGENTS.md` becomes canonical | Both adapters resolve into the same `core/` |

Stage 4 is mostly mechanical — a TOML prompt body maps to a skill body — but it is the stage
where methodology will try to leak into adapters, since the current TOML files contain a good
deal of it. The ≤40-line check is the guard.

`agy plugin import gemini` may help with stage 5's mechanics. It will not do stages 2–4, which
are the substance.

---

## What is deliberately not being done

**Rebuilding native to Antigravity.** Being *Gemini-native* is what made this migration
expensive. Being *Antigravity-native* would set up the same bill next time. The adapters are
allowed to be thin and slightly less idiomatic than a native implementation; that is the price
of portability and it is worth paying.

**Waiting for the harness to settle.** It will not. Antigravity 2.0 is four months old and the
community reports feature gaps against Gemini CLI. The response is to keep the framework's value
in `core/` and `engine/`, where a harness release cannot reach it.

---

## Related

- [`deterministic-engine.md`](deterministic-engine.md) — the engine this depends on
- [`../architecture.md`](../architecture.md) — the structure being reorganised
- [`../agents-and-commands.md`](../agents-and-commands.md) — the 41 commands being converted
- [`../../.agents/README.md`](../../.agents/README.md) — the current Antigravity surface
