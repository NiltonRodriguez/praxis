# PRAXIS — Production-Ready AI eXtensible Intelligence System

> A complete AI-driven software development framework built natively for the Google Gemini ecosystem.

![Version](https://img.shields.io/badge/Version-1.0-green.svg)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-yellow.svg)](https://opensource.org/license/apache-2.0)
[![Gemini](https://img.shields.io/badge/Google-Gemini-purple.svg)](https://gemini.google.com/)
[![Language](https://img.shields.io/badge/Language-Python-blue.svg)](https://www.python.org/)
[![Language](https://img.shields.io/badge/Language-Markdown-blue.svg)](https://en.wikipedia.org/wiki/Markdown)
[![Language](https://img.shields.io/badge/Language-TOML-blue.svg)](https://toml.io/)

**Version**: 1.0  
**License**: MIT  
**Design principle**: Every capability must be enforceable, not just advisable.

---

## What Is PRAXIS?

PRAXIS orchestrates the full product lifecycle — from ideation through deployment — using AI agents governed by structured security and governance controls.

Unlike frameworks adapted for Gemini after the fact, PRAXIS was designed from the ground up to leverage Gemini CLI's native features as first-class primitives:

- **Custom commands** (TOML) — 38 slash commands organized by development phase
- **Hooks** — automated security scanning, audit logging, and state restoration
- **Sandboxing** — Docker/Seatbelt infrastructure isolation
- **settings.json** — machine-enforced governance (approval modes, tool allowlists)
- **Hierarchical context** — `GEMINI.md` with `@import` modular loading
- **Checkpointing** — automatic rollback points at every quality gate
- **Plan mode** — spec-first workflow with model routing
- **MCP integration** — live data from external systems (Jira, Sonar, GitHub)
- **ISTQB test design** — formal test techniques (EP, BVA, Decision Tables, State Transition)
- **Pre-commit quality gates** — formatting, linting, type checking, complexity, coverage
- **AI Implementation Specs** — detailed technical specs in stories to prevent agent hallucination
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
│  10 phases, 16 agents, 38 commands, artifact chain,  │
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
| 6 | **Stories** | Break into implementable stories | Scrum Master | `/stories:breakdown`, `/stories:sprint` | All requirements traced, AI Implementation Specs complete |
| 7 | **Build** | Implement production code | Backend/Frontend Dev | `/build:story`, `/build:quick`, `/build:spec` | Code compiles, pre-commit passes (format+lint+type+complexity), **full project test suite passes**, ≤500 lines |
| 8 | **Test** | Generate and execute tests | Test Engineer | `/test:generate`, `/test:gherkin` | **Full project test suite passes**, coverage ≥80%/70%, ISTQB techniques applied |
| 9 | **Review** | Final quality & security gate | Security/Accessibility/Docs | `/review:security`, `/review:accessibility`, `/review:docs` | No Critical/High findings, docs complete, **efficiency review passed** |
| 10 | **Retro** | Capture learnings | Orchestrator | `/retro:run` | Retrospective created, actions assigned |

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
| 11 | Code Reviewer | Build, Review | `_praxis-output/reviews/` | 8-dimensional review: Clean Code + SOLID + Architecture + Complexity + Efficiency + Pre-Commit + **Refactoring** + **Observability** |
| 12 | Accessibility Checker | Review | `_praxis-output/reviews/` |
| 13 | Documentation Reviewer | Build, Review | `_praxis-output/reviews/` |
| 14 | Orchestrator | All | All `_praxis-output/` |
| 15 | Builder | Meta | `_praxis/` (extends core) |
| 16 | Project Setup | Init | `.gemini/context/`, `_praxis-output/` |

---

## 38 Commands — Hierarchical Namespace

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
/status                  /help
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
| 6 | Quality Platforms | 9/10 | 38 commands + 10 gates + hooks + Builder + pre-commit |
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

## AI Implementation Specs

Stories include a detailed **AI Implementation Spec** section designed to prevent agent hallucination during the Build phase. Instead of vague user stories that leave technical details to imagination, each story specifies:

- **Data Model**: Exact entities, fields, types, and constraints
- **API Contracts**: Method, path, request/response JSON schemas, validation rules, error codes
- **Business Logic**: Pseudocode for the service layer (step-by-step)
- **UI Components**: Component names, props, state, and behavior
- **File Map**: Exact file paths per project architecture
- **Edge Cases**: Scenarios with expected HTTP status codes

This significantly reduces hallucinated field names, invented API paths, and inconsistent error handling — the agent implements what the spec describes rather than inventing details.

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
