# PRAXIS — Production-Ready AI eXtensible Intelligence System

> A complete AI-driven software development framework built natively for the Google Gemini ecosystem.

![Version](https://img.shields.io/badge/Version-1.1-green.svg)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-yellow.svg)](https://opensource.org/license/apache-2.0)
[![Gemini](https://img.shields.io/badge/Google-Gemini-purple.svg)](https://gemini.google.com/)
[![Language](https://img.shields.io/badge/Language-Python-blue.svg)](https://www.python.org/)
[![Language](https://img.shields.io/badge/Language-Markdown-blue.svg)](https://en.wikipedia.org/wiki/Markdown)
[![Language](https://img.shields.io/badge/Language-TOML-blue.svg)](https://toml.io/)

**Version**: 1.1
**License**: Apache-2.0
**Design principle**: Every capability must be enforceable, not just advisable.

**v1.1 highlights**: Functional **State Engine** (no orchestrator agent — deterministic routing via `_praxis/governance/orchestration-rules.md`). **REASONS Canvas** as the binding implementation spec (R/E/A/S/O/N/Safeguards). **Sync-not-Handoff** rule — fix the prompt, not the code. **Process Analyst** owns Phase 10 with three retro outputs including a canvas-churn report. See "Orchestration as Code", "Structured-Prompt Driven Development (SPDD)", and "Canvas Audit & Churn Metrics" sections below.

---

## What Is PRAXIS?

PRAXIS orchestrates the full product lifecycle — from ideation through deployment — using AI agents governed by structured security and governance controls.

Unlike frameworks adapted for Gemini after the fact, PRAXIS was designed from the ground up to leverage Gemini CLI's native features as first-class primitives:

- **Custom commands** (TOML) — 41 slash commands organized by development phase (incl. /praxis:next, /spdd:prompt-update, /spdd:sync)
- **Hooks** — automated security scanning, audit logging, and state restoration
- **Sandboxing** — Docker/Seatbelt infrastructure isolation
- **settings.json** — machine-enforced governance (approval modes, tool allowlists)
- **Hierarchical context** — `GEMINI.md` with `@import` modular loading
- **Checkpointing** — automatic rollback points at every quality gate
- **Plan mode** — spec-first workflow with model routing
- **MCP integration** — live data from external systems (Jira, Sonar, GitHub)
- **ISTQB test design** — formal test techniques (EP, BVA, Decision Tables, State Transition)
- **Pre-commit quality gates** — formatting, linting, type checking, complexity, coverage
- **REASONS Canvas** — R/E/A/S/O/N/Safeguards binding spec per story; HITL Gate 6 approval; Sync-not-Handoff routing keeps it live with code
- **Documentation review** — automated docstring, API docs, and contract verification

---

## Design Principles

1. **Enforce, don't advise.** Every rule has a corresponding enforcement mechanism. Behavioral rules are backed by `settings.json` constraints, hooks, or sandboxing. Rules that can only be advised are explicitly marked as `[advisory]`.

2. **Load only what you need.** The artifact chain ensures each phase loads only its predecessor's output — not the full project history. Context stays efficient regardless of project size.

3. **Right-size everything.** Project scale determines which phases run, how many agents activate, what approval mode applies, and how many artifacts are generated.

4. **Green by design.** Computational waste is prevented structurally at design time through batch limits, JIT loading, artifact chains, phase skipping, and algorithm complexity constraints — rather than measured after the fact. Efficiency is a built-in quality attribute, not an afterthought. Refactoring cures waste in existing code; observability provides visibility into runtime behavior.

5. **Safe by design.** Every change at every tier — including single-file micro-fixes — has a plan step with HITL confirmation, blast radius analysis, spec traceability, and full test suite anti-regression. The human confirms what will change before any code is written. Safety is a structural property of every workflow, not an opt-in behavior.

6. **Checkpoint at every gate.** Quality gates create Gemini checkpoints. Failed phases roll back to the checkpoint — no manual undo needed.

7. **One artifact in, one artifact out.** Every phase consumes a defined input and produces a defined output, creating a traceable chain from idea to deployment.

8. **Gemini-native, not Gemini-adapted.** Every capability uses the native mechanism: TOML for commands, `settings.json` for governance, hooks for automation.

9. **Extensible by default.** The Builder system creates custom agents, workflows, and templates without modifying framework core files.

---

## Architecture — 4-Layer Model

```
┌─────────────────────────────────────────────────────┐
│  LAYER 4: PHASE-CONTEXTUAL ENFORCEMENT              │
│  Approval modes, tool access, and context loading    │
│  change dynamically based on the current phase.      │
├─────────────────────────────────────────────────────┤
│  LAYER 3: INFRASTRUCTURE ENFORCEMENT                 │
│  settings.json, hooks, sandboxing, checkpointing,    │
│  secret redaction, Conseca LLM security checker.     │
├─────────────────────────────────────────────────────┤
│  LAYER 2: GOVERNANCE OVERLAY                         │
│  DORA 2025 alignment, golden rules, 4-domain security │
│  (OWASP Web+LLM+Agentic, NIST AI RMF), DoR/DoD.     │
├─────────────────────────────────────────────────────┤
│  LAYER 1: METHODOLOGY ENGINE                         │
│  10 phases, 16 agents, 41 commands, artifact chain,  │
│  scale adaptation (Level 0-4), Builder, status YAML. │
├─────────────────────────────────────────────────────┤
│  BRIDGE: GEMINI.md                                   │
│  Root context wiring all layers into one entry point.│
└─────────────────────────────────────────────────────┘
```

### Layer 4: Phase-Contextual Enforcement (PRAXIS Original)

This layer is unique to PRAXIS. Approval modes, tool access, and context loading change dynamically based on the current development phase:

| Phase | Approval Mode | Tool Access | Rationale |
|-------|--------------|-------------|-----------|
| Discover / Plan | `approve_always` | Read-only | Critical decisions — human reviews everything |
| Validate | `approve_always` | Read-only | Quality gate — assessment only |
| Architect / Design | `approve_always` | Read + write artifacts | Foundational decisions need human approval |
| Stories | `auto_edit` | Read + write artifacts | Formulaic generation — safe to auto-approve |
| Build | `auto_edit` | Full (write, terminal, edit) | Fast iteration bounded by batch limits |
| Test | `auto_edit` | Full (write, terminal) | Test generation is safe |
| Review | `approve_always` | Read-only + report write | Final human gate before merge |
| Retro | `approve_always` | Read + write artifacts | Retrospective insights need human validation |

---

## 10 Phases with Quality Gates

```
 DISCOVER → PLAN → VALIDATE → ARCHITECT → DESIGN →
 STORIES → BUILD → TEST → REVIEW → RETRO
```

Every phase has a quality gate. Passing a gate creates a Gemini checkpoint. Failing a gate blocks progress and recommends remediation.

| # | Phase | Goal | Lead Agent | Key Commands | Gate Criteria |
|---|-------|------|-----------|-------------|---------------|
| 1 | **Discover** | Understand the problem space | Analyst | `/discover:brainstorm`, `/discover:research` | Problem articulated, users identified |
| 2 | **Plan** | Define requirements & scope | Product Manager | `/plan:brief`, `/plan:prd` | All FRs have acceptance criteria |
| 3 | **Validate** | Verify requirement quality | Validator | `/validate:requirements` | Granularity, INVEST, completeness, conflict-free |
| 4 | **Architect** | Design technical architecture | Architect | `/architect:design`, `/architect:readiness` | Readiness score ≥ 90% |
| 5 | **Design** | Define user experience | UX Designer | `/design:ux` | All flows covered, WCAG documented |
| 6 | **Stories** | Break into implementable stories | Scrum Master | `/stories:breakdown`, `/stories:sprint` | All requirements traced, REASONS Canvas approved (HITL Gate 6, HA Skills met) |
| 7 | **Build** | Implement production code | Backend/Frontend Dev | `/build:story`, `/build:quick`, `/build:spec` | Code compiles, pre-commit passes (format+lint+type+complexity), **full project test suite passes**, ≤500 lines |
| 8 | **Test** | Generate and execute tests | Test Engineer | `/test:generate`, `/test:gherkin` | **Full project test suite passes**, coverage ≥80%/70%, ISTQB techniques applied |
| 9 | **Review** | Final quality & security gate | Security/Accessibility/Docs | `/review:security`, `/review:accessibility`, `/review:docs` | No Critical/High findings, docs complete, **efficiency review passed** |
| 10 | **Retro** | Capture learnings + canvas-churn metrics | Process Analyst | `/retro:run`, `/retro:course-correct` | Three retro outputs created (retro, course-correction, canvas-churn) |

### Phase 3: Validate — Requirement Quality Gates

Phase 3 runs a 5-step validation pipeline on requirements to ensure they are implementation-ready:

| Step | Gate | Criteria |
|------|------|----------|
| 0 | Granularity | Requirements are atomic, no compound statements |
| 1 | INVEST + IEEE 830 | Independent, Negotiable, Valuable, Estimable, Small, Testable. Unambiguous, Complete, Consistent. |
| 2 | Completeness | All entities exist, all flows have happy + error paths, all NFRs are measurable |
| 2.1 | Conflict Resolution | No contradictions between requirements |
| 3 | What / Where / Why | Every requirement answers what it does, where it lives, why it's needed |

---

## 16 Agents

Agents are **functional, not persona-based**. They are defined by what they do, not who they pretend to be — eliminating 15-30% persona token overhead.

Each agent supports **dual-mode operation**:
- **Autonomous** (Level 0-1): Takes input artifact, produces output without asking
- **Interactive** (Level 2+): Asks questions, collaborates with the user

| # | Agent | Phase | Scope |
|---|-------|-------|-------|
| 1 | Analyst | Discover | `_praxis-output/discovery/` |
| 2 | Product Manager | Plan | `_praxis-output/planning/` |
| 3 | Validator | Validate | `_praxis-output/planning/` (annotates) |
| 4 | Architect | Architect | `_praxis-output/architecture/` |
| 5 | UX Designer | Design | `_praxis-output/design/` |
| 6 | Scrum Master | Stories | `_praxis-output/stories/` |
| 7 | Backend Developer | Build | `backend/**`, `app/**` |
| 8 | Frontend Developer | Build | `frontend/**`, `src/**` |
| 9 | Test Engineer | Test | `**/tests/**`, `**/__tests__/**` |
| 10 | Security Reviewer | Review | `_praxis-output/reviews/` |
| 11 | Code Reviewer | Build, Review | `_praxis-output/reviews/` | 9-dimensional review: Clean Code + SOLID + Architecture + Complexity + Pre-Commit + Efficiency + **Refactoring** + **Observability** + **Canvas-Code Sync (SPDD)** |
| 12 | Accessibility Checker | Review | `_praxis-output/reviews/` |
| 13 | Documentation Reviewer | Build, Review | `_praxis-output/reviews/` |
| 14 | **Process Analyst** | Retro | `_praxis-output/retro/` (retrospective + course-correction + canvas-churn) |
| 15 | Builder | Meta | `_praxis/` (extends core, including `orchestration-rules.md`) |
| 16 | Project Setup | Init | `.gemini/context/`, `_praxis-output/` |

> **No orchestrator agent.** Routing is owned by the State Engine — see "Orchestration as Code" below.

---

## 41 Commands — Hierarchical Namespace

Commands map directly to phases using a `/phase:workflow` pattern:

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

---

## Scale Adaptation — 5 Levels

Not every project needs all 10 phases. The level determines which phases run:

| Level | Scope | Stories | Phases Used | Entry Command |
|-------|-------|---------|-------------|---------------|
| **0** Micro | 1 file | Bug fix, hotfix | Plan + Build + Test | `/build:quick {desc}` |
| **1** Small | ≤3 files | Single feature | Plan + Build + Test + Review | `/build:spec {desc}` |
| **2** Medium | ≤10 files | Feature set | Plan → Validate → Architect → Stories → Build → Test → Review | `/plan:brief` |
| **3** Large | ≤40 files | System increment | All 10 phases | `/discover:research` |
| **4** Enterprise | >40 files | Full product | All 10 phases + sprint planning + perf testing | `/plan:prfaq` |

Use `/task:classify {description}` to determine the right level and entry command before starting work. The `/status` command auto-detects the project level based on which commands have been used.

---

## Artifact Chain — Efficient Context Loading

Each phase reads **only its predecessor's output** — not the full project history. This keeps context efficient regardless of project size.

```
DISCOVER → research-brief.md
PLAN     → PRD.md (reads research-brief)
VALIDATE → Annotated PRD (reads PRD)
ARCHITECT→ architecture.md (reads validated PRD)
STORIES  → epics/ + sprint-plan.yaml (reads PRD + architecture)
BUILD    → source code (reads story + architecture + JIT rules)
TEST     → test files (reads source + story)
REVIEW   → review reports (reads source + tests + checklists)
RETRO    → retrospective (reads reviews + sprint status)
```

**Maximum context per phase: ~500 lines** — a 50%+ reduction over flat-loading approaches.

> **Green by Design:** This artifact chain design prevents computational waste *structurally*. By limiting each phase's input to its predecessor's output only, we eliminate redundant context loading, duplicate processing, and unnecessary data transfer across the pipeline. This 500-line limit per phase is enforced in code generation (batch limits in `config.yaml`) and in tests (coverage via ISTQB technique selection). See `_praxis/guidelines/principles.md` § 8.4 for the full Green Software / Green by Design principle.

---

## Architecture Knowledge Base — JIT-Loaded Reference System

Agents need domain knowledge to make correct architecture decisions without hallucinating patterns or inventing trade-offs. PRAXIS solves this with a **router + tiered catalog** system:

```
┌──────────────────────────────────────────────────────────┐
│  ALWAYS LOADED (~250 lines)                              │
│  knowledge-base.md — router with decision trees,         │
│  pattern index, and role→file mapping                    │
├──────────────────────────────────────────────────────────┤
│  JIT-LOADED (on demand, per decision point)              │
│  principles.md            — SOLID, DRY, KISS expanded    │
│  arch-styles-backend.md   — 16 backend architecture      │
│  arch-styles-frontend.md  — 9 frontend architecture      │
│  design-patterns.md       — GoF + DDD + architectural    │
│  integration-patterns.md  — API Gateway, BFF, Messaging  │
│  agentic-architecture.md  — Agent patterns, MCP, A2A     │
│  refactoring-guidelines.md— Code smells & techniques     │
│  observability-guidelines.md— Metrics, logs, traces      │
└──────────────────────────────────────────────────────────┘
```

**How it works:** The router file is always loaded by build and review agents. When an agent encounters an architecture decision (e.g., "which pattern for this service?"), it follows `@` references in the router to load only the relevant catalog section. No file exceeds ~1,200 lines. Total knowledge base: ~5,800 lines across 9 files.

This is a **file-based RAG without RAG infrastructure** — the framework stays tool-independent while significantly reducing the hallucinated patterns and trade-offs that plague ungrounded AI agents.

---

## Security Architecture — 4-Domain + 4-Layer

### Four Security Domains

| Domain | Coverage |
|--------|----------|
| **Application Security** | OWASP Top 10 Web 2021 (A01-A10) |
| **AI/LLM Security** | OWASP Top 10 LLM:2025 (LLM01-10) |
| **Agentic Security** | OWASP Top 10 Agentic Applications:2026 (ASI01-10) |
| **AI Governance** | NIST AI RMF 100-1 / 600-1 + DORA 2025 AI Capabilities |

### Four Enforcement Layers

| Layer | Mechanism | Bypass Risk |
|-------|-----------|-------------|
| **Behavioral** | Markdown rules in GEMINI.md, agent docs | Medium |
| **Programmatic** | `settings.json` — approval modes, tool allowlists, YOLO disabled | Low |
| **Infrastructure** | Docker/Seatbelt sandboxing, folder trust | Very Low |
| **Phase-Contextual** | Tool access and approval modes change per development phase | Very Low |

---

## DORA 2025 AI Capabilities

PRAXIS aligns with all 7 DORA 2025 AI capabilities:

| # | Capability | Score | Implementation |
|---|-----------|-------|---------------|
| 1 | Clear AI Stance | 9/10 | `ai-governance-stance.md` + machine-enforced profiles |
| 2 | Small Batches | 9/10 | Per-phase artifacts + batch limits + scale adaptation |
| 3 | Healthy Data | 9/10 | SessionStart hook + MCP + artifact chain |
| 4 | User-Centric | 9/10 | INVEST validation + WCAG + user acceptance criteria |
| 5 | AI-Accessible Data | 9/10 | GEMINI.md hierarchy + @import + JIT + MCP |
| 6 | Quality Platforms | 9/10 | 41 commands + 10 gates + State Engine + canvas-audit hooks + Builder + pre-commit |
| 7 | Version Control | 9/10 | Checkpoint-as-gate + commit-per-layer + audit hooks |

---

## ISTQB Test Design Techniques

Test generation follows ISTQB Foundation Level + Advanced Test Analyst guidelines. Each test suite must apply formal test design techniques selected by risk level:

| Risk Level | Techniques Required |
|------------|---------------------|
| **High** | Equivalence Partitioning + BVA + Decision Table + Branch coverage ≥90% |
| **Medium** | Equivalence Partitioning + BVA + Statement coverage ≥80% |
| **Low** | Equivalence Partitioning + Statement coverage ≥70% |

Additional techniques applied contextually:
- **State Transition Testing**: Entities with lifecycle states (orders, sessions, subscriptions)
- **Pairwise Testing**: Features with >3 input combinations
- **Use Case Testing**: Complex user flows mapped from acceptance criteria
- **Error Guessing**: Complement formal tests with known failure patterns

See `_praxis/guidelines/qa-guidelines.md` for the full ISTQB technique reference.

---

## Pre-Commit Quality Gates

Every commit passes automated quality checks enforced via pre-commit hooks:

| Check | Purpose | Blocks |
|-------|---------|--------|
| **Formatting** | Consistent code style (Black+isort / Prettier) | Commit |
| **Linting** | Static analysis (Ruff / ESLint) | Commit (errors) |
| **Type Checking** | Type safety (MyPy / tsc strict) | Commit |
| **Complexity** | Cyclomatic complexity ≤10 (Radon / ESLint) | Commit |
| **Coverage** | Test adequacy ≥80% lines (pytest-cov / c8) | Merge |

Tool recommendations cover Python, TypeScript, JavaScript, Go, Rust, and Java ecosystems. See `_praxis/guidelines/dev-guidelines.md` for the full matrix.

---

## REASONS Canvas (formerly AI Implementation Specs)

Stories produce a **REASONS Canvas** — the binding implementation specification that prevents hallucination by structuring intent before code. The canvas has seven sections:

- **R — Requirements**: problem statement, AC (Given-When-Then), DoD with testable scenarios
- **E — Entities**: domain entities, fields, types, constraints, invariants
- **A — Approach**: strategic direction + JIT-linked patterns from the knowledge base
- **S — Structure**: file map + dependencies + blast radius (every file Operations write to)
- **O — Operations**: method-level signatures + step-by-step bodies + API contracts
- **N — Norms**: JIT-linked standards from project guidelines (parameterized queries, structured logging, etc.)
- **Safeguards**: forbidden libraries/patterns, hard limits, edge cases with error codes

### Hybrid Template Strategy (tier-gated)

| Tier | Canvas location | Template |
|---|---|---|
| L0 / L1 | Slim REASONS embedded in `.gemini/specs/SPEC-{NNN}.md` | `_praxis/templates/story-lite.md` |
| L2 | Full REASONS embedded in `STORY-{NNN}.md` | `_praxis/templates/story.md` (frontmatter `canvas_mode: embedded`) |
| L3 / L4 | Standalone canvas at `_praxis-output/stories/epics/{epic}/canvases/STORY-{NNN}-canvas.md` | `_praxis/templates/reasons-canvas.md`; the story file is a thin wrapper (`canvas_mode: linked`) |

The L3/L4 split honors SPDD's principle: **prompts are version-controlled artifacts that travel with code**. At scale, canvas updates produce isolated git diffs instead of polluting story-file blame history.

---

## Sustainability & Efficiency Standards — Green by Design

PRAXIS embeds sustainability as a **mandatory quality dimension**, not an optional nicety. Computational waste is prevented at design time through structural enforcement:

### Built-In Green Mechanisms

| Mechanism | Prevents | Enforced In |
|-----------|----------|-------------|
| **Batch limits (≤500 lines)** | Runaway code generation cycles | `config.yaml`, Code Reviewer, Builder |
| **JIT knowledge loading** | Loading entire KB when only one section is needed | Knowledge Base router, per-phase context |
| **Artifact chain** | Redundant context loading across phases | Phase workflow definitions |
| **Phase skipping** | Unnecessary phases for small tasks | Level 0 skips 7/10 phases |
| **Cyclomatic complexity ≤10** | Wasteful branching and control flow | Pre-commit gates, Code Reviewer |
| **Event-driven preference** | Polling loops consuming resources | Architecture styles, design patterns |
| **Caching patterns** | Redundant computation and data fetching | Design patterns, Code Reviewer |
| **Async processing** | Blocking callers when background work suffices | Code Reviewer, dev guidelines |

### Green Code Review Dimension

The Code Reviewer agent's **Efficiency & Resource dimension** (one of 8 review dimensions, active in Phase 7/9) audits for efficiency:

| Check | Red Flag | Fix |
|-------|----------|-----|
| **Unbounded queries** | `SELECT *` without `LIMIT` or pagination | Add pagination or `LIMIT {reasonable-count}` |
| **Missing caches** | Repeated identical reads | Define caching strategy (in-memory, CDN, HTTP headers) |
| **Polling vs events** | `while True: poll_api()` loops | Switch to webhooks, Server-Sent Events, or pub/sub |
| **Algorithm complexity** | O(n²+) on user-scaled data | Use indexed lookups, parallel processing, or accept trade-off with doc |
| **Async omission** | Blocking I/O when background work is acceptable | Move work to async queue / background job |
| **Idle resources** | Connections, threads, or containers kept alive | Release when complete; only allocate on demand |

### Tiered Enforcement

Efficiency findings follow the project maturity setting in `config.yaml`:

```yaml
# Green by Design — sustainability enforcement mode
# enforce: Findings are High severity (blocking) — for greenfield / early projects
# advise:  Findings are Medium severity (advisory) — for mature / brownfield projects
green_enforcement: enforce  # or: advise
```

### Definition of Done — Green Criteria

| Level | Efficiency Requirement |
|-------|------------------------|
| L0 (Micro) | No unbounded queries — all data access uses `LIMIT` or pagination. **Full project test suite passes.** |
| L1 (Small) | + Efficient patterns used (no polling where events exist; caching if repeated). **Full project test suite passes.** |
| L2+ (Full) | + 6 DoD criteria: pagination, caching strategy, no polling, no O(n²+), async preference, no idle resources. **Full project test suite passes.** |

---

## Refactoring — Guided Code Health

PRAXIS integrates refactoring as a core capability following the **Refactoring Guru** methodology. Refactoring is advisory by default (`refactoring_mode: advise`) — the framework detects code smells and maps them to proven techniques, but the decision to refactor is always user-driven.

### Philosophy

Green by Design prevents waste in **new code**. Refactoring cures waste in **existing code**. Together they form the code-health lifecycle: prevention → detection → cure.

### Code Smell Detection

The Code Reviewer's **Refactoring dimension** (one of 8 review dimensions) scans for smells across 5 categories:

| Category | Smells Detected |
|----------|----------------|
| **Bloaters** | Long Method, Large Class, Long Parameter List, Primitive Obsession |
| **OO Abusers** | Switch Statements, Parallel Inheritance |
| **Change Preventers** | Divergent Change, Shotgun Surgery |
| **Dispensables** | Dead Code, Duplicate Code, Speculative Generality |
| **Couplers** | Feature Envy, Inappropriate Intimacy |

### Refactoring Techniques

Each smell maps to proven techniques from the Refactoring Guru catalog:

| Technique Group | Techniques |
|----------------|------------|
| **Composing Methods** | Extract Method, Inline Method, Replace Temp with Query |
| **Moving Features** | Move Method, Extract Class, Hide Delegate |
| **Simplifying Conditionals** | Decompose Conditional, Replace Conditional with Polymorphism, Consolidate |
| **Simplifying Method Calls** | Rename Method, Introduce Parameter Object, Replace Parameter with Method Call |
| **Dealing with Generalization** | Pull Up Field, Extract Subclass, Replace Inheritance with Delegation |

### Skill Commands

```
/refactor:analyze {scope}   → Detect smells, map techniques, assess blast radius
/refactor:plan {scope}      → Generate ordered refactoring plan with safety steps
```

### Tiered Enforcement

```yaml
# Refactoring — code smell detection and technique recommendations
# advise:  Findings are Medium severity (advisory) — default, user-driven
# enforce: Findings are High severity (blocking) — for strict code-health policies
refactoring_mode: advise  # or: enforce
```

See `_praxis/guidelines/refactoring-guidelines.md` for the full smell catalog, technique reference, and safety checklist.

---

## Observability — Three-Pillar Telemetry

PRAXIS integrates observability as a core quality dimension covering **metrics, logs, and traces** across three focus areas: backend, frontend, and agentic systems. Observability is advisory by default (`observability_enforcement: advise`) but enforces when projects already have telemetry infrastructure.

### Three Pillars

| Pillar | What It Answers | Key Patterns |
|--------|----------------|--------------|
| **Metrics** | "Is the system healthy?" | RED method (Rate, Errors, Duration), Core Web Vitals, agentic cost/latency/quality |
| **Logs** | "What happened?" | Structured JSON, leveled output, correlation IDs, no PII |
| **Traces** | "Where did time go?" | Distributed spans, W3C traceparent propagation, sampling strategies |

### Three Focus Areas

| Focus | Metrics Pattern | Key Concerns |
|-------|----------------|--------------|
| **Backend** | RED (Rate, Errors, Duration) | Service boundaries, database queries, external calls |
| **Frontend** | Core Web Vitals (LCP, FID, CLS) | User experience, resource loading, interaction latency |
| **Agentic** | Cost, Latency, Quality | Token usage, tool call success/failure, hallucination rate |

### Code Review Dimension

The Code Reviewer's **Observability Posture dimension** (one of 8 review dimensions) checks:

| Check | Severity |
|-------|----------|
| Structured logging (JSON format) | Per enforcement mode |
| Log levels used correctly | Per enforcement mode |
| No PII in log output | **ALWAYS High** |
| Correlation IDs in distributed calls | Per enforcement mode |
| Metrics at service boundaries | Per enforcement mode |
| Trace context propagation | Per enforcement mode |

### Skill Command

```
/review:observability {scope}   → Evaluate telemetry coverage across all three pillars
```

### Tiered Enforcement

```yaml
# Observability — telemetry coverage and quality
# enforce: Findings are High severity (blocking) — for projects with existing telemetry
# advise:  Findings are Medium severity (advisory) — default for brownfield projects
# off:     Skip observability checks — for prototypes and spikes
observability_enforcement: advise  # or: enforce | off
```

See `_praxis/guidelines/observability-guidelines.md` for the full three-pillar reference, OpenTelemetry patterns, and implementation decision guide.

---

## Documentation Standards

PRAXIS enforces documentation quality through the Documentation Reviewer agent (`/review:docs`):

| Area | Standard | Check |
|------|----------|-------|
| **Python docstrings** | Google-style (Args, Returns, Raises) | All public functions |
| **TypeScript docs** | TSDoc (@param, @returns, @throws) | All exported functions |
| **API documentation** | OpenAPI / Swagger | All REST endpoints |
| **Service contracts** | Typed interfaces + DTOs | All inter-service methods |
| **Project docs** | README + .env.example | Setup steps current |
| **Efficiency standards** | Green code review findings in PR template (linked) | Dev guidelines + code-reviewer.md |

---

## Directory Structure

```
project-root/
├── GEMINI.md                          ← Root context (~60 lines, always loaded)
├── AGENTS.md                          ← Jules compatibility (~25 lines)
│
├── _praxis/                           ← Methodology engine
│   ├── agents/                        ← 16 agent definitions
│   ├── workflows/                     ← Workflow definitions (by phase)
│   ├── templates/                     ← Document templates (story.md, story-lite.md, ...)
│   ├── governance/                    ← Golden rules, DORA, DoR/DoD
│   ├── guidelines/                    ← Standards, security (4 domains), architecture knowledge base
│   ├── helpers.md                     ← Token-optimized shared instructions
│   └── config.yaml                    ← Global configuration
│
├── _praxis-output/                    ← Generated artifacts (versioned)
│   ├── status.yaml                    ← Project state (phase, level, progress)
│   ├── project-context.md             ← Technical conventions
│   ├── audit/                         ← Session audit logs
│   ├── discovery/                     ← Phase 1 outputs
│   ├── planning/                      ← Phase 2-3 outputs
│   ├── architecture/                  ← Phase 4 outputs (+ adrs/)
│   ├── design/                        ← Phase 5 outputs
│   ├── stories/                       ← Phase 6 outputs (epics/)
│   ├── reviews/                       ← Phase 9 outputs
│   └── retro/                         ← Phase 10 outputs
│
├── .gemini/                           ← Gemini CLI integration
│   ├── settings.json                  ← Machine-enforced governance
│   ├── context/                       ← Project knowledge templates
│   ├── commands/                      ← 38 TOML custom commands (by phase)
│   ├── scripts/                       ← Hook scripts (Python)
│   └── specs/                         ← Lightweight specs (Level 0-1)
│
├── .agents/                           ← Antigravity IDE integration
│   ├── rules/                         ← Always-on behavioral rules
│   ├── workflows/                     ← 8 Markdown slash commands
│   ├── skills/                        ← 5 auto-discovered agent skills
│   └── README.md                      ← Antigravity setup guide
│
├── JULES.md                           ← Jules prompt templates & setup guide
├── backend/GEMINI.md                  ← JIT backend rules
├── frontend/GEMINI.md                 ← JIT frontend rules
└── tests/GEMINI.md                    ← JIT test rules
```

### Separation of Concerns

| Directory | Purpose | Modified by |
|-----------|---------|-------------|
| `_praxis/` | **How** work is done — methodology, governance, guidelines | Framework maintainers / Builder |
| `_praxis-output/` | **What** was produced — artifacts | AI agents during workflows |
| `.gemini/` | **Integration** with Gemini CLI — commands, settings, hooks | Project leads |
| `.agents/` | **Integration** with Antigravity IDE — rules, workflows, skills | Project leads |

---

## Prerequisites

| Requirement | Version | Purpose |
|-------------|---------|---------|
| **Gemini CLI** | Latest | Core runtime for PRAXIS commands, hooks, and governance |
| **Python** | ≥ 3.9 | Hook scripts (session-restore, security-scan, gate-checkpoint, audit-log) |
| **Git** | ≥ 2.30 | Version control, checkpointing, commit conventions |
| Docker *(optional)* | ≥ 20.x | Sandbox isolation (`tools.sandbox: "docker"` in settings.json) |
| Pre-commit *(optional)* | ≥ 3.x | Automated pre-commit quality gates |
| MCP Servers *(optional)* | — | External integrations (GitHub, Jira, SonarQube) — see `.gemini/mcp-config-guide.md` |

---

## Quick Start

### New Project

```bash
# 1. Copy the PRAXIS framework into your project root
cp -r PRAXIS_Framework/* my-project/

# 2. Start a Gemini CLI session
cd my-project
gemini --checkpointing

# 3. Run interactive project setup (fills context templates)
/project:setup

# 4. Verify configuration
/project:verify

# 5. Check status and get guidance
/status
/help

# 6. Begin development — use /task:classify to determine the right workflow:
#    /task:classify "fix typo in login page"        → Level 0 → /build:quick
#    /task:classify "add health check endpoint"      → Level 1 → /build:spec
#    /task:classify "implement user management"      → Level 2 → /plan:brief → pipeline
#    /task:classify "build authentication service"   → Level 3 → /discover:research → full pipeline
```

### Existing Project

```bash
# 1. Copy framework files into your project
cp -r PRAXIS_Framework/_praxis my-project/
cp -r PRAXIS_Framework/_praxis-output my-project/
cp -r PRAXIS_Framework/.gemini my-project/
cp -r PRAXIS_Framework/.agents my-project/          # Antigravity IDE support
cp PRAXIS_Framework/GEMINI.md PRAXIS_Framework/AGENTS.md my-project/
cp PRAXIS_Framework/JULES.md my-project/             # Jules guide (optional)

# 2. Start Gemini CLI and run interactive setup
gemini --checkpointing
/project:setup
/project:verify

# 3. Check status — it detects existing code and recommends next steps
/status
```

---

## Extensibility — Builder System

Create custom agents, workflows, and templates without modifying core files:

```
/builder:create-agent     → Interactive agent creation → _praxis/agents/{name}.md
/builder:create-workflow   → Interactive workflow creation → _praxis/workflows/{phase}/{name}.md
/builder:create-template   → Interactive template creation → _praxis/templates/{name}.md
```

Example: creating a database migration reviewer:

```
User: /builder:create-agent
PRAXIS: What should this agent do?
User: Review database migrations for safety — check for data loss,
      long-running locks, backwards compatibility.

→ Generates: _praxis/agents/migration-reviewer.md
→ Generates: .gemini/commands/review/migration.toml
```

---

## Multi-Surface Strategy

PRAXIS works across the Google AI ecosystem:

| Tool | Context Entry | Enforcement Layers | Best For |
|------|--------------|-------------------|---------|
| **Gemini CLI** | GEMINI.md + settings.json | All 4 layers | Full workflow execution — planning, governance, review |
| **Antigravity IDE** | .agents/ (rules + skills + workflows) | Layers 1-4 | IDE-native agentic development with full enforcement |
| **Code Assist** | GEMINI.md + settings.json | Layers 1-3 | Inline completion, quick chat, code suggestions |
| **Jules** | AGENTS.md + JULES.md | Layer 1 + Scheduled Tasks | Async story implementation, automated maintenance |

### Antigravity Enforcement Details

| PRAXIS Layer | Antigravity Mechanism |
|---|---|
| Layer 1: Methodology | `.agents/rules/` (Always On), `.agents/workflows/`, `.agents/skills/` |
| Layer 2: Governance | Skills with DoR/DoD, DORA alignment, `@_praxis/governance/` references |
| Layer 3: Infrastructure | Seatbelt/nsjail sandboxing, Strict Mode, terminal allow/deny lists |
| Layer 4: Phase-Contextual | Workflows with phase-specific Review Policy guidance |

### Recommended Handoff Pattern

```
1. Gemini CLI / Antigravity → Planning phases (full governance, interactive)
2. Jules                    → Implement stories asynchronously (bounded by AGENTS.md)
3. Code Assist              → Fix inline issues, refactor, auto-complete
4. Gemini CLI / Antigravity → Testing, review, retrospective (quality gates)
```

See `JULES.md` for detailed Jules prompt templates and scheduled task configuration.
See `.agents/README.md` for Antigravity setup and workflow reference.

---

## Orchestration as Code

Routing is owned by the **State Engine** — defined in [`_praxis/governance/orchestration-rules.md`](_praxis/governance/orchestration-rules.md) — not by any agent persona. The engine matches `(current.phase, gate verdict, project.level)` to a single row in §2 Phase Transition Table and emits the next command. Reason codes (§3) are stable strings used by the gate-verdict scripts. SYNC routing (§4) handles canvas/code synchronization automatically.

**No orchestrator agent exists.** Phase 10 (Retro) is owned by the Process Analyst, whose only role is to analyze sprint outcomes — never to route. Custom routing extensions edit `orchestration-rules.md`; introducing a new "orchestrator", "coordinator", or "router" agent is forbidden by the Builder.

`/status` and `/praxis:next` apply the routing table by deterministic lookup. Hooks invoke `gate-verdict.{sh,ps1}` after gate-bearing workflows to write verdicts to `_praxis-output/status.yaml`; the engine reads that on the next routing query. Zero LLM tokens are spent deciding "what comes next".

See `docs/praxis_core_doc.md` §3.11 for the full rulebook reference.

---

## Structured-Prompt Driven Development (SPDD)

Stories produce a **REASONS Canvas** — the binding implementation specification (see "REASONS Canvas" section above). Adoption is tier-gated: L0/L1 keep slim canvases inline in specs; L2 has the full canvas embedded in the story file; L3/L4 keeps the canvas as a standalone, separately-versioned artifact (linked from a thin story wrapper). This honors SPDD's principle of prompts as version-controlled artifacts that travel with code.

**Sync-not-Handoff (Rule SYNC-1)** — the highest-leverage rule. When Gate 7/8 fails because of a missing edge case, missing Operation, or Safeguard violation, the State Engine routes to `/spdd:prompt-update`. The Scrum Master updates the canvas; HITL re-approves; code is regenerated. **In-place edge-case patches in source code are forbidden** — they are 5–10× more token-expensive than regenerating from a corrected canvas, and they decouple code from spec.

**Sync-back (Rule SYNC-2)** — non-behavioral refactors (renames, extracted methods, magic-number-to-constant) mirror to canvas §S only via `/spdd:sync`. Behavioral changes are NEVER allowed through SYNC-2; they require SYNC-1.

**HA Skills as Gate 6 criteria**:
- **HA-1 Abstraction First**: §E and §S complete before §O references them
- **HA-2 Intent Alignment**: HITL approval signature on the canvas is binding
- **HA-3 Iterative Review**: Operations are method-level (callable signatures + step-by-step bodies)

See `docs/praxis_core_doc.md` §3.12 for the full SPDD reference, including the 6-step workflow → 10-phase mapping.

---

## Canvas Audit & Churn Metrics

Canvas events (created / updated / synced) are tracked as **first-class audit entries** in `_praxis-output/audit/session-{date}.yaml` under a `canvas_events:` block. The hook script `.gemini/scripts/audit-canvas.{sh,ps1}` writes them — pure shell + sha256 hashing, zero LLM cost.

The **Process Analyst** (Phase 10 owner) consumes these events to compute canvas-churn metrics and produces three retro outputs:

| Output | Audience |
|---|---|
| `_praxis-output/retro/retro-sprint-{N}.md` | Team — what went well/badly + action items |
| `_praxis-output/retro/course-correction-{N}.md` | Sprint plan adjustments with quantitative justification |
| `_praxis-output/retro/canvas-churn-{N}.md` | Engineering leads — abstraction-quality trends, high-churn stories, "Patterns to Surface" section consumed JIT by next sprint's `/stories:breakdown` |

Per-sprint signals: `mean_canvas_updates_per_story`, `high_churn_stories`, `safeguards_late_addition_rate`, `sync_1_to_sync_2_ratio`. Thresholds in `_praxis/config.yaml.canvas_health`. The "Patterns to Surface" section closes the SPDD "iterative review across iterations" loop without re-loading full canvas history.

See `docs/praxis_core_doc.md` §3.13 for the audit event schema and a sample churn report.

---

## Templates Reference

| Template | Tier | Used by |
|---|---|---|
| [`_praxis/templates/story-lite.md`](_praxis/templates/story-lite.md) | L0 / L1 | `/build:quick`, `/build:spec` (slim REASONS embedded) |
| [`_praxis/templates/story.md`](_praxis/templates/story.md) | L2 / L3 / L4 | `/stories:breakdown` (mode-aware: embedded at L2, wrapper at L3/L4) |
| [`_praxis/templates/reasons-canvas.md`](_praxis/templates/reasons-canvas.md) | L3 / L4 | `/stories:breakdown` (standalone canvas, linked from wrapper) |

---

## Acknowledgments

PRAXIS draws significant inspiration from the **BMAD Method** (Breakthrough Method for Agile AI-Driven Development) by [BMad Code Organization](https://bmad-method.org). The following concepts were directly inspired by BMAD and adapted for the Gemini ecosystem:

- **Full lifecycle coverage** — BMAD pioneered the idea of covering the entire product lifecycle (brainstorm → deployment) within an AI-driven framework, rather than just spec-to-implementation
- **Scale adaptation** — BMAD's 5 project levels (Level 0-4) with right-sized methodology directly influenced PRAXIS's scale adaptation system
- **Builder module** — BMAD's `/create-agent`, `/create-workflow`, `/create-template` extensibility pattern was adopted in PRAXIS's Builder system
- **Helper pattern** — BMAD's token-optimized `helpers.md` referenced by all agents was the basis for PRAXIS's shared helpers approach
- **Functional agent design** — BMAD's principle of defining agents by function (not persona) to save 15-30% context overhead
- **Status tracking** — BMAD's YAML-based persistent state tracking across sessions
- **Intelligent help** — BMAD's `bmad-help` system that inspects project state and recommends next steps inspired PRAXIS's `/status` command

PRAXIS extends these concepts with Gemini-native enforcement (4-layer model), phase-contextual governance, artifact chain context loading, checkpoint-as-gate protocol, 4-domain security architecture (OWASP Web + OWASP LLM + OWASP Agentic + NIST AI RMF), and a JIT-loaded architecture knowledge base — none of which exist in BMAD.

BMAD Method is MIT licensed. BMAD and BMAD-METHOD are trademarks of BMad Code, LLC.

---

## Disclaimer

**This framework is provided "as is", without warranty of any kind.** See the [Apache 2.0 License](LICENSE) for the full legal text.

By using PRAXIS, you acknowledge and agree to the following:

### No Warranty or Guarantee

PRAXIS is an open-source methodology framework. It does not guarantee bug-free code, secure systems, production readiness, regulatory compliance, or any specific outcome. All quality gates, security controls, and governance mechanisms are **best-effort structural aids** — not certifications or guarantees.

### AI Output Responsibility

PRAXIS governs AI agent behavior through structured prompts, workflows, and enforcement layers. However, **AI-generated outputs — including code, architecture decisions, security assessments, and test suites — may contain errors, vulnerabilities, or omissions.** The human operator is solely responsible for reviewing, validating, and approving all AI-generated artifacts before use in any environment.

### Not Professional Advice

Nothing in this framework constitutes legal, security, compliance, or professional advice. PRAXIS references standards (OWASP, NIST AI RMF, DORA, ISTQB, WCAG, GDPR) for structural alignment — **this does not imply certification, endorsement, or compliance with those standards.** Consult qualified professionals for security audits, legal compliance, and regulatory requirements.

### Self-Assessed Scores

All alignment scores (e.g., DORA capability scores) are self-assessed by the framework authors based on structural analysis. They have not been independently audited or verified by the referenced organizations.

### Limitation of Liability

In no event shall the authors or copyright holders be liable for any claim, damages, or other liability arising from the use of this framework, including but not limited to losses caused by AI-generated code, autonomous agent actions, security vulnerabilities, or production incidents. **The human operator assumes full responsibility for all decisions made using PRAXIS-governed workflows.**

### Safe by Design — Shared Responsibility

PRAXIS implements structural safety mechanisms (HITL confirmation, spec traceability, blast radius analysis, test anti-regression) to reduce the risk of autonomous AI agent actions. These mechanisms **reduce risk but do not eliminate it.** The human operator must:

- Review and confirm every plan before implementation
- Validate all generated code before committing or deploying
- Maintain ownership of the repository and deployment pipeline
- Exercise independent judgment on all AI recommendations

### Trademarks

PRAXIS is not affiliated with, endorsed by, or sponsored by Google, OWASP Foundation, NIST, DORA (DevOps Research and Assessment), ISTQB, W3C, or any other referenced organization. All trademarks belong to their respective owners.
