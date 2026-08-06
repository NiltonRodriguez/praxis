# Agents and Commands

Counts in this document are verified against the filesystem: **16** agent definitions in
`_praxis/agents/`, **41** TOML commands under `.gemini/commands/`, **11** Markdown workflows and
**5** skills under `.agents/`, **30** workflow definitions under `_praxis/workflows/`, and **10**
templates in `_praxis/templates/`.

---

## The 16 agents

Agents are **functional, not persona-based** — defined by what they do, not by a character they
play. This follows BMAD's finding that persona framing costs context for no methodological
benefit.

Each agent supports two modes:
- **Autonomous** (Level 0–1): takes its input artifact and produces output without asking.
- **Interactive** (Level 2+): asks clarifying questions.

`_praxis/config.yaml` → `agents.always_autonomous` overrides the level default for execution
agents, on the grounds that their inputs were already validated upstream.

| # | Agent | Phase | Writes to |
|---|-------|-------|-----------|
| 1 | Analyst | Discover | `_praxis-output/discovery/` |
| 2 | Product Manager | Plan | `_praxis-output/planning/` |
| 3 | Validator | Validate | `_praxis-output/planning/` (annotates) |
| 4 | Architect | Architect | `_praxis-output/architecture/` |
| 5 | UX Designer | Design | `_praxis-output/design/` |
| 6 | Scrum Master | Stories | `_praxis-output/stories/` — authors and updates the REASONS Canvas |
| 7 | Backend Developer | Build | `backend/**`, `app/**` |
| 8 | Frontend Developer | Build | `frontend/**`, `src/**` |
| 9 | Test Engineer | Test | `**/tests/**`, `**/__tests__/**` |
| 10 | Security Reviewer | Review | `_praxis-output/reviews/` — four security domains |
| 11 | Code Reviewer | Build, Review | `_praxis-output/reviews/` — nine review dimensions |
| 12 | Accessibility Checker | Review | `_praxis-output/reviews/` — WCAG 2.2 AA |
| 13 | Documentation Reviewer | Build, Review | `_praxis-output/reviews/` |
| 14 | Process Analyst | Retro | `_praxis-output/retro/` — retro, course correction, canvas churn |
| 15 | Builder | Meta | `_praxis/` — extends core without editing it |
| 16 | Project Setup | Init | `.gemini/context/`, `_praxis-output/` |

**There is no orchestrator agent.** The Process Analyst owns Phase 10 and explicitly does not
route. See [`architecture.md`](architecture.md) § No orchestrator agent.

### Agent definition format

Each file follows the same shape, which is what makes them substitutable across harnesses:

```
# Agent: {Name}
## Role              — one paragraph, functional
## Phases            — which phases dispatch it
## Input Artifacts   — what it reads
## Output Artifacts  — what it writes
## Scope             — Read / Write / Forbidden globs
## Process           — per-workflow steps, with approval mode
## Quality Criteria  — what "done" means for this agent
## Helpers           — @-references into _praxis/helpers.md
```

---

## The 41 commands

Commands map to phases with a `/phase:workflow` pattern.

```
/project:setup           /project:verify          /task:classify {desc}
/discover:brainstorm     /discover:research       /discover:domain
/plan:brief              /plan:prd                /plan:prfaq
/validate:requirements
/architect:design        /architect:readiness
/design:ux
/stories:breakdown       /stories:sprint
/build:story {id}        /build:review {files}    /build:quick {desc}   /build:spec {desc}
/test:strategy           /test:generate {scope}   /test:gherkin {feature}
/test:performance        /test:contract           /test:data
/review:security {scope} /review:accessibility {scope} /review:docs {scope}
/review:observability {scope}
/refactor:analyze {scope} /refactor:plan {scope}
/retro:run               /retro:course-correct
/spdd:prompt-update {story-id}    /spdd:sync {story-id}
/status                  /praxis:next             /help
/builder:create-agent    /builder:create-workflow  /builder:create-template
```

### What each one does

| Command | Purpose |
|---------|---------|
| `/project:setup` | Interactive configuration — fills context templates, initialises status tracking |
| `/project:verify` | Scans context templates for unfilled placeholders |
| `/task:classify` | Classifies a task into level 0–4 and names the entry command |
| `/discover:brainstorm` | Runs eight ideation techniques on a problem statement |
| `/discover:research` | Competitive and market analysis |
| `/discover:domain` | Domain knowledge, ubiquitous language, entity map |
| `/plan:brief` | Lightweight product brief (L0–L1) |
| `/plan:prd` | Full PRD from brief or discovery output |
| `/plan:prfaq` | Working-backwards PRFAQ |
| `/validate:requirements` | The five-step validation pipeline |
| `/architect:design` | System architecture from validated requirements |
| `/architect:readiness` | Readiness check across seven dimensions |
| `/design:ux` | User flows, wireframe descriptions, WCAG plan |
| `/stories:breakdown` | PRD → epics and stories with REASONS Canvases; HITL approval is Gate 6 |
| `/stories:sprint` | Sprint plan with dependency ordering |
| `/build:story` | Generates code from the approved canvas |
| `/build:quick` | L0 micro-task with a lightweight spec and plan confirmation |
| `/build:spec` | L1 implementation with a lightweight spec (≤3 files) |
| `/build:review` | Code review for Clean Code, SOLID, architecture compliance |
| `/test:strategy` | Risk-based strategy: pyramid, coverage targets, critical paths |
| `/test:generate` | Suites derived strictly from the canvas — improvisation is forbidden |
| `/test:gherkin` | Given-When-Then acceptance scenarios |
| `/test:performance` | Performance scenarios with baselines and targets |
| `/test:contract` | Consumer-driven contract tests |
| `/test:data` | Synthetic test-data catalogue with edge and boundary values |
| `/review:security` | Four-domain review: OWASP Web + LLM + Agentic + NIST AI RMF |
| `/review:accessibility` | WCAG 2.2 AA verification |
| `/review:docs` | Docstrings, API docs, service contracts |
| `/review:observability` | Metrics, logs and traces across backend, frontend, agentic |
| `/refactor:analyze` | Detects smells, maps techniques, assesses blast radius |
| `/refactor:plan` | Ordered refactoring plan with safety steps |
| `/retro:run` | Sprint retro — three outputs |
| `/retro:course-correct` | Scope adjustments, including canvas-churn-driven flags |
| `/spdd:prompt-update` | Rule SYNC-1 — fix the canvas after a Gate 7/8 failure, then regenerate |
| `/spdd:sync` | Rule SYNC-2 — mirror a non-behavioural refactor into canvas §S |
| `/status` | Project state and next command, by table lookup |
| `/praxis:next` | Router — single-line output |
| `/help` | Framework guide |
| `/builder:create-agent` | Interactive custom agent creation |
| `/builder:create-workflow` | Custom workflow plus its command file |
| `/builder:create-template` | Custom document template |

### Command definition format

Each is a TOML file with a `description` and a `prompt` heredoc containing an explicit
`APPROVAL MODE:` line, `@{file}` context injections, numbered steps, and a verdict clause.

**These do not survive the harness migration.** Antigravity CLI has no TOML command format —
commands become Markdown skills with YAML frontmatter. The conversion is mechanical and is
specified in [`design/harness-adapters.md`](design/harness-adapters.md).

---

## What v2 becomes

**Designed, not built.** Two consolidations, and one distinction the framework had not been
making.

### The distinction: two surfaces, not one

The surface budget was being measured as a single number. It is two, and only one of them is
friction for the user.

| Surface | Budget | What it is |
|---|---|---|
| **User-facing commands** | **≤ 6** | What a person has to know exists |
| Internal skills | ≤ 20 | What the loop invokes on their behalf |
| Agents | ≤ 13 | Who does the work |

The user-facing surface is five:

| Command | When |
|---|---|
| `/praxis <intent>` | The only recurring one. With **no argument** it prints help and current state, which is why there is no separate `/help` |
| `/praxis:status` | Where the cycle stands |
| `/praxis:init` | Once per project — `engine init`, no model |
| `/praxis:run <phase>` | Expert mode: dispatches one internal skill, manually |
| `/praxis:dashboard` | The telemetry |

Everything below is invoked by the loop after `engine route` computes it. See
[D-0040](decisions.md) and [`design/interaction-model.md`](design/interaction-model.md).

### 41 commands → 19 skills

| From | To | Basis |
|---|---|---|
| `/build:quick` `:spec` `:story` | **`build`** | Tier comes from the approved plan |
| `/plan:brief` `:prd` `:prfaq` | **`plan`** | Artifact selected by tier |
| `/review:security` `:accessibility` `:docs` `:observability` `/build:review` | **`review`** | Dimensions selected by opted-in extensions |
| `/test:generate` `:gherkin` `:performance` `:contract` `:data` | **`test`** | Output kind selected by risk level — how `qa-guidelines.md` already selects techniques. `:gherkin` disappears entirely: acceptance is **compiled**, not generated ([D-0006](decisions.md)) |
| `/discover:brainstorm` `:research` `:domain` | **`discover`** | Three modes of one activity |
| `/architect:design` `:readiness` | **`architect`** | Readiness is the gate check of design, not a separate act |
| `/refactor:analyze` `:plan` | **`refactor`** | Analysis without a plan is not actionable |
| `/retro:run` `:course-correct` | **`learn`** | PDCL absorbs both |
| `/project:setup` `:verify` · `/praxis:next` | **`engine init`, `doctor`, `route`** | Deterministic. Not model work |
| `/builder:*` · `/stories:sprint` | **deferred** | Speculative generality; L4 only |
| — | **`guardrails`** *(new)* | Inspect the toolchain profile, the mutation baseline, active waivers |
| — | **`telemetry`** *(new)* | Summarise the cycle, open the dashboard |

**19:** `classify` · `discover` · `plan` · `validate` · `architect` · `design` · `stories` ·
`build` · `test` · `test-strategy` · `review` · `refactor` · `learn` · `spdd-update` ·
`spdd-sync` · `status` · `help` · `guardrails` · `telemetry`

### 16 agents → 12

| Change | Basis |
|---|---|
| `backend-developer` + `frontend-developer` → **`developer`** | Identical process: read canvas §O, generate, emit a verdict. What differs is the scope globs and which guidelines load JIT — a parameter, not an agent |
| `accessibility-checker` + `documentation-reviewer` → folded into review | Documentation returns to 5R pillar ③ Readability, where an undocumented public API is a readability defect rather than a category |
| `builder` · `project-setup` → **deferred / `engine`** | Scaffolding and checking are deterministic |
| `code-reviewer` **splits** into `code-reviewer` + `quality-reviewer` | See below |

**12:** `analyst` · `product-manager` · `validator` · `architect` · `ux-designer` ·
`scrum-master` · `developer` · `test-engineer` · `security-reviewer` · `code-reviewer` ·
`quality-reviewer` · `process-analyst`

**Why the reviewer splits while everything else merges.** Folding accessibility and documentation
in left `code-reviewer` at eleven dimensions; adding maintainability would have made twelve. A
reviewer with twelve dimensions is the ambiguity the consolidation exists to remove — it stops
having a criterion and becomes a list. Three agents with one coherent question each is fewer moving
parts than one agent with a checklist, at the same head count.

| Reviewer | Owns | 5R |
|---|---|---|
| `code-reviewer` | Does the code hold together? | ① Architecture · ③ Readability · ④ Reliability · ⑤ Resilience · ✳ Consistency |
| `security-reviewer` | Can it be attacked? | ② Risk, plus mandatory dependency scanning |
| `quality-reviewer` | Will it survive? | Cross-cutting: efficiency/green · observability · accessibility |

Net: **16 → 12 agents, 41 → 19 skills, and 5 commands a user must know.**

### Who owns each test layer

Not all four are agents, and that is the point ([D-0006](decisions.md), [D-0027](decisions.md)):

| Layer | Owner | Why it cannot be the previous one |
|---|---|---|
| 1 · Unit / TDD | `developer` | It is theirs; freezing it would break red-green-refactor |
| 2 · Adversarial | `test-engineer` | Isolated context, so it does not inherit the developer's reasoning |
| 3 · Acceptance | **`engine compile-acceptance`** — no agent | Compiled from canvas §R, so no model phrases it |
| 4 · Exploratory | **the human** | The only source of information that does not descend from the canvas |

### Two changes to the agent definition format

1. **`Scope` stops being prose and becomes enforcement.** Today the section is text nothing
   applies, and it does not hold even as text: `backend-developer.md` claims `src/**` while
   `test-engineer.md` claims `**/*.test.*`, and `src/x.test.ts` belongs to both. In v2 it is the
   source for `permissions.deny` in Claude Code and the `hooks.json` matcher in Antigravity
   ([D-0010](decisions.md)).
2. **Every agent emits `decided_by` on the decisions it records** — actor, identity, skill, model
   tier, evidence. An agent may decide; it may not decide anonymously ([D-0041](decisions.md)).

Execution mode and model tier are **not** agent fields. They are columns of `transitions.yaml`,
because an agent choosing whether to run as a subagent is an agent making a routing decision
([D-0030](decisions.md)).

---

## Three definition layers

There are three places behaviour is defined, and they are not duplicates:

| Layer | Location | Count | Role |
|-------|----------|-------|------|
| Workflow | `_praxis/workflows/{phase}/{name}.md` | 30 | The prose procedure — harness-neutral |
| Command | `.gemini/commands/{phase}/{name}.toml` | 41 | Gemini CLI invocation wrapper |
| Workflow (Antigravity) | `.agents/workflows/{name}.md` | 11 | Antigravity invocation wrapper |

Antigravity uses hyphens (`/build-quick`) where Gemini CLI uses colons (`/build:quick`); the
underlying workflow is the same file. The `.agents/` surface is currently a reduced subset —
11 workflows and 5 skills against 41 commands and 16 agents — which is the gap the migration
closes.

---

## Extending — the Builder

The Builder creates custom agents, workflows and templates without editing framework core:

```
/builder:create-agent      → _praxis/agents/{name}.md
/builder:create-workflow   → _praxis/workflows/{phase}/{name}.md  (+ command file)
/builder:create-template   → _praxis/templates/{name}.md
```

See [`builders.md`](builders.md) for the extension contract and its limits.

**Deferred in v2.** The Builder is machinery for extending a framework that does not yet have a
second user, and adding an agent by hand costs one file. It is the clearest case of speculative
generality in the current surface — which is worth naming, because the framework's own guidelines
warn against exactly that pattern in the code it generates.

---

## Related

- [`decisions.md`](decisions.md) — why each consolidation was made, and what was rejected
- [`design/interaction-model.md`](design/interaction-model.md) — the five user-facing commands
- [`design/review-rubric.md`](design/review-rubric.md) — the 5R pillars the three reviewers own
- [`design/guardrails.md`](design/guardrails.md) — the four test layers and their owners
- [`design/harness-adapters.md`](design/harness-adapters.md) — how a skill becomes an invocation
- [`phases.md`](phases.md) — which phase dispatches which agent
