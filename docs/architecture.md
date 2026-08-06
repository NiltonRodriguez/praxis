# Architecture

PRAXIS is organised as four layers, from methodology down to infrastructure. The design rule
that produced this shape is stated once and applied throughout: **a rule that cannot be
enforced somewhere concrete is marked `[advisory]` rather than presented as a control.**

Read this alongside [`../README.md`](../README.md) § Status by layer, which states which parts
of what follows are wired up today and which are not.

---

## The four layers

```
┌─────────────────────────────────────────────────────┐
│  LAYER 4: PHASE-CONTEXTUAL ENFORCEMENT              │
│  Approval modes, tool access, and context loading   │
│  change with the active phase.                      │
├─────────────────────────────────────────────────────┤
│  LAYER 3: INFRASTRUCTURE ENFORCEMENT                │
│  settings.json, hooks, sandboxing, checkpointing,   │
│  secret redaction.                                  │
├─────────────────────────────────────────────────────┤
│  LAYER 2: GOVERNANCE OVERLAY                        │
│  DORA capability map, golden rules, 4-domain        │
│  security (OWASP Web + LLM + Agentic, NIST AI RMF), │
│  Definition of Ready / Done.                        │
├─────────────────────────────────────────────────────┤
│  LAYER 1: METHODOLOGY ENGINE                        │
│  10 phases, 16 agents, 41 commands, artifact chain, │
│  scale adaptation (Level 0–4), Builder, status YAML.│
├─────────────────────────────────────────────────────┤
│  BRIDGE: AGENTS.md / GEMINI.md                      │
│  Root context wiring all layers into one entry point│
└─────────────────────────────────────────────────────┘
```

### Layer 4 — phase-contextual enforcement

Approval mode and tool access change with the active phase, so the same agent is not equally
free in Discover and in Build.

| Phase | Approval mode | Tool access | Why |
|-------|--------------|-------------|-----|
| Discover / Plan | `approve_always` | Read-only | Decisions that shape everything downstream |
| Validate | `approve_always` | Read-only | Assessment only |
| Architect / Design | `approve_always` | Read + write artifacts | Foundational; expensive to reverse |
| Stories | `auto_edit` | Read + write artifacts | Formulaic generation from validated input |
| Build | `auto_edit` | Full (write, terminal, edit) | Fast iteration bounded by batch limits |
| Test | `auto_edit` | Full (write, terminal) | Test generation is low-blast-radius |
| Review | `approve_always` | Read-only + report write | Last human gate before merge |
| Retro | `approve_always` | Read + write artifacts | Conclusions need human validation |

**Honest caveat.** This table is applied by prompt instruction, not by the harness. Gemini CLI
has no per-command `settings.json` switching, which is recorded in
`.gemini/settings.json` → `_approvalMode_per_phase._doc`. Layer 4 is real as a design, but its
enforcement strength is Layer 1's, not Layer 3's.

---

## No orchestrator agent

Routing between phases is not delegated to an agent. It is a lookup against the transition
table in [`../_praxis/governance/orchestration-rules.md`](../_praxis/governance/orchestration-rules.md) §2,
keyed on `(current.phase, gate verdict, project.level)`.

The reasoning: an LLM asked to dispatch other LLMs hallucinates routing decisions, drifts from
its role, and spends tokens deciding things that should be a lookup. PRAXIS v1.0 had exactly
that problem — every `/status` re-derived routing from prose. v1.1 made routing a table.

Three rules keep it that way:

- **STATE-1** — on unknown state, the engine consults the artifact filesystem or asks for
  `/status`. It never guesses.
- **DISPATCH-1** — agents never invoke other agents. If a workflow needs another agent's
  output, it reads the artifact.
- **DISPATCH-2** — a subagent receives artifacts and returns artifacts. Never conversation
  history in, never a routing decision out. See
  [`design/harness-adapters.md`](design/harness-adapters.md).
- **Builder constraint** — the Builder may add rows to the transition table and reason codes to
  the verdict schema. It may not create an `orchestrator`, `coordinator` or `router` agent.

**"No orchestrator" means no model decides the sequence. It does not mean no delegation.**
That distinction was invisible while Gemini CLI had no subagents, so an "agent" was a context
configuration loaded into one accumulating context rather than a process. Both target harnesses
now support subagents, and judging phases run in isolated ones — deciding *what runs next* stays
a lookup either way. See [`design/harness-adapters.md`](design/harness-adapters.md) § Execution
modes.

**What "deterministic" does and does not mean here.** The *decision surface* is constrained to
a table with an explicit no-reasoning clause. The *lookup itself* is still performed by the
model reading a Markdown table — it is not code. Moving it into code is the subject of
[`design/deterministic-engine.md`](design/deterministic-engine.md).

---

## Artifact chain

Each phase reads **only its predecessor's output**, not the accumulated project history.

```
DISCOVER → research-brief.md
PLAN     → PRD.md                (reads research-brief)
VALIDATE → annotated PRD         (reads PRD)
ARCHITECT→ architecture.md       (reads validated PRD)
STORIES  → epics/ + sprint-plan  (reads PRD + architecture)
BUILD    → source code           (reads story + architecture + JIT rules)
TEST     → test files            (reads source + story)
REVIEW   → review reports        (reads source + tests + checklists)
RETRO    → retrospective         (reads reviews + sprint status)
```

Design target: roughly 500 lines of context per phase. This is a structural property of the
chain, not a measured result — see [`green-and-efficiency.md`](green-and-efficiency.md) for why
that distinction matters.

---

## Knowledge base — JIT-loaded reference

Agents need architecture knowledge to avoid inventing patterns and trade-offs. Rather than
loading a large corpus, PRAXIS uses a router plus a tiered catalogue.

```
ALWAYS LOADED (~250 lines)
  knowledge-base.md — router: decision trees, pattern index, role→file mapping

JIT-LOADED (on demand, per decision point)
  principles.md                 — SOLID, DRY, KISS
  architecture-styles-backend.md  — backend architecture styles
  architecture-styles-frontend.md — frontend architecture styles
  design-patterns.md            — GoF + DDD + architectural
  integration-patterns.md       — API Gateway, BFF, messaging
  agentic-architecture.md       — agent patterns, MCP, A2A
  refactoring-guidelines.md     — smells and techniques
  observability-guidelines.md   — metrics, logs, traces
```

The router is always loaded by build and review agents. When an agent reaches an architecture
decision it follows `@` references to load only the relevant catalogue section. No single file
exceeds roughly 1,200 lines.

This is file-based retrieval without retrieval infrastructure — it keeps the framework
tool-independent, which is also what makes the harness adapters in
[`design/harness-adapters.md`](design/harness-adapters.md) possible.

---

## Directory structure

```
project-root/
├── AGENTS.md                    ← Root context, cross-harness entry point
├── GEMINI.md                    ← Gemini CLI context (legacy surface)
│
├── _praxis/                     ← Methodology engine — HOW work is done
│   ├── agents/                  ← 16 agent definitions
│   ├── workflows/               ← 30 workflow definitions, by phase
│   ├── templates/               ← 10 document templates
│   ├── governance/              ← 8 files: golden rules, DORA map, DoR/DoD, orchestration
│   ├── guidelines/              ← 18 files: standards, 4-domain security, knowledge base
│   ├── helpers.md               ← Shared instructions, referenced by every agent
│   └── config.yaml              ← Global configuration
│
├── _praxis-output/              ← Generated artifacts — WHAT was produced
│   ├── status.yaml              ← Project state (phase, level, gates, metrics)
│   ├── audit/                   ← Session audit logs and canvas events
│   └── discovery|planning|architecture|design|stories|reviews|retro/
│
├── .gemini/                     ← Gemini CLI integration
│   ├── settings.json            ← Approval modes, sandboxing, hooks, redaction
│   ├── commands/                ← 41 TOML custom commands, by phase
│   ├── scripts/                 ← 10 hook scripts (Python, Bash, PowerShell)
│   ├── context/                 ← 4 project knowledge templates
│   └── specs/                   ← Lightweight specs (Level 0–1)
│
├── .agents/                     ← Antigravity integration
│   ├── rules/                   ← 2 always-on behavioural rules
│   ├── workflows/               ← 11 Markdown slash commands
│   ├── skills/                  ← 5 auto-discovered agent skills
│   └── README.md                ← Antigravity setup guide
│
├── JULES.md                     ← Jules prompt templates
└── backend|frontend|tests/GEMINI.md   ← Directory-scoped JIT rules
```

### Separation of concerns

| Directory | Purpose | Modified by |
|-----------|---------|-------------|
| `_praxis/` | **How** work is done — methodology, governance, guidelines | Framework maintainers / Builder |
| `_praxis-output/` | **What** was produced — artifacts | Agents during workflows |
| `.gemini/`, `.agents/` | **Integration** with a specific harness | Project leads |

The target structure separates these further, so that harness directories contain translation
only and never methodology — see
[`design/harness-adapters.md`](design/harness-adapters.md).

---

## Related

- [`phases.md`](phases.md) — the 10 phases, gates and scale adaptation
- [`agents-and-commands.md`](agents-and-commands.md) — the 16 agents and 41 commands
- [`governance.md`](governance.md) — security domains, DORA map, ISTQB, pre-commit gates
- [`../_praxis/governance/orchestration-rules.md`](../_praxis/governance/orchestration-rules.md) — the State Engine contract
