> **Reference manual — Gemini CLI implementation (v1.1).**
> Retained in full for completeness. Google retired Gemini CLI for free/Pro/Ultra tiers on
> 2026-06-18; the parts of this document that describe TOML commands, `GEMINI.md` context
> loading and `.gemini/settings.json` hooks are superseded by
> [`../design/antigravity-migration.md`](../design/antigravity-migration.md).
>
> This document has **not** been rewritten. Self-assigned alignment scores were removed from it,
> but statements elsewhere in the text may still overstate what is wired up. Where it disagrees
> with [`../../README.md`](../../README.md), the README is current.

---

# PRAXIS Framework — Core Reference Manual

> **Version**: 1.1 | **Date**: May 2026
> **Type**: Model-Agnostic Instruction Manual
> **Companion**: See `praxis_gemini_doc.md` for Google Ecosystem implementation specifics.
>
> **v1.1 changes**: Functional **State Engine** replaces the orchestrator agent (deterministic routing via `_praxis/governance/orchestration-rules.md`). **REASONS Canvas** (R/E/A/S/O/N/Safeguards) replaces AI Implementation Specs as the binding implementation artifact. **Sync-not-Handoff** routing for canvas/code synchronization. **Process Analyst** owns Phase 10 with three retro outputs including a canvas-churn report. New sections: §3.11 (Orchestration as Code), §3.12 (SPDD), §3.13 (Canvas Audit & Churn Metrics).

---

## Table of Contents

- [1. Framework Overview](#1-framework-overview)
  - [1.1 What is PRAXIS](#11-what-is-praxis)
  - [1.2 Purpose & Philosophy](#12-purpose--philosophy)
  - [1.3 Key Features Summary](#13-key-features-summary)
  - [1.4 Framework Architecture Overview](#14-framework-architecture-overview)
  - [1.5 The 16 Agents](#15-the-16-agents)
  - [1.6 The 10-Phase Pipeline](#16-the-10-phase-pipeline)
  - [1.7 The 5-Level Scale Adaptation](#17-the-5-level-scale-adaptation)
  - [1.8 Artifact Chain & Context Flow](#18-artifact-chain--context-flow)
  - [1.9 Governance](#19-governance)
  - [1.10 Security Architecture](#110-security-architecture)
- [2. Tier-by-Tier Deep Dive](#2-tier-by-tier-deep-dive)
  - [2.0 Tier 0 — Micro](#20-tier-0--micro)
  - [2.1 Tier 1 — Small](#21-tier-1--small)
  - [2.2 Tier 2 — Medium](#22-tier-2--medium)
  - [2.3 Tier 3 — Large](#23-tier-3--large)
  - [2.4 Tier 4 — Enterprise](#24-tier-4--enterprise)
- [3. Cross-Cutting Concerns](#3-cross-cutting-concerns)
  - [3.1 Quality Gates Summary](#31-quality-gates-summary)
  - [3.2 Builder System](#32-builder-system)
  - [3.3 Knowledge Base Architecture](#33-knowledge-base-architecture)
  - [3.4 Pre-Commit Quality Gates](#34-pre-commit-quality-gates)
  - [3.5 REASONS Canvas (formerly AI Implementation Specs)](#35-reasons-canvas-formerly-ai-implementation-specs)
  - [3.6 Extending PRAXIS to Custom LLMs and Tools](#36-extending-praxis-to-custom-llms-and-tools)
  - [3.7 Green by Design](#37-green-by-design)
  - [3.8 Safe by Design](#38-safe-by-design)
  - [3.9 Refactoring — Guided Code Health](#39-refactoring--guided-code-health)
  - [3.10 Observability — Three-Pillar Telemetry](#310-observability--three-pillar-telemetry)
  - [3.11 Orchestration as Code (NEW v1.1)](#311-orchestration-as-code)
  - [3.12 Structured-Prompt Driven Development (SPDD) (NEW v1.1)](#312-structured-prompt-driven-development-spdd)
  - [3.13 Canvas Audit & Churn Metrics (NEW v1.1)](#313-canvas-audit--churn-metrics)
- [4. Quick Reference](#4-quick-reference)
  - [4.1 Command Reference](#41-command-reference)
  - [4.2 Agent Activation Matrix](#42-agent-activation-matrix)
  - [4.3 Artifact Output Map](#43-artifact-output-map)
  - [4.4 Governance Checklist](#44-governance-checklist)
- [Appendix](#appendix)
  - [A. Glossary](#a-glossary)
  - [B. Template Reference](#b-template-reference)
  - [C. Platform Adaptation Checklist](#c-platform-adaptation-checklist)

---

## 1. Framework Overview

### 1.1 What is PRAXIS

**PRAXIS** — from *prâxis* (πρᾶξις), action informed by reflection — is a spec-driven development framework for coding agents. It covers the product lifecycle from ideation through deployment using 16 functional agents, with governance and security controls applied per phase. The name is not an acronym.

PRAXIS is **not** a single tool, plugin, or library. It is:

- A **methodology** — A 10-phase software development pipeline with quality gates at every phase boundary
- A **governance system** — 4 layers of enforcement from behavioral rules to infrastructure sandboxing
- An **agent orchestration framework** — 16 functional AI agents, each with defined scope, inputs, outputs, and autonomy rules
- A **scale adaptation engine** — 5 levels (Tier 0–4) that automatically calibrate rigor from micro bug fixes to enterprise product development
- A **knowledge architecture** — JIT-loaded reference catalogs that prevent agent hallucination without overloading context

PRAXIS is **model-agnostic at its core**. The methodology, agents, governance, and artifact chain are independent of any specific LLM, IDE, or tool. The framework provides implementation bridges to specific platforms (e.g., Google Gemini ecosystem), but every capability is defined as an abstract contract first.

> **Design Principle**: *"Every capability must be enforceable, not just advisable."* — Every rule in PRAXIS has a corresponding enforcement mechanism.

---

### 1.2 Purpose & Philosophy

#### Why PRAXIS Exists

AI-assisted development without governance produces inconsistent, insecure, and untraceable output. Developers using AI coding assistants face a common pattern:

1. AI generates code that *looks* correct but violates architectural boundaries
2. Requirements are interpreted loosely, leading to hallucinated features
3. Security and accessibility are treated as afterthoughts
4. There is no audit trail of AI decisions
5. Scaling from a quick fix to a full product requires a complete methodology change

PRAXIS solves these by providing **a single, scalable framework** where:

- **Governance is built-in**, not bolted on — from the first hotfix to enterprise delivery
- **AI agents are functional, not persona-based** — defined by what they do, not who they pretend to be (saving 15–30% context overhead)
- **Every phase produces traceable artifacts** — each phase reads only its predecessor's output, maintaining an efficient artifact chain
- **Quality is enforced by gates**, not guidelines — failing a gate blocks progress with specific remediation guidance
- **The framework adapts to scope**, not the other way around — Tier 0 (micro) uses 3 phases, Tier 4 (enterprise) uses all 10

#### Core Beliefs

| Principle | Implementation |
|-----------|----------------|
| **Enforce, don't advise** | Quality gates block progress on failure; approval modes change per phase |
| **Scale proportionally** | 5 tiers with automatic phase skipping — no overhead for small tasks |
| **Trace everything** | Every artifact links to its source requirement; every decision is logged |
| **Prevent hallucination** | REASONS Canvas (R/E/A/S/O/N/Safeguards) provides exact entities, structure, method-level operations, norms, and safeguards — with HITL approval as the binding Gate 6 verdict |
| **Human oversight at critical points** | Planning, architecture, and review phases require human approval |
| **Context efficiency** | Each phase reads ≤500 lines; JIT loading prevents context overflow |
| **Tool independence** | Core methodology works with any LLM; platform bridges are separate |
| **Green by Design** | Sustainability is a built-in quality attribute — batch limits, JIT loading, artifact chains, and phase skipping eliminate computational waste structurally |
| **Safe by Design** | Every change at every tier has a plan step with HITL confirmation, blast radius analysis, spec traceability, and full test suite anti-regression — safety is structural, not optional |

---

### 1.3 Key Features Summary

| Feature | Description |
|---------|-------------|
| **10-Phase Pipeline** | Discover → Plan → Validate → Architect → Design → Stories → Build → Test → Review → Retro |
| **16 Specialized Agents** | Functional roles (Analyst, PM, Validator, Architect, UX Designer, Scrum Master, Backend Dev, Frontend Dev, Test Engineer, Security Reviewer, Code Reviewer, Accessibility Checker, Doc Reviewer, **Process Analyst**, Builder, Project Setup) — no Orchestrator persona; routing is owned by the State Engine |
| **State Engine (NEW v1.1)** | Deterministic table-lookup routing via `_praxis/governance/orchestration-rules.md` (§2 transition table, §3 verdict schema, §4 SYNC routing). Zero LLM tokens spent on "what comes next" |
| **5-Level Scale Adaptation** | Tier 0 (1 file, hotfix) to Tier 4 (>40 files, enterprise) with automatic phase skipping |
| **4-Layer Governance** | Methodology → Governance Overlay → Infrastructure Enforcement → Phase-Contextual Enforcement |
| **10 Quality Gates** | One per phase; checkpoint-as-gate pattern with rollback capability |
| **4-Domain Security** | OWASP Top 10 Web + OWASP LLM Top 10:2025 + OWASP Agentic Top 10:2026 + NIST AI RMF |
| **Artifact Chain** | Linear context flow — each phase reads only its predecessor's output (max 500 lines) |
| **JIT Knowledge Base** | Router + tiered catalog system — "file-based RAG without RAG infrastructure" |
| **REASONS Canvas (NEW v1.1)** | Stories produce a R/E/A/S/O/N/Safeguards canvas — binding implementation spec with HITL Gate 6 approval. Tier-gated rendering: slim embedded (L0/L1), full embedded (L2), standalone (L3/L4) |
| **Sync-not-Handoff (SPDD, NEW v1.1)** | Logic gaps route to `/spdd:prompt-update` (canvas update + regenerate); refactors route to `/spdd:sync` (mirror to canvas §S). In-place edge-case patches in source code are forbidden |
| **Canvas Audit & Churn Metrics (NEW v1.1)** | Canvas events (created/updated/synced) tracked as first-class audit entries; Process Analyst produces per-sprint canvas-churn report (`canvas-churn-{N}.md`) — abstraction-quality leading indicator |
| **Builder System** | Create custom agents, workflows, and templates without modifying core framework |
| **DORA 2025 Alignment** | Each of the 7 DORA AI capabilities mapped to a mechanism and a verifiable file. No score claimed — see `_praxis/governance/dora-alignment.md` |
| **ISTQB Test Design** | Equivalence Partitioning, BVA, Decision Tables, State Transition, Pairwise, Use Case testing |
| **Batch Limits** | Max 500 lines per invocation, ≤3 endpoints per story, ≤5 UI components per story |
| **Dual-Mode Agents** | Autonomous (Tier 0–1) or Interactive (Tier 2+) with per-agent overrides |
| **Green by Design** | Efficiency & sustainability enforced via code review, readiness checks, and DoD criteria — preventing computational waste at design time |
| **Safe by Design** | HITL plan confirmation, blast radius analysis, spec traceability, and full test suite anti-regression at every tier — safety is structural, not optional |
| **Refactoring** | Code smell detection + technique mapping following Refactoring Guru methodology — advisory by default, user-driven decisions |
| **Observability** | Three-pillar telemetry (metrics, logs, traces) across backend, frontend, and agentic systems — advisory by default, enforced when infrastructure exists |

---

### 1.4 Framework Architecture Overview

PRAXIS operates through a **4-layer governance architecture** where each layer provides a distinct type of enforcement:

#### Mermaid Diagram

```mermaid
graph TB
    subgraph L4["LAYER 4: Phase-Contextual Enforcement"]
        L4D["Approval mode, tool access, and context<br/>loading change dynamically per phase"]
    end
    subgraph L3["LAYER 3: Infrastructure Enforcement"]
        L3D["settings.json, hooks, sandboxing,<br/>checkpointing, secret redaction"]
    end
    subgraph L2["LAYER 2: Governance Overlay"]
        L2D["DORA 2025, Golden Rules, 4-domain security,<br/>DoR/DoD definitions"]
    end
    subgraph L1["LAYER 1: Methodology Engine"]
        L1D["10 phases, 16 agents, commands,<br/>artifact chain, scale adaptation, Builder"]
    end
    subgraph Bridge["BRIDGE: Root Context File"]
        BD["Wires all 4 layers into a single<br/>entry point for the AI model"]
    end

    L4 --> L3 --> L2 --> L1 --> Bridge

    style L4 fill:#ff6b6b,color:#fff
    style L3 fill:#ffa94d,color:#fff
    style L2 fill:#51cf66,color:#fff
    style L1 fill:#339af0,color:#fff
    style Bridge fill:#845ef7,color:#fff
```

#### ASCII Fallback

```
┌─────────────────────────────────────────────────────────┐
│  LAYER 4: PHASE-CONTEXTUAL ENFORCEMENT (UNIQUE)         │
│  Approval mode, tool access, context loading change     │
│  dynamically per phase                                  │
├─────────────────────────────────────────────────────────┤
│  LAYER 3: INFRASTRUCTURE ENFORCEMENT                    │
│  Settings, hooks, sandboxing, checkpointing,            │
│  secret redaction, LLM security checking                │
├─────────────────────────────────────────────────────────┤
│  LAYER 2: GOVERNANCE OVERLAY                            │
│  DORA 2025, Golden Rules, 4-domain security,            │
│  DoR/DoD definitions                                    │
├─────────────────────────────────────────────────────────┤
│  LAYER 1: METHODOLOGY ENGINE                            │
│  10 phases, 16 agents, commands, artifact chain,        │
│  scale adaptation, Builder, status tracking             │
├─────────────────────────────────────────────────────────┤
│  BRIDGE: ROOT CONTEXT FILE                              │
│  Wires all 4 layers into one entry point                │
└─────────────────────────────────────────────────────────┘
```

#### Layer Details

| Layer | Purpose | Bypass Risk | Examples |
|-------|---------|-------------|----------|
| **Layer 1: Methodology** | Defines *what* work happens and *when* | N/A (foundational) | Phases, agents, artifact chain, scale levels |
| **Layer 2: Governance** | Defines *quality standards* and *compliance* | Medium | Golden Rules, DORA 2025, DoR/DoD, security domains |
| **Layer 3: Infrastructure** | Provides *machine-enforced* controls | Low | Sandboxing, approval modes, hook scripts, secret redaction |
| **Layer 4: Phase-Contextual** | *Dynamically adjusts* Layer 3 per phase | Very Low | Build phase → `auto_edit` + full tool access; Review phase → `approve_always` + read-only |

**Key insight**: Layers 1–2 are **behavioral** (enforced through agent instructions). Layers 3–4 are **programmatic** (enforced through platform configuration). This dual enforcement is what makes PRAXIS unique — even if an agent ignores a behavioral rule, the infrastructure layer prevents unauthorized actions.

---

### 1.5 The 16 Agents

All PRAXIS agents are **functional, not persona-based** — defined by capability, not personality. Each agent has a defined scope boundary (which files/directories it can read/write), specific phase assignments, and autonomy rules.

> **v1.1**: The Orchestrator agent has been **removed**. Routing is owned by the State Engine (see §3.11). The new **Process Analyst** owns Phase 10 (Retro) and produces three retro outputs including a canvas-churn report. The **Scrum Master** now also owns SYNC-1 canvas updates (`/spdd:prompt-update`). The **Code Reviewer** has a 9th dimension: Canvas-Code Sync.

| # | Agent | Lead Phase(s) | Scope Boundary | Key Outputs | Autonomy |
|---|-------|--------------|----------------|-------------|----------|
| 1 | **Project Setup** | Init (Phase 0) | Context files, `_praxis-output/` | Project context, `status.yaml` | Interactive |
| 2 | **Analyst** | Discover (Phase 1) | `_praxis-output/discovery/` | `research-brief.md` | Interactive |
| 3 | **Product Manager** | Plan (Phase 2) | `_praxis-output/planning/` | `product-brief.md` or `PRD.md` | Interactive |
| 4 | **Validator** | Validate (Phase 3) | `_praxis-output/planning/` | Annotated PRD (validation results) | Always Autonomous |
| 5 | **Architect** | Architect (Phase 4) | `_praxis-output/architecture/` | `architecture.md`, ADRs | Interactive |
| 6 | **UX Designer** | Design (Phase 5) | `_praxis-output/design/` | `ux-design.md` | Interactive |
| 7 | **Scrum Master** | Stories (Phase 6) + SYNC-1 (canvas updates) | `_praxis-output/stories/` (canvases included) | Story files, REASONS canvases, `sprint-plan.yaml` | Interactive |
| 8 | **Backend Developer** | Build (Phase 7) | `backend/**`, `app/**` | Production backend code (from canvas §O) | Always Autonomous |
| 9 | **Frontend Developer** | Build (Phase 7) | `frontend/**`, `src/**` | Production frontend code (from canvas §O) | Always Autonomous |
| 10 | **Test Engineer** | Test (Phase 8) | `**/tests/**`, `**/__tests__/**` | Test suites derived from canvas §R/§O/§Safeguards | Interactive |
| 11 | **Code Reviewer** | Review (Phase 9) + SYNC-2 (canvas mirror) | `_praxis-output/reviews/` | `code-review-{date}.md`; 9-dim review incl. Canvas-Code Sync | Always Autonomous |
| 12 | **Security Reviewer** | Review (Phase 9) | `_praxis-output/reviews/` | `security-review-{date}.md` | Always Autonomous |
| 13 | **Accessibility Checker** | Review (Phase 9) | `_praxis-output/reviews/` | `accessibility-review-{date}.md` | Always Autonomous |
| 14 | **Documentation Reviewer** | Review (Phase 9) | `_praxis-output/reviews/` | `doc-review-{date}.md` | Interactive |
| 15 | **Process Analyst** | Retro (Phase 10) | `_praxis-output/retro/` | `retro-sprint-{N}.md`, `course-correction-{N}.md`, `canvas-churn-{N}.md` | Interactive |
| 16 | **Builder** | Meta (Framework Extension) | `_praxis/` | Custom agents, workflows, templates; extends `orchestration-rules.md` | Interactive |

**Always Autonomous agents** (Validator, Backend/Frontend Dev, Security/Code Reviewer, Accessibility Checker) remain autonomous even in Tier 2+ interactive projects because their inputs are already validated by upstream phases. Asking for confirmation during execution adds friction without safety value.

**Exception**: During Phase 9 (Review), reviewers switch to interactive mode *only to present findings* — they never take autonomous remediation actions.

---

### 1.6 The 10-Phase Pipeline

Every PRAXIS project flows through up to 10 sequential phases. Each phase has a lead agent, defined inputs/outputs, and a quality gate that must pass before proceeding.

#### Mermaid Diagram

```mermaid
graph TD
    D["1. DISCOVER<br/>👤 Analyst"] -->|research-brief| P["2. PLAN<br/>👤 Product Manager"]
    P -->|PRD / brief| V["3. VALIDATE<br/>👤 Validator"]
    V -->|validated PRD| A["4. ARCHITECT<br/>👤 Architect"]
    A -->|architecture.md| DE["5. DESIGN<br/>👤 UX Designer"]
    DE -->|ux-design.md| S["6. STORIES<br/>👤 Scrum Master"]
    S -->|story files| B["7. BUILD<br/>👤 Backend/Frontend Dev"]
    B -->|source code| T["8. TEST<br/>👤 Test Engineer"]
    T -->|test suites| R["9. REVIEW<br/>👤 Security/A11y/Docs"]
    R -->|review reports| RE["10. RETRO<br/>👤 Process Analyst"]

    style D fill:#74c0fc,color:#000
    style P fill:#63e6be,color:#000
    style V fill:#63e6be,color:#000
    style A fill:#ffd43b,color:#000
    style DE fill:#ffd43b,color:#000
    style S fill:#ffa94d,color:#000
    style B fill:#ff8787,color:#000
    style T fill:#b197fc,color:#000
    style R fill:#ff6b6b,color:#fff
    style RE fill:#868e96,color:#fff
```

#### ASCII Fallback

```
DISCOVER ──→ PLAN ──→ VALIDATE ──→ ARCHITECT ──→ DESIGN
(Analyst)    (PM)     (Validator)  (Architect)   (UX Designer)
    │          │          │            │              │
    ▼          ▼          ▼            ▼              ▼
research   PRD/brief  validated    architecture   ux-design
-brief.md              PRD         .md            .md
                                                     │
    ┌────────────────────────────────────────────────┘
    ▼
STORIES ──→ BUILD ───→ TEST ────→ REVIEW ──→ RETRO
(Scrum M.)  (Devs)    (Test Eng)  (Reviewers) (Process Analyst)
    │          │          │           │            │
    ▼          ▼          ▼           ▼            ▼
STORY-NNN  source     test        review       retro-sprint
.md files  code       suites      reports      -N.md
```

#### Phase Summary Table

| # | Phase | Lead Agent | Purpose | Gate Criteria | Gate Checkpoint |
|---|-------|-----------|---------|---------------|-----------------|
| 1 | **Discover** | Analyst | Explore problem space, users, competitors | Problem articulated, users identified, 3+ competitors | `praxis-gate-1-discover` |
| 2 | **Plan** | Product Manager | Define requirements and scope | All FRs have acceptance criteria, NFRs measurable | `praxis-gate-2-plan` |
| 3 | **Validate** | Validator | Verify requirement quality (5-step check) | INVEST compliant, conflict-free, atomic | `praxis-gate-3-validate` |
| 4 | **Architect** | Architect | Design system architecture | Readiness score ≥ 90% (7 dimensions) | `praxis-gate-4-architect` |
| 5 | **Design** | UX Designer | Define user experience | All flows covered, WCAG documented | `praxis-gate-5-design` |
| 6 | **Stories** | Scrum Master | Break into implementable stories | AI Impl Specs complete, all requirements traced | `praxis-gate-6-stories` |
| 7 | **Build** | Backend/Frontend Dev | Implement production code | Pre-commit passes, ≤500 lines, CC ≤ 10 | `praxis-gate-7-build` |
| 8 | **Test** | Test Engineer | Generate and execute tests | ≥80% line coverage, ≥70% branch, all pass | `praxis-gate-8-test` |
| 9 | **Review** | Security/Accessibility/Docs | Multi-domain quality gate | 0 Critical/High security, 0 A/AA a11y violations | `praxis-gate-9-review` |
| 10 | **Retro** | Process Analyst | Capture learnings + canvas-churn metrics + sprint plan corrections | Three retro outputs created (retro, course-correction, canvas-churn) | `praxis-gate-10-retro` |

**Gate Protocol**: At every phase boundary, the framework: (1) runs automated criteria evaluation → (2) reports PASS or FAIL with details → (3) on PASS: creates checkpoint, updates `status.yaml`, recommends next phase → (4) on FAIL: reports specific failures with remediation guidance, blocks progress.

---

### 1.7 The 5-Level Scale Adaptation

Not every project needs all 10 phases. PRAXIS uses a **5-level scale** that determines which phases run and how much governance is applied:

| Level | Name | Scope | Max Files | Project Type | Phases Active | Phases Skipped | Entry Point |
|-------|------|-------|-----------|-------------|---------------|----------------|-------------|
| **0** | Micro | 1 file | 1 | Bug fix, hotfix | Build + Test | 8 phases skipped | Quick task |
| **1** | Small | ≤3 files | 3 | Single feature | Plan → Build → Test → Review | 4 phases skipped | Spec task |
| **2** | Medium | ≤10 files | 10 | Feature set | Plan → Validate → Architect → Stories → Build → Test → Review | 1 phase skipped | Planning brief |
| **3** | Large | ≤40 files | 40 | System increment | All 10 phases | None | Research or PRD |
| **4** | Enterprise | >40 files | Unlimited | Full product | All 10 + sprint cycles + perf testing | None | Strategic brief |

#### Phase Skip Rules (from `config.yaml`)

```yaml
phase_skip_rules:
  level_0: [discover, plan, validate, architect, design, stories, review, retro]
  level_1: [discover, validate, design, retro]
  level_2: [discover]
  level_3: []
  level_4: []
```

#### How Levels Are Detected

**Prospective** (before work begins): Use the task classification workflow to evaluate 6 criteria:

| Criterion | L0 | L1 | L2 | L3 | L4 |
|-----------|----|----|----|----|-----|
| Files affected | ≤1 | ≤3 | ≤10 | ≤40 | >40 |
| Public contract change | No | No | Internal only | Yes | Cross-system |
| New dependencies | No | No | ≤1 | ≤3 | >3 |
| Schema/DB change | No | No | Additive only | Migration req'd | Cross-service |
| New arch component | No | No | No | Yes | Cross-domain |
| Projected stories | 0 | 1 | 2–8 | 5–15 | >15 |

**Retrospective** (after work): The framework auto-detects level by analyzing which workflows were executed during the session.

---

### 1.8 Artifact Chain & Context Flow

Each phase reads **only its predecessor's output** — not the full project history. This keeps context under 500 lines per phase and prevents information overload.

#### Mermaid Diagram

```mermaid
graph TD
    D["DISCOVER"] -->|"research-brief.md (~200 lines)"| P["PLAN"]
    P -->|"PRD.md (~400 lines)"| V["VALIDATE"]
    V -->|"Annotated PRD (validation notes)"| A["ARCHITECT"]
    A -->|"architecture.md (~800 lines)"| DE["DESIGN"]
    DE -->|"ux-design.md"| S["STORIES"]
    P -->|"PRD.md"| S
    A -->|"architecture.md"| S
    S -->|"STORY-NNN.md (per story)"| B["BUILD"]
    A -->|"architecture.md (JIT)"| B
    B -->|"source code"| T["TEST"]
    S -->|"story ACs"| T
    T -->|"test results"| R["REVIEW"]
    B -->|"source code"| R
    R -->|"review reports"| RE["RETRO"]

    style D fill:#74c0fc,color:#000
    style P fill:#63e6be,color:#000
    style V fill:#63e6be,color:#000
    style A fill:#ffd43b,color:#000
    style DE fill:#ffd43b,color:#000
    style S fill:#ffa94d,color:#000
    style B fill:#ff8787,color:#000
    style T fill:#b197fc,color:#000
    style R fill:#ff6b6b,color:#fff
    style RE fill:#868e96,color:#fff
```

#### ASCII Fallback

```
DISCOVER ──→ research-brief.md (~200 lines)
                    │
PLAN     ──→ PRD.md (~400 lines, reads research-brief)
                    │
VALIDATE ──→ Annotated PRD (reads PRD, adds validation notes)
                    │
ARCHITECT──→ architecture.md (~800 lines, reads validated PRD)
                    │
DESIGN   ──→ ux-design.md (reads PRD + architecture)
                    │
STORIES  ──→ epics/STORY-NNN.md + sprint-plan.yaml (reads PRD + architecture)
                    │
BUILD    ──→ source code ≤500 lines/task (reads story + architecture + JIT rules)
                    │
TEST     ──→ test files (reads source + story ACs)
                    │
REVIEW   ──→ review reports (reads source + tests + checklists)
                    │
RETRO    ──→ retrospective (reads reviews + sprint status)
```

#### Artifact Directory Structure

| Phase | Output Directory | Naming Pattern |
|-------|-----------------|----------------|
| Discovery | `_praxis-output/discovery/` | `research-brief.md` |
| Planning | `_praxis-output/planning/` | `product-brief.md` or `PRD.md` |
| Architecture | `_praxis-output/architecture/` | `architecture.md`, `adrs/ADR-{NNN}.md` |
| Design | `_praxis-output/design/` | `ux-design.md` |
| Stories | `_praxis-output/stories/epics/{epic}/` | `STORY-{NNN}.md`, `sprint-plan.yaml` |
| Reviews | `_praxis-output/reviews/` | `{type}-review-{YYYY-MM-DD}.md` |
| Retro | `_praxis-output/retro/` | `retro-sprint-{N}.md` |
| Audit | `_praxis-output/audit/` | `session-{YYYY-MM-DD}.yaml` |
| Status | `_praxis-output/` | `status.yaml` (persistent) |

---

### 1.9 Governance

PRAXIS governance operates through three interconnected systems: **Golden Rules** (behavioral boundaries), **Definition of Ready/Done** (quality checklists), and **DORA 2025 alignment** (industry framework compliance).

#### 1.9.1 Golden Rules

Four rule categories govern all AI agent behavior:

| Category | Core Rule | Enforcement |
|----------|-----------|-------------|
| **I. Code & System Integrity** | No unauthorized code modifications, asset creation, or changes. Explicit user request required. Preserve existing logic and style. | Command-based authorization: invoking a PRAXIS workflow = explicit authorization for that scope |
| **II. Requirement Clarification** | Stop on ambiguity — request clarification. No assumptions. Verify understanding before significant actions. | Mandatory in planning phases; validated by Phase 3 (Validate) |
| **III. Operational Transparency** | Explain before acting. Clear decision logging. Stop on uncertainty. Purpose-driven actions only. | Audit trail in `_praxis-output/audit/`; status tracking in `status.yaml` |
| **IV. Command Authorization** | PRAXIS command invocation = explicit authorization for scoped action. Outside commands → Rule I applies (explicit user approval needed). | Review phase exception: reviewers present findings interactively, never take autonomous remediation |

#### 1.9.2 Definition of Ready (DoR)

A requirement or story is "Ready" when it passes verification. DoR scales with level:

**Levels 0–1 (Lite DoR):**

| Level | Criteria |
|-------|----------|
| **L0 — Micro** | Single file change; clear 1-sentence purpose; no public API/schema/interface changes |
| **L1 — Small** | ≤3 source files; clear 1–2 sentence purpose; no contract changes; files identified; ≥1 verifiable acceptance criterion |

**Levels 2+ (Full DoR — 6 verification steps):**

1. **Granularity**: Atomic — one behavior per statement (no compound "and"/"or")
2. **INVEST Compliance**: Independent, Negotiable, Valuable, Estimable, Small, Testable
3. **IEEE 830 Quality**: Unambiguous, Complete, Consistent
4. **Completeness**: All entities defined, happy + error paths, NFRs measurable, dependencies identified
5. **Conflict Resolution**: No contradictions between requirements, MoSCoW consistent
6. **What/Where/Why**: Every requirement answers what it does, where it lives, why it's needed

#### 1.9.3 Definition of Done (DoD)

A story is "Done" when ALL criteria are met. DoD scales with level:

**Level 0 — Micro (8 criteria):**
- [ ] Spec archived (status: `completed`)
- [ ] Compiles
- [ ] Formatted
- [ ] **Full project test suite passes** (all existing tests still pass)
- [ ] No secrets
- [ ] Input safe (validated/sanitized)
- [ ] No sensitive data in logs
- [ ] No unbounded queries

**Level 1 — Small (11 criteria):**
- [ ] Compiles
- [ ] Formatted
- [ ] **Full project test suite passes** (all existing tests still pass)
- [ ] No secrets
- [ ] Coverage: ≥1 test covers change
- [ ] Linter clean (zero errors)
- [ ] Input safe (parameterized queries, no eval)
- [ ] No sensitive data in logs
- [ ] [if AI] LLM output safe (validated before rendering/downstream)
- [ ] Efficient patterns (no polling where events available; caching for repeated reads)
- [ ] Spec file marked `status: completed`

**Levels 2+ (Full DoD — 8 categories, ~50 criteria):**

| Category | Key Criteria |
|----------|-------------|
| **Code Quality** | Compiles, formatter, linter (0 errors), type checker (strict), CC ≤10, architecture pattern, input validation, parameterized queries, no secrets, error handling, ≤500 lines |
| **Testing** | Unit + integration passing, ≥80% line / ≥70% branch coverage, edge cases, independent tests, mocked deps |
| **Security** | 0 Critical/High findings, OWASP Top 10 addressed, auth/authz verified, [if AI] LLM outputs validated (LLM05), system prompts not exposed (LLM07), rate limiting (LLM10) |
| **Accessibility** | WCAG 2.2 AA verified, semantic HTML, ARIA where needed, keyboard nav, color contrast |
| **Documentation** | Docstrings (Google/TSDoc), OpenAPI/Swagger valid, service contracts typed, ADRs for significant decisions |
| **Version Control** | Conventional commits, per-layer commits, no merge conflicts, checkpoint created |
| **Efficiency & Sustainability** | No unbounded queries, caching strategy defined, no polling where events exist, no O(n²+) on user-scaled data without justification, async preference, no idle resource retention |
| **Traceability** | Story links to requirement, ACs verified, `status.yaml` updated, review report generated |

#### 1.9.4 DORA 2025 AI Alignment

PRAXIS maps each of the 7 DORA 2025 AI capabilities to an implemented mechanism:

| # | Capability | Mechanism | Where to verify |
|---|-----------|-----------|-----------------|
| 1 | Clear AI Stance | Governance stance document + approval modes and tool allowlists | `ai-governance-stance.md`, `.gemini/settings.json` |
| 2 | Small Batches | Batch limits (500 lines / invocation), ≤3 endpoints per story | `_praxis/config.yaml` → `batch_limits` |
| 3 | Healthy Data | Session validation, `status.yaml` as single source of truth, JIT loading | `.gemini/scripts/session-restore.py` |
| 4 | User-Centric | INVEST validation, WCAG 2.2 AA, Given-When-Then acceptance criteria | `_praxis/workflows/validate/`, `_praxis/templates/story.md` |
| 5 | AI-Accessible Data | Hierarchical context, modular imports, JIT context discovery, MCP | `GEMINI.md`, `AGENTS.md` |
| 6 | Quality Platforms | 41 commands, 10 gates, hooks, extensible Builder system | `.gemini/commands/`, `orchestration-rules.md` |
| 7 | Version Control | Checkpoint-as-gate, conventional commits, audit logs | `.gemini/scripts/gate-checkpoint.py` |

**No score is given.** A self-assigned score on a framework the author also wrote is not
evidence — the file path is. Each capability's stated limitations are documented in full in
`_praxis/governance/dora-alignment.md`; several are material, in particular that batch limits
are advisory text that nothing computes.

---

### 1.10 Security Architecture

PRAXIS enforces security across **4 domains** and **4 enforcement layers**, providing defense-in-depth from application code to AI agent behavior.

#### Four Security Domains

| Domain | Scope | Framework | When Applied |
|--------|-------|-----------|-------------|
| **Application Security** | Web vulnerabilities | OWASP Top 10 Web 2021 (A01–A10) | Always (all tiers) |
| **AI/LLM Security** | LLM-specific risks | OWASP Top 10 LLM:2025 (LLM01–10) | When project uses AI/ML components |
| **Agentic Security** | Agent-specific risks | OWASP Top 10 Agentic:2026 (ASI01–10) | When project has autonomous agents |
| **AI Governance** | Governance + fairness | NIST AI RMF 100-1 / 600-1 | Always (all tiers) |

#### Four Enforcement Layers

| Layer | Mechanism | Bypass Risk | Example |
|-------|-----------|------------|---------|
| **Behavioral** | Markdown rules in agent definitions | Medium | "Always validate input at entry layer" |
| **Programmatic** | Platform settings — approval modes, tool allowlists | Low | `approval_mode: approve_always` for planning phases |
| **Infrastructure** | Sandboxing, folder trust, secret redaction | Very Low | Docker/Seatbelt code isolation |
| **Phase-Contextual** | Tool access + approval modes change per phase | Very Low | Build → full tool access; Review → read-only |

#### Phase-Contextual Security Model

| Phase | Approval Mode | Tool Access | Rationale |
|-------|--------------|-------------|-----------|
| Discover / Plan | `approve_always` | Read-only | Critical decisions — human reviews everything |
| Validate | `approve_always` | Read-only | Quality gate — assessment only |
| Architect / Design | `approve_always` | Read + write artifacts | Foundational decisions need approval |
| Stories | `auto_edit` | Read + write artifacts | Formulaic generation — auto-approve safe |
| Build | `auto_edit` | Full (write, terminal, edit) | Fast iteration bounded by batch limits |
| Test | `auto_edit` | Full (write, terminal) | Test generation safe within scope |
| Review | `approve_always` | Read-only + report write | Final gate before merge |
| Retro | `approve_always` | Read + write artifacts | Insights need human validation |

---

## 2. Tier-by-Tier Deep Dive

This section provides an exhaustive breakdown of each tier. Every tier follows the same 5-subsection structure:

1. **Tier Diagram** — Visual overview of the tier's workflow
2. **Step-by-Step Detail** — Detailed explanation of each step
3. **Execution Guide** — How to run it, what to expect
4. **Human-in-the-Loop** — Where and why humans intervene
5. **Adaptation Guide** — How to implement this tier with any LLM/tool *(this subsection is unique to the Core doc)*

---

### 2.0 Tier 0 — Micro

> **Scope**: Single-file bug fix, hotfix, or micro-task
> **Max Files**: 1
> **Phases Active**: Plan (lite) + Build + Test (3 of 10)
> **Phases Skipped**: Discover, Validate, Architect, Design, Stories, Review, Retro
> **Typical Duration**: Minutes
> **Use Cases**: Bug fixes, hotfixes, typo corrections, config changes, small refactors
> **Safe by Design**: Every change — even a 1-line fix — is planned, presented to the user, traced via spec, and validated against the full test suite.

#### 2.0.1 Tier Diagram

##### Mermaid Diagram

```mermaid
graph TD
    Start(["🎯 TIER 0 — MICRO<br/>Single-file bug fix or hotfix"])
    Start --> DoR{"DoR L0 Check<br/>✓ Single file?<br/>✓ Clear purpose?<br/>✓ No API changes?"}

    DoR -->|FAIL| Escalate["⬆️ Escalate to Tier 1+"]
    DoR -->|PASS| Plan["STEP 1: PLAN<br/>👤 Backend or Frontend Dev<br/>━━━━━━━━━━━━━━━━<br/>• Create spec (story-lite)<br/>• Identify blast radius<br/>• Present plan to user<br/>• ⏸️ WAIT for confirmation"]

    Plan --> HITL{"🧑 HITL Gate<br/>User confirms plan?"}

    HITL -->|REJECT| Revise["Revise plan<br/>→ Return to Plan"]
    Revise --> Plan
    HITL -->|APPROVE| Baseline["STEP 2: TEST BASELINE<br/>Run full project test suite<br/>━━━━━━━━━━━━━━━━<br/>• Record passing count<br/>• FAIL → STOP"]

    Baseline -->|FAIL| StopBaseline["🛑 STOP<br/>Report pre-existing failures"]
    Baseline -->|PASS| Build["STEP 3: BUILD<br/>👤 Backend or Frontend Dev<br/>━━━━━━━━━━━━━━━━<br/>• Implement fix per spec<br/>• ≤500 lines changed"]

    Build --> Gate7{"GATE 7 Mini-Check<br/>✓ Compiles?<br/>✓ Formatted?<br/>✓ No secrets?<br/>✓ Input safe?<br/>✓ No sensitive logs?"}

    Gate7 -->|FAIL| FixBuild["Fix Issues<br/>→ Return to Build"]
    FixBuild --> Build
    Gate7 -->|PASS| Test["STEP 4: TEST<br/>👤 Test Engineer (implicit)<br/>━━━━━━━━━━━━━━━━<br/>• Run full test suite<br/>• Compare vs. baseline<br/>• Verify no regressions"]

    Test --> Gate8{"GATE 8 Lite<br/>✓ All existing tests pass?<br/>✓ No regressions?"}

    Gate8 -->|FAIL| FixTest["Fix Regressions<br/>→ Return to Build"]
    FixTest --> Build
    Gate8 -->|PASS| DoD{"DoD L0 Check<br/>✓ Compiles<br/>✓ Formatted<br/>✓ Tests pass<br/>✓ No secrets<br/>✓ Input safe<br/>✓ No sensitive logs<br/>✓ Spec archived"}

    DoD -->|PASS| Done(["✅ DONE<br/>Spec completed + commit<br/>+ update status.yaml"])

    style Start fill:#339af0,color:#fff
    style Plan fill:#63e6be,color:#000
    style HITL fill:#ff6b6b,color:#fff
    style Build fill:#ff8787,color:#000
    style Test fill:#b197fc,color:#000
    style Done fill:#51cf66,color:#000
    style Escalate fill:#ffa94d,color:#000
    style Gate7 fill:#ffd43b,color:#000
    style Gate8 fill:#ffd43b,color:#000
    style DoD fill:#ffd43b,color:#000
    style Baseline fill:#b197fc,color:#000
```

##### ASCII Fallback

```
┌──────────────────────────────────────────────────────┐
│              🎯 TIER 0 — MICRO                       │
│         Single-file bug fix or hotfix                │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
              ┌─────────────────┐
              │   DoR L0 Check  │
              │ • Single file?  │
              │ • Clear purpose?│
              │ • No API chg?   │
              └───────┬─────────┘
                 PASS │          FAIL → Escalate to Tier 1+
                      ▼
    ┌────────────────────────────────────┐
    │  STEP 1: PLAN                      │
    │  Agent: Backend or Frontend Dev    │
    │  ──────────────────────────────    │
    │  • Create spec (story-lite)        │
    │  • Identify blast radius           │
    │  • Present plan to user            │
    │  Output: .gemini/specs/SPEC-NNN.md │
    └─────────────────┬──────────────────┘
                      ▼
              ┌───────────────────┐
              │  🧑 HITL Gate     │
              │  User confirms    │
              │  plan?            │
              └───────┬───────────┘
                 YES  │          NO → Revise & re-present
                      ▼
    ┌────────────────────────────────────┐
    │  STEP 2: TEST BASELINE             │
    │  Run full project test suite       │
    │  Record count (e.g., 142 passed)   │
    │  FAIL → STOP (do not proceed)      │
    └─────────────────┬──────────────────┘
                 PASS │
                      ▼
    ┌────────────────────────────────────┐
    │  STEP 3: BUILD                     │
    │  Agent: Backend or Frontend Dev    │
    │  ──────────────────────────────    │
    │  • Implement fix per spec          │
    │  • ≤500 lines changed              │
    │  Output: Modified source file      │
    └─────────────────┬──────────────────┘
                      ▼
              ┌───────────────────┐
              │  GATE 7 Mini-Check│
              │ • Compiles?       │
              │ • Formatted?      │
              │ • No secrets?     │
              │ • Input safe?     │
              │ • No sensitive    │
              │   logs?           │
              └───────┬───────────┘
                 PASS │          FAIL → Fix & retry
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 4: TEST                       │
    │  Agent: Test Engineer (implicit)    │
    │  ──────────────────────────────     │
    │  • Run full test suite              │
    │  • Compare vs. baseline             │
    │  • Verify no regressions            │
    │  Output: Test results (all pass)    │
    └─────────────────┬───────────────────┘
                      ▼
              ┌───────────────────┐
              │   GATE 8 Lite     │
              │ • All tests pass? │
              │ • No regressions? │
              └───────┬───────────┘
                 PASS │          FAIL → Fix regressions & retry
                      ▼
              ┌───────────────────┐
              │   DoD L0 Check    │
              │ (8 criteria)      │
              └───────┬───────────┘
                      ▼
              ┌───────────────────┐
              │     ✅ DONE       │
              │ Spec completed    │
              │ Commit + status   │
              └───────────────────┘
```

#### 2.0.2 Step-by-Step Detailed Explanation

##### Pre-Step: DoR Level 0 Check

**Purpose**: Gate-keep entry to ensure this task is actually Tier 0 scope.

| Aspect | Detail |
|--------|--------|
| **What it checks** | 3 criteria: (1) Single file change, (2) Clear 1-sentence purpose, (3) No public API/schema/interface changes |
| **Who checks** | The agent receiving the task self-validates OR the State Engine pre-routes via `/task:classify` (deterministic; no LLM persona) |
| **On PASS** | Proceed to Step 1 |
| **On FAIL** | Escalate to Tier 1+ with explanation of which criterion failed |
| **Key trigger for escalation** | If fix requires >1 file, changes a public API contract, or introduces a new dependency |

##### Step 1: PLAN (Spec Creation + Blast Radius + HITL Confirmation)

**Purpose**: Create a traceable spec, analyze blast radius, and confirm the plan with the user before writing any code.

| Aspect | Detail |
|--------|--------|
| **Agent** | Backend Developer (if backend file) or Frontend Developer (if frontend file) — auto-selected by file location |
| **Input** | Bug description (user-provided), project context |
| **Process** | (1) Determine next spec number (highest SPEC-NNN + 1) → (2) Read the user's description and locate the affected file → (3) Read existing code in the affected area to understand context → (4) Identify affected dependencies (blast radius): which files import or depend on the affected file → (5) Generate lightweight spec using story-lite template (Level 0 sections) → (6) **Present plan to the user**: what will change, blast radius, proposed approach, risks → (7) **WAIT for user confirmation** |
| **Output** | Spec file at `.gemini/specs/SPEC-{NNN}.md` using the story-lite template (Level 0) |
| **Template** | `_praxis/templates/story-lite.md` — lightweight spec with: metadata, what/why, affected files (max 1), affected dependencies, technical context, acceptance criteria (1 AC), security check, verification command, DoD checklist |
| **HITL Gate** | The user **must confirm** the plan before the agent proceeds. This is the Safe by Design guarantee: no code is written without human awareness and approval of what will change. |
| **On user rejection** | Revise the spec based on feedback and re-present |
| **On user approval** | Set spec status to `in_progress` and proceed to Step 2 |

##### Step 2: RUN FULL TEST SUITE BASELINE

| Aspect | Detail |
|--------|--------|
| **Purpose** | Establish a green baseline before writing any code |
| **Process** | Run the **full project test suite**. Record the count (e.g., "142 tests passed"). |
| **On PASS** | Proceed to Step 3 (Build) |
| **On FAIL** | **STOP — do not proceed.** Report pre-existing failures to the user. The baseline must be green before implementation begins. |

##### Step 3: BUILD

**Purpose**: Implement the fix in a single source file, per the confirmed spec.

| Aspect | Detail |
|--------|--------|
| **Agent** | Backend Developer (if backend file) or Frontend Developer (if frontend file) — auto-selected by file location |
| **Input** | Confirmed spec (SPEC-NNN.md), affected file path, project context |
| **Process** | (1) Read the spec for requirements and approach → (2) Read the affected file → (3) Read project architecture context for conventions → (4) Implement the fix following existing code style → (5) Ensure change is ≤500 lines → (6) Self-validate against Gate 7 mini-check |
| **Output** | Modified source file with the fix applied |
| **Quality criteria** | Compiles, formatted per project standards, no hardcoded secrets, input validated/sanitized at entry points, no sensitive data in logs, cyclomatic complexity ≤10 |
| **Batch limit** | ≤500 lines of changed code. If exceeded → STOP and escalate to Tier 1 |
| **Commit convention** | `fix({scope}): SPEC-{NNN} — {description}` — e.g., `fix(auth): SPEC-042 — prevent null pointer on expired token` |

##### Gate 7 Mini-Check

**Purpose**: Quick quality validation of the code change.

| Check | Pass Condition | On Failure |
|-------|---------------|------------|
| Compilation | Code compiles/interprets without errors | Fix syntax/import errors |
| Formatting | Passes project formatter (e.g., Black, Prettier) | Run formatter |
| Secrets | No hardcoded credentials, API keys, tokens | Move to environment variables |
| Input safety | Input validated/sanitized at entry points | Add validation |
| Logging | No sensitive data (PII, credentials) in log statements | Scrub log output |
| Complexity | Cyclomatic complexity ≤10 per function | Refactor complex functions |
| **Full test suite** | **Full project test suite passes** | **Fix regressions before proceeding** |

##### Step 4: TEST

**Purpose**: Verify the fix doesn't break existing functionality.

| Aspect | Detail |
|--------|--------|
| **Agent** | Test Engineer (often implicit — the build agent runs existing tests) |
| **Input** | Modified source file, existing test suite |
| **Process** | (1) Run the **full project test suite** → (2) Compare against Step 2 baseline → (3) Verify all tests pass → (4) Confirm no regressions introduced |
| **Output** | Test execution results (all passing) |
| **Note** | Tier 0 does NOT require writing new tests — only verifying existing tests still pass. If the bug exposed a gap in test coverage, the developer may optionally add a regression test, but this is not mandatory at Tier 0. |

##### Gate 8 Lite

**Purpose**: Minimal test verification gate.

| Check | Pass Condition | On Failure |
|-------|---------------|------------|
| Full project test suite | All existing tests pass (entire project, not just affected scope) | Fix regressions in the code change |
| Regressions | No previously-passing test now fails | Investigate and fix |

##### DoD Level 0 Check

**Purpose**: Final confirmation that all 8 Done criteria are met before the task is considered complete.

| # | Criterion | Verification |
|---|-----------|-------------|
| 1 | Compiles | Build/interpret succeeds |
| 2 | Formatted | Formatter reports no changes needed |
| 3 | Full test suite passes | All existing tests green (full project suite) |
| 4 | No secrets | No credentials in diff |
| 5 | Input safe | Entry-point validation present |
| 6 | No sensitive logs | No PII/credentials in log statements |
| 7 | No unbounded queries | All data access bounded (LIMIT, pagination, or equivalent) |
| 8 | Spec archived | Spec file status set to `completed` in `.gemini/specs/` |

#### 2.0.3 Execution Guide

##### Prerequisites

- Project is initialized (project context exists)
- The affected file and bug/issue are identified
- Existing test suite is runnable

##### How to Start

1. **Describe the task** clearly in 1 sentence — e.g., "Fix the null pointer exception when an expired JWT token is passed to the `/auth/refresh` endpoint"
2. **Invoke the quick-build workflow** — the framework's Tier 0 entry point that takes a description and produces a fix
3. The agent will automatically:
   - Validate DoR L0 (single file, no API changes)
   - Create a lightweight spec (story-lite) with blast radius analysis
   - **Present the plan to you for confirmation** — what will change, affected dependencies, proposed approach
   - After you confirm: run test baseline, implement the fix, run full test suite, verify DoD

##### What to Expect Step-by-Step

| Step | What Happens | Visual Indicator | Duration |
|------|-------------|-----------------|----------|
| DoR check | Agent confirms task is Tier 0 scope | Agent reports "Level 0 confirmed" or escalates | Seconds |
| Plan | Agent creates spec, analyzes blast radius | Spec details + blast radius presented to user | 1–2 minutes |
| **HITL confirmation** | **User reviews and confirms/rejects plan** | **Agent waits for user response** | **User-dependent** |
| Test baseline | Full project test suite runs | Test results output | Depends on test suite |
| Build | Agent reads file, applies fix per spec | Code changes shown for review | 1–3 minutes |
| Gate 7 | Agent runs automated checks + full test suite | Checklist output (PASS/FAIL per criterion) | Seconds |
| Test | Full project test suite executes | Test results vs. baseline | Depends on test suite |
| Gate 8 | Agent confirms full project test suite passes | "All N tests passed" or failure details | Seconds |
| DoD | Agent confirms 8/8 criteria met | Completion summary | Seconds |
| Commit | Agent commits with conventional format | `fix(scope): SPEC-NNN — description` | Seconds |

##### How to Continue After Completion

- The `status.yaml` file is updated with the completed task
- If the fix is insufficient or creates new issues → run another Tier 0 task or escalate to Tier 1
- No retrospective is required at Tier 0

##### Troubleshooting

| Issue | Cause | Resolution |
|-------|-------|-----------|
| Agent escalates to Tier 1 | Task exceeds Tier 0 scope (>1 file, API change) | Accept escalation and follow Tier 1 workflow |
| Gate 7 fails on formatting | Code doesn't match project formatter config | Ensure formatter config exists and is correct |
| Tests fail after fix | Fix introduced a regression | Review the test failure; adjust the fix |
| Agent modifies wrong file | Ambiguous bug description | Provide explicit file path in the task description |

#### 2.0.4 Human-in-the-Loop Analysis

Tier 0 is designed for **speed with safety** — the human confirms the plan before autonomous execution proceeds.

##### Intervention Points

| Point | Type | Human Action | Why |
|-------|------|-------------|-----|
| **Task description** | Mandatory | Provide clear 1-sentence bug description | Agent needs unambiguous intent |
| **Plan confirmation** | **Mandatory** | **Review spec + blast radius → confirm or reject** | **Safe by Design: no code is written without human awareness** |
| **DoR escalation** | Conditional | Accept or override escalation decision | Human may know scope better than agent |
| **Code review** | Recommended | Review the diff before commit | Quick sanity check (optional at Tier 0) |
| **Test failures** | Conditional | Investigate if agent can't resolve | Some regressions need human judgment |

##### Autonomy Configuration

| Setting | Tier 0 Value | Rationale |
|---------|-------------|-----------|
| Agent mode | **Autonomous** (after HITL confirmation) | Low risk, bounded scope, fast iteration — but only after human confirms the plan |
| Approval mode | **auto_edit** | Changes are small, self-contained, and spec-bounded |
| Tool access | **Full** (write, terminal, edit) | Agent needs to modify code and run tests |

##### Triggering Autonomous vs. Human-in-the-Loop

- **Default flow**: Agent receives task description → creates spec + blast radius → **presents plan to user** → user confirms → agent executes Build + Test autonomously → commits. The HITL gate is built into every Tier 0 invocation.
- **Enhanced HITL**: Configure approval mode to `approve_always` — agent will pause after each tool use for human approval. Useful when debugging critical production systems.

##### When to Override Default Autonomy

- **Production hotfix on critical system** → Switch to `approve_always` to review each change
- **Unfamiliar codebase** → Switch to interactive mode to understand agent reasoning
- **Security-sensitive code** → Review agent's fix before committing

#### 2.0.5 Adaptation Guide — Implementing Tier 0 with Any LLM/Tool

Tier 0 is the **simplest tier to implement** on any AI coding platform. It requires 3 capabilities: spec-file creation, code editing, and test execution, plus a human confirmation step.

##### Minimum Tool Capabilities Required

| Capability | Required? | Purpose |
|-----------|-----------|---------|
| File reading | ✅ Yes | Agent must read the affected source file |
| File writing/editing | ✅ Yes | Agent must modify the source file |
| File creation | ✅ Yes | Agent must create the spec file |
| Terminal/shell execution | ✅ Yes | Agent must run existing tests |
| Human interaction | ✅ Yes | Agent must present plan and wait for confirmation |
| Custom commands | ❌ Optional | Nice-to-have for workflow invocation |
| Context files | ❌ Optional | Project conventions can be provided in prompt |
| Sandboxing | ❌ Optional | Tier 0 scope is too small to warrant sandboxing |
| Hooks | ❌ Optional | No automated gate enforcement needed |
| Checkpointing | ❌ Optional | Single-step workflow doesn't need rollback |

##### How to Map PRAXIS Tier 0 to Any Tool

**Step 1: Provide the Agent Instructions**

Include in your system prompt or context file:

```
You are a bug-fix agent. Follow these rules:
1. Create a lightweight spec: what file changes, why, affected dependencies (blast radius)
2. PRESENT the spec to the user and WAIT for confirmation before writing any code
3. Only modify ONE file per task
4. Keep changes under 500 lines
5. Follow existing code style and conventions
6. Never hardcode secrets (API keys, passwords, tokens)
7. Validate/sanitize input at entry points
8. Don't log sensitive data (PII, credentials)
9. Run existing tests after your fix — all must pass
10. Use conventional commit format: fix(scope): SPEC-NNN — description
11. Mark the spec as completed when done
```

**Step 2: Implement the DoR Check**

Before executing, the agent should verify:
- Is this a single-file change? → If not, escalate
- Can the purpose be stated in 1 sentence? → If not, needs clarification
- Does it change any public API/schema? → If yes, escalate to Tier 1+

This can be a **prompt instruction** (behavioral) or a **pre-check script** (programmatic).

**Step 3: Implement the Build Step**

The agent reads the bug description, identifies the file, and applies the fix. On any platform that supports file editing (VS Code extensions, CLI tools, web IDEs), this is native.

**Step 4: Implement the Gate 7 Mini-Check**

Options for gate enforcement:

| Approach | Complexity | Reliability |
|----------|-----------|-------------|
| **Prompt instruction** | Low | Medium — agent may skip checks |
| **Post-edit script** | Medium | High — runs formatter/linter automatically |
| **Pre-commit hook** | Medium | High — blocks commit on failure |
| **CI pipeline** | High | Very High — catches everything |

Recommendation: Use a **pre-commit hook** that runs formatter + linter + secret scanner. This works with any LLM tool.

**Step 5: Implement the Test Step**

Have the agent run the project's test command:
- Python: `pytest` / `python -m pytest`
- JavaScript/TypeScript: `npm test` / `npx jest`
- Other: whatever the project uses

**Step 6: Implement the DoD Check**

A checklist the agent self-validates against. Can be:
- Part of the system prompt (agent checks internally)
- A separate validation prompt ("Verify these 8 criteria against your changes: ...")
- An automated script that checks compile status, formatter, test results

##### Example Adaptation: Claude (generic CLI)

```
# System prompt
You are a PRAXIS Tier 0 bug-fix agent. Rules:
1. Read the affected file, understand the bug, fix it
2. Single file only. Max 500 lines of changes.
3. Run `pytest` (or project test command) after fixing
4. Verify: compiles, formatted, tests pass, no secrets, input safe, no sensitive logs
5. Commit: fix(scope): description

# User prompt
Fix: {bug description}
File: {file path}
```

##### Example Adaptation: GitHub Copilot (VS Code)

```
# .github/copilot-instructions.md
When fixing bugs:
- Only modify the single file specified
- Keep changes under 500 lines
- Run existing tests after fix
- Use fix(scope): description for commits
- Never hardcode secrets
```

##### Example Adaptation: Cursor

```
# .cursorrules
- Bug fixes are single-file, max 500 lines
- Run tests after every fix
- Validate input at entry points
- No secrets in code, no PII in logs
- Conventional commits: fix(scope): description
```

##### Portability Proof

PRAXIS Tier 0 has been successfully implemented on:
- **Gemini CLI** — via TOML custom commands + GEMINI.md context
- **Google Antigravity** — via `.agents/rules/` + `.agents/workflows/`
- **Jules** — via `AGENTS.md` inline rules + task prompts
- **Gemini Code Assist** — via GEMINI.md context injection

Each uses different mechanisms to deliver the same behavioral contract. See the companion `praxis_gemini_doc.md` for exact Google ecosystem implementation details.

---

### 2.1 Tier 1 — Small

> **Scope**: Single feature, small enhancement, or bounded task
> **Max Files**: 3
> **Phases Active**: Plan → Build → Test → Review (4 of 10)
> **Phases Skipped**: Discover, Validate, Design, Retro
> **Typical Duration**: 30 minutes – 2 hours
> **Use Cases**: Add a new endpoint, implement a simple feature, add a UI component, refactor a module

#### 2.1.1 Tier Diagram

##### Mermaid Diagram

```mermaid
graph TD
    Start(["🎯 TIER 1 — SMALL<br/>Single feature, ≤3 files"])
    Start --> Classify{"Task Classification<br/>✓ ≤3 files?<br/>✓ No public contract change?<br/>✓ No new dependencies?"}

    Classify -->|FAIL| Escalate["⬆️ Escalate to Tier 2+"]
    Classify -->|PASS| Plan["STEP 1: PLAN<br/>👤 Backend or Frontend Dev<br/>━━━━━━━━━━━━━━━━<br/>• Create spec file (story-lite)<br/>• Define affected files<br/>• Write acceptance criteria<br/>• DoR L1 check"]

    Plan --> DoR{"DoR L1 Check<br/>✓ ≤3 files?<br/>✓ Clear purpose?<br/>✓ No contract changes?<br/>✓ Files identified?<br/>✓ ≥1 verifiable AC?"}

    DoR -->|FAIL| Escalate2["⬆️ Escalate to Tier 2+<br/>or refine spec"]
    DoR -->|PASS| Baseline["STEP 2: TEST BASELINE<br/>Run full project test suite<br/>━━━━━━━━━━━━━━━━<br/>• Record passing count<br/>• FAIL → STOP"]

    Baseline -->|FAIL| StopBaseline["🛑 STOP<br/>Fix pre-existing failures"]
    Baseline -->|PASS| Build["STEP 3: BUILD<br/>👤 Backend or Frontend Dev<br/>━━━━━━━━━━━━━━━━<br/>• Implement per spec<br/>• Follow architecture<br/>• ≤500 lines<br/>• Per-layer commits"]

    Build --> Gate7{"GATE 7 Check<br/>✓ Compiles, formatted?<br/>✓ Linter clean?<br/>✓ Input safe?<br/>✓ No secrets?<br/>✓ Full test suite passes?<br/>✓ ≤500 lines?"}

    Gate7 -->|FAIL| FixBuild["Fix Issues → Retry"]
    FixBuild --> Build
    Gate7 -->|PASS| Test["STEP 4: TEST<br/>👤 Test Engineer<br/>━━━━━━━━━━━━━━━━<br/>• Run full project tests<br/>• Add ≥1 new test<br/>• Verify coverage"]

    Test --> Gate8{"GATE 8<br/>✓ Full project test suite passes?<br/>✓ ≥1 test covers change?<br/>✓ No regressions?"}

    Gate8 -->|FAIL| FixTest["Fix → Retry"]
    FixTest --> Build
    Gate8 -->|PASS| Review["STEP 5: REVIEW (Lite)<br/>👤 Code Reviewer<br/>━━━━━━━━━━━━━━━━<br/>• Clean Code check<br/>• SOLID principles<br/>• Architecture compliance<br/>• Complexity check"]

    Review --> Gate9{"GATE 9 Lite<br/>✓ No High findings?<br/>✓ Architecture followed?"}

    Gate9 -->|FAIL| FixReview["Address findings → Retry"]
    FixReview --> Build
    Gate9 -->|PASS| DoD{"DoD L1 Check<br/>11 criteria"}

    DoD -->|PASS| Done(["✅ DONE<br/>Spec marked completed<br/>Commit + status update"])

    style Start fill:#339af0,color:#fff
    style Plan fill:#63e6be,color:#000
    style Build fill:#ff8787,color:#000
    style Test fill:#b197fc,color:#000
    style Review fill:#ff6b6b,color:#fff
    style Done fill:#51cf66,color:#000
    style Escalate fill:#ffa94d,color:#000
    style Escalate2 fill:#ffa94d,color:#000
```

##### ASCII Fallback

```
┌──────────────────────────────────────────────────────┐
│              🎯 TIER 1 — SMALL                       │
│       Single feature, ≤3 files, bounded task         │
└──────────────────────┬───────────────────────────────┘
                       │
              ┌────────┴────────┐
              │ Task Classify   │──FAIL──→ Escalate to Tier 2+
              └────────┬────────┘
                  PASS │
                       ▼
    ┌─────────────────────────────────────┐
    │  STEP 1: PLAN                       │
    │  Agent: Backend/Frontend Dev        │
    │  • Create spec file (story-lite)    │
    │  • Define affected files (≤3)       │
    │  • Write acceptance criteria        │
    │  Output: .gemini/specs/SPEC-NNN.md  │
    └─────────────────┬───────────────────┘
                      │
              ┌───────┴──────────┐
              │   DoR L1 Check   │──FAIL──→ Escalate/refine
              │   (5 criteria)   │
              └───────┬──────────┘
                 PASS │
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 2: TEST BASELINE              │
    │  Run full project test suite        │
    │  Record count (e.g., 142 passed)    │
    │  FAIL → STOP (do not proceed)       │
    └─────────────────┬───────────────────┘
                 PASS │
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 3: BUILD                      │
    │  Agent: Backend/Frontend Dev        │
    │  • Implement per spec               │
    │  • Follow project architecture      │
    │  • ≤500 lines, per-layer commits    │
    │  Output: Source code (≤3 files)      │
    └─────────────────┬───────────────────┘
                      │
              ┌───────┴──────────┐
              │  GATE 7 Check    │──FAIL──→ Fix & retry
              └───────┬──────────┘
                 PASS │
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 4: TEST                       │
    │  Agent: Test Engineer               │
    │  • Run full project tests           │
    │  • Add ≥1 new test for change       │
    │  • Verify coverage                  │
    │  Output: Test files + results       │
    └─────────────────┬───────────────────┘
                      │
              ┌───────┴──────────┐
              │   GATE 8         │──FAIL──→ Fix & retry
              └───────┬──────────┘
                 PASS │
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 5: REVIEW (Lite)              │
    │  Agent: Code Reviewer               │
    │  • Clean Code check                 │
    │  • SOLID principles                 │
    │  • Architecture compliance          │
    │  Output: code-review-{date}.md      │
    └─────────────────┬───────────────────┘
                      │
              ┌───────┴──────────┐
              │  GATE 9 Lite     │──FAIL──→ Address & retry
              └───────┬──────────┘
                 PASS │
                      ▼
              ┌───────────────────┐
              │  DoD L1 (11 crit) │
              └───────┬───────────┘
                      ▼
              ┌───────────────────┐
              │     ✅ DONE       │
              │ Spec completed    │
              └───────────────────┘
```

#### 2.1.2 Step-by-Step Detailed Explanation

##### Pre-Step: Task Classification

| Aspect | Detail |
|--------|--------|
| **Purpose** | Confirm the task fits Tier 1 scope before investing in planning |
| **Criteria** | ≤3 files affected, no public contract change, no new dependencies, no schema/DB changes, no new architecture components |
| **On PASS** | Proceed to Step 1 (Plan) |
| **On FAIL** | Escalate to Tier 2+ with recommendation |

##### Step 1: PLAN (Spec Creation)

| Aspect | Detail |
|--------|--------|
| **Agent** | Backend Developer or Frontend Developer (auto-selected by task type) |
| **Input** | Task description from user, project context |
| **Process** | (1) Determine next spec number (highest SPEC-NNN + 1) → (2) Fill story-lite template with: title, description, affected files (max 3), technical context, acceptance criteria (max 3, Given-When-Then), edge cases, security quick-check → (3) Run DoR L1 check against the completed spec |
| **Output** | Spec file at `.gemini/specs/SPEC-{NNN}.md` using the story-lite template |
| **Template** | `_praxis/templates/story-lite.md` — lightweight spec with: metadata, what/why, affected files, acceptance criteria, edge cases, security check, verification command, DoD checklist, escalation triggers |
| **DoR L1 Criteria** | (1) ≤3 files affected, (2) clear 1–2 sentence purpose, (3) no contract changes, (4) files identified beforehand, (5) ≥1 verifiable acceptance criterion |
| **Escalation triggers** | >3 files needed, public API/schema change, new dependency required, new architecture component needed |

##### Step 2: RUN FULL TEST SUITE BASELINE

| Aspect | Detail |
|--------|--------|
| **Purpose** | Establish a green baseline before writing any code |
| **Process** | Run the **full project test suite**. Record the count (e.g., "142 tests passed"). |
| **On PASS** | Proceed to Step 3 (Build) |
| **On FAIL** | **STOP — do not proceed.** Report pre-existing failures to the user. The baseline must be green before implementation begins. |

##### Step 3: BUILD (Implementation)

| Aspect | Detail |
|--------|--------|
| **Agent** | Backend Developer or Frontend Developer (same as Step 1) |
| **Input** | Spec file (SPEC-NNN.md), project architecture context, dev guidelines |
| **Process** | (1) Read spec for requirements and ACs → (2) Read project architecture for conventions → (3) Implement following project architecture pattern (Layered: Model→Repository→Service→Router; Component-based: Service→Hook→Component→Page; etc.) → (4) Per-layer mini-check: follows guidelines, SRP, input validation, error handling, no secrets → (5) Commit after each logical unit with conventional format → (6) Batch limit check: stop if >500 lines |
| **Output** | Source code changes across ≤3 files |
| **Quality criteria** | Compiles, formatted, linter clean (0 errors), type checker passes, CC ≤10, input validation at entry layer, parameterized queries only, no hardcoded secrets |
| **Batch limit** | ≤500 lines per invocation; if exceeded → split by layer and continue in next turn |
| **Commit convention** | `feat({scope}): {description}` or `fix({scope}): {description}` |

##### Gate 7 Check (Tier 1)

| Check | Pass Condition |
|-------|---------------|
| Compilation | Code compiles/interprets without errors |
| Formatting | Passes project formatter |
| Linting | Linter reports 0 errors (warnings tracked) |
| Input safety | Input validated/sanitized at entry points; parameterized queries; no eval/exec |
| Secrets | No hardcoded credentials |
| Batch limit | ≤500 lines of generated code |
| Logging | No sensitive data in logs |
| **Full test suite** | **Full project test suite passes (existing + new)** |

##### Step 4: TEST

| Aspect | Detail |
|--------|--------|
| **Agent** | Test Engineer |
| **Input** | Modified source files, spec acceptance criteria |
| **Process** | (1) Run existing test suite → verify all pass → (2) Add ≥1 new test covering the change → (3) Follow AAA pattern (Arrange-Act-Assert) → (4) Test naming: `test_{action}_{condition}_{expected_result}` → (5) Verify coverage: ≥1 test covers the new code path |
| **Output** | Test files (new/modified), test execution results |
| **Note** | Tier 1 requires at least 1 new test (unlike Tier 0 which only runs existing tests). Full coverage targets (≥80% line) are NOT enforced at Tier 1 — only at Tier 2+. |

##### Gate 8 (Tier 1)

| Check | Pass Condition |
|-------|---------------|
| Full project test suite | All previously-passing tests still pass (entire project) |
| New test | ≥1 test covers the change |
| No regressions | No test that was passing now fails |

##### Step 5: REVIEW (Lite)

| Aspect | Detail |
|--------|--------|
| **Agent** | Code Reviewer |
| **Input** | Source code changes, dev guidelines, project architecture |
| **Process** | (1) Clean Code analysis (function length, naming, DRY, dead code) → (2) SOLID principles (SRP focus for Tier 1) → (3) Architecture compliance (boundaries respected, dependency flow correct) → (4) Complexity check (CC ≤10, nesting ≤3, params ≤4) → (5) Efficiency & Resource review (unbounded queries, missing caching, polling vs events, O(n²+) on user data) → (6) Generate findings report with severity |
| **Output** | `_praxis-output/reviews/code-review-{YYYY-MM-DD}.md` |
| **Note** | Tier 1 review is Code Review only — Security, Accessibility, and Documentation reviews are optional at this tier (mandatory at Tier 2+) |
| **Severity levels** | High (blocks merge), Medium (should fix), Low (advisory) |

##### Gate 9 Lite

| Check | Pass Condition |
|-------|---------------|
| Code review | No High-severity findings |
| Architecture | No boundary violations |

##### DoD Level 1 Check

All 11 criteria from the Level 1 Definition of Done must be satisfied:

| # | Criterion | Verification |
|---|-----------|-------------|
| 1 | Compiles | Build succeeds |
| 2 | Formatted | Formatter reports clean |
| 3 | Full test suite passes | All tests (existing + new) green — full project suite |
| 4 | No secrets | No credentials in diff |
| 5 | Coverage | ≥1 test covers change |
| 6 | Linter clean | Zero linter errors |
| 7 | Input safe | Parameterized queries, no eval, validated inputs |
| 8 | No sensitive logs | No PII/credentials logged |
| 9 | [if AI] LLM output safe | LLM outputs validated before rendering/downstream |
| 10 | Efficient patterns | No polling where events available; caching for repeated reads |
| 11 | Spec completed | Spec file status set to `completed` |

#### 2.1.3 Execution Guide

##### Prerequisites

- Project is initialized with context files
- Task has been identified and can be described in 1–2 sentences
- Affected files are known (≤3)

##### How to Start

1. **Describe the task** in 1–2 sentences — e.g., "Add a `GET /api/users/{id}/preferences` endpoint that returns user preferences from the database"
2. **Invoke the spec-build workflow** — the Tier 1 entry point that creates a lightweight spec and implements it
3. The agent will:
   - Create a spec file from the story-lite template
   - Run DoR L1 check (if FAIL → escalate)
   - Implement the code following project architecture
   - Run Gate 7 checks
   - Add ≥1 test
   - Run Code Review

##### What to Expect Step-by-Step

| Step | What Happens | Duration |
|------|-------------|----------|
| Spec creation | Agent creates `SPEC-{NNN}.md` with ACs, files, edge cases | 1–3 min |
| DoR L1 | Agent validates 5 criteria. May ask for clarification. | Seconds |
| Test baseline | Run full project test suite — must be green before coding | Seconds–min |
| Implementation | Agent writes code layer-by-layer, commits per layer | 5–15 min |
| Gate 7 | Automated checks (compile, lint, format, secrets, full test suite) | Seconds–1 min |
| Testing | Agent runs full project tests + writes ≥1 new test | 3–5 min |
| Gate 8 | Verifies full project test suite passes | Seconds |
| Code Review | Code Reviewer agent checks quality, outputs report | 2–5 min |
| Gate 9 | Report reviewed for High-severity findings | Seconds |
| DoD L1 | Final 11-criteria checklist verified | Seconds |
| Completion | Spec marked `status: completed`, `status.yaml` updated | Seconds |

##### How to Continue After Completion

- Spec file in `.gemini/specs/` is archived with `status: completed`
- `status.yaml` is updated with the completed work
- If review found Medium/Low findings → address in follow-up Tier 0 tasks
- No retrospective is required at Tier 1

##### Troubleshooting

| Issue | Cause | Resolution |
|-------|-------|-----------|
| Escalation to Tier 2 | >3 files needed or contract change detected | Accept escalation; re-scope with planning brief |
| DoR fails "files identified" | Agent can't determine which files to modify | Provide explicit file paths in task description |
| Code review finds High findings | Architecture violation or security issue | Address finding, re-run build step |
| Tests fail | New code broke existing functionality | Debug regression; may indicate scope larger than Tier 1 |

#### 2.1.4 Human-in-the-Loop Analysis

Tier 1 is still **primarily autonomous** but adds a review step that may surface issues for human judgment.

##### Intervention Points

| Point | Type | Human Action | Why |
|-------|------|-------------|-----|
| **Task description** | Mandatory | Provide clear 1–2 sentence description | Agent needs intent |
| **DoR escalation** | Conditional | Accept or override | Human may know scope |
| **Spec review** | Recommended | Review the generated spec file before build | Catch misunderstandings early |
| **Code review findings** | Conditional | Review High-severity findings | May need design decisions |
| **Test adequacy** | Optional | Check if the 1+ test is meaningful | Agent might write trivial test |

##### Autonomy Configuration

| Setting | Tier 1 Value | Rationale |
|---------|-------------|-----------|
| Agent mode | **Autonomous** | Low complexity, bounded by spec |
| Approval mode | **auto_edit** | Changes are spec-bounded and small |
| Tool access | **Full** | Agent needs file editing + terminal |

##### Autonomous vs. Human-in-the-Loop

- **Autonomous (default)**: Full Tier 1 workflow runs without human interaction until completion. Human reviews the final result.
- **Human-in-the-loop**: Set approval mode to `approve_always`. Agent pauses after creating the spec (for review), after each build layer, and after code review. Recommended for:
  - Security-sensitive features
  - Unfamiliar domain logic
  - Junior developer oversight

#### 2.1.5 Adaptation Guide — Implementing Tier 1 with Any LLM/Tool

Tier 1 adds **planning** and **code review** to Tier 0's build+test. The tool must support spec-file creation and multi-step workflows.

##### Minimum Tool Capabilities Required

| Capability | Required? | Purpose |
|-----------|-----------|---------|
| File reading | ✅ Yes | Read existing code, project context |
| File writing/editing | ✅ Yes | Create spec, modify ≤3 source files |
| File creation | ✅ Yes | Create spec file and test files |
| Terminal/shell execution | ✅ Yes | Run tests, formatter, linter |
| Multi-turn conversation | ✅ Yes | Agent needs to plan → build → test → review sequentially |
| Custom commands | ⬜ Recommended | Invoke the spec-build workflow in one command |
| Context files | ⬜ Recommended | Project conventions, architecture, dev guidelines |
| Sandboxing | ❌ Optional | Small scope doesn't warrant sandboxing |
| Hooks | ❌ Optional | Pre-commit hook is useful but not required |
| Checkpointing | ❌ Optional | 4-step workflow rarely needs rollback |

##### How to Map PRAXIS Tier 1 to Any Tool

**1. Spec Template** → Provide the story-lite template as a reference in your context/system prompt. The agent fills it in before coding.

**2. DoR Check** → Add a prompt instruction: "Before coding, verify: ≤3 files, clear purpose, no contract changes, ≥1 testable AC." Any tool that supports multi-turn conversation can do this.

**3. Build** → Standard code editing. The key constraint is the **500-line batch limit** and **per-layer commits**. Enforce via prompt instructions or automated checks.

**4. Test** → Agent must be able to run tests AND create new test files. Requires terminal access.

**5. Code Review** → This can be:
  - A **separate agent prompt** ("You are a code reviewer. Review these files for Clean Code, SOLID, architecture compliance, CC ≤10...")
  - A **second turn** in the same conversation ("Now review your own code against these criteria...")
  - A **linter + static analysis tool** run (automated, tool-agnostic)
  - A **separate tool** (e.g., SonarQube, CodeClimate)

**6. DoD Check** → Same as Tier 0 but expanded to 11 criteria. Can be prompt-based or script-based.

##### Portability Pattern

```
Any LLM/Tool with:
  1. File read/write + terminal access
  2. Multi-turn conversation OR workflow automation
  3. Ability to follow a template (story-lite)

Can implement Tier 1 by:
  1. System prompt with story-lite template + DoR L1 + DoD L1
  2. Sequential prompt: Plan → Build → Test → Review
  3. Pre-commit hook for Gate 7 (formatter + linter)
  4. Manual or automated code review
```

---

### 2.2 Tier 2 — Medium

> **Scope**: Multi-file feature set with architecture considerations
> **Max Files**: 10
> **Phases Active**: Plan → Validate → Architect → Stories → Build → Test → Review (7 of 10)
> **Phases Skipped**: Discover only
> **Typical Duration**: Hours to 1–2 days
> **Use Cases**: Multi-endpoint feature, new module, feature with DB schema, cross-cutting concern

Tier 2 is the **first tier that activates the full governance system** — DoR/DoD checks use the complete criteria, stories carry an embedded **REASONS Canvas** (full inline at L2; standalone at L3/L4 — see §3.5), architecture readiness is scored, and all review agents participate.

#### 2.2.1 Tier Diagram

##### Mermaid Diagram

```mermaid
graph TD
    Start(["🎯 TIER 2 — MEDIUM<br/>Feature set, ≤10 files"])
    Start --> Plan["STEP 1: PLAN<br/>👤 Product Manager<br/>━━━━━━━━━━━━<br/>• Create product brief<br/>• Define FRs with ACs<br/>• Define NFRs<br/>• MoSCoW prioritization"]

    Plan --> Gate2{"GATE 2<br/>✓ All FRs have ACs?<br/>✓ NFRs measurable?<br/>✓ MoSCoW complete?"}

    Gate2 -->|FAIL| FixPlan["Refine requirements"]
    FixPlan --> Plan
    Gate2 -->|PASS| Validate["STEP 2: VALIDATE<br/>👤 Validator<br/>━━━━━━━━━━━━<br/>• Granularity check<br/>• INVEST + IEEE 830<br/>• Completeness<br/>• Conflict detection<br/>• What/Where/Why"]

    Validate --> Gate3{"GATE 3<br/>✓ All 5 checks PASS?"}

    Gate3 -->|FAIL| FixVal["Fix requirements<br/>→ Re-validate"]
    FixVal --> Plan
    Gate3 -->|PASS| Arch["STEP 3: ARCHITECT<br/>👤 Architect<br/>━━━━━━━━━━━━<br/>• System design<br/>• Component breakdown<br/>• Data model & APIs<br/>• NFR strategies<br/>• ADRs"]

    Arch --> Ready["STEP 4: READINESS<br/>👤 Architect<br/>━━━━━━━━━━━━<br/>• Score 7 dimensions<br/>• Weighted readiness %"]

    Ready --> Gate4{"GATE 4<br/>✓ Readiness ≥ 90%?"}

    Gate4 -->|FAIL| FixArch["Fill gaps → Re-score"]
    FixArch --> Arch
    Gate4 -->|PASS| Stories["STEP 5: STORIES<br/>👤 Scrum Master<br/>━━━━━━━━━━━━<br/>• Break into epics<br/>• Create STORY-NNN.md<br/>• REASONS Canvas<br/>• HITL approval (Gate 6)<br/>• Estimate effort"]

    Stories --> Gate6{"GATE 6<br/>✓ All reqs traced?<br/>✓ All stories estimated?<br/>✓ Sprint plan created?"}

    Gate6 -->|FAIL| FixStories["Refine stories"]
    FixStories --> Stories
    Gate6 -->|PASS| BuildLoop["STEP 6: BUILD (per story)<br/>👤 Backend/Frontend Dev<br/>━━━━━━━━━━━━<br/>• Implement from canvas §O Operations<br/>• Layer-by-layer per §S file map<br/>• Per-layer commits<br/>• ≤500 lines/story<br/>• Sync-not-Handoff on logic gaps"]

    BuildLoop --> Gate7{"GATE 7<br/>Full check per story"}

    Gate7 -->|FAIL| FixBuild["Fix → Retry"]
    FixBuild --> BuildLoop
    Gate7 -->|PASS| TestGen["STEP 7: TEST<br/>👤 Test Engineer<br/>━━━━━━━━━━━━<br/>• Test strategy<br/>• Generate unit tests (70%)<br/>• Integration tests (20%)<br/>• Coverage ≥80%/70%"]

    TestGen --> Gate8{"GATE 8<br/>✓ ≥80% line coverage?<br/>✓ ≥70% branch?<br/>✓ All pass?"}

    Gate8 -->|FAIL| FixTests["Add tests → Retry"]
    FixTests --> TestGen
    Gate8 -->|PASS| SecReview["STEP 8: REVIEW<br/>👤 Security Reviewer<br/>👤 Accessibility Checker<br/>👤 Doc Reviewer<br/>━━━━━━━━━━━━<br/>• 4-domain security<br/>• WCAG 2.2 AA<br/>• Documentation audit"]

    SecReview --> Gate9{"GATE 9<br/>✓ 0 Critical/High security?<br/>✓ 0 A/AA violations?<br/>✓ Docs complete?"}

    Gate9 -->|FAIL| Remediate["Remediate → Re-review"]
    Remediate --> BuildLoop
    Gate9 -->|PASS| Done(["✅ DONE<br/>All stories complete<br/>Checkpoint created"])

    style Start fill:#339af0,color:#fff
    style Plan fill:#63e6be,color:#000
    style Validate fill:#63e6be,color:#000
    style Arch fill:#ffd43b,color:#000
    style Ready fill:#ffd43b,color:#000
    style Stories fill:#ffa94d,color:#000
    style BuildLoop fill:#ff8787,color:#000
    style TestGen fill:#b197fc,color:#000
    style SecReview fill:#ff6b6b,color:#fff
    style Done fill:#51cf66,color:#000
```

##### ASCII Fallback

```
┌──────────────────────────────────────────────────────┐
│              🎯 TIER 2 — MEDIUM                      │
│         Feature set, ≤10 files, architecture         │
└──────────────────────┬───────────────────────────────┘
                       │
    ┌──────────────────┴──────────────────┐
    │  STEP 1: PLAN                       │
    │  Agent: Product Manager             │
    │  Output: product-brief.md           │
    └─────────────────┬───────────────────┘
              GATE 2  │  (FRs + ACs + NFRs)
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 2: VALIDATE                   │
    │  Agent: Validator (autonomous)      │
    │  5-step quality check               │
    │  Output: Annotated requirements     │
    └─────────────────┬───────────────────┘
              GATE 3  │  (INVEST, atomic, conflict-free)
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 3: ARCHITECT                  │
    │  Agent: Architect                   │
    │  Output: architecture.md + ADRs     │
    └─────────────────┬───────────────────┘
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 4: READINESS CHECK            │
    │  Agent: Architect                   │
    │  7-dimension scoring                │
    └─────────────────┬───────────────────┘
              GATE 4  │  (≥90% readiness)
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 5: STORIES                    │
    │  Agent: Scrum Master                │
    │  Output: STORY-NNN.md (with AI      │
    │  Implementation Specs) +            │
    │  sprint-plan.yaml                   │
    └─────────────────┬───────────────────┘
              GATE 6  │  (all traced, estimated)
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 6: BUILD (per story loop)     │
    │  Agent: Backend/Frontend Dev        │
    │  Layer-by-layer, ≤500 lines/story   │
    │  Output: Source code                │
    └─────────────────┬───────────────────┘
              GATE 7  │  (full check per story)
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 7: TEST                       │
    │  Agent: Test Engineer               │
    │  70% unit / 20% integration / 10% E2E│
    │  Output: Test suites + coverage     │
    └─────────────────┬───────────────────┘
              GATE 8  │  (≥80% line, ≥70% branch)
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 8: REVIEW                     │
    │  Agents: Security + A11y + Docs     │
    │  4-domain security, WCAG 2.2 AA    │
    │  Output: Review reports             │
    └─────────────────┬───────────────────┘
              GATE 9  │  (0 Critical/High, 0 A/AA)
                      ▼
              ┌───────────────────┐
              │     ✅ DONE       │
              └───────────────────┘
```

#### 2.2.2 Step-by-Step Detailed Explanation

##### Step 1: PLAN (Product Brief)

| Aspect | Detail |
|--------|--------|
| **Agent** | Product Manager |
| **Input** | User's feature description, project context, domain knowledge |
| **Process** | (1) Read project context and domain info → (2) Create product brief using `_praxis/templates/product-brief.md`: Problem Statement (2–3 sentences), Proposed Solution (2–3 sentences), Target Users, Key Features (3–8 items), Success Criteria, Out of Scope, Technical Considerations → (3) Define Functional Requirements (FR-NNN) with acceptance criteria in Given-When-Then → (4) Define Non-Functional Requirements (NFR-NNN) with measurable targets → (5) Apply MoSCoW prioritization (Must/Should/Could/Won't) |
| **Output** | `_praxis-output/planning/product-brief.md` (< 100 lines for Tier 2; escalate to PRD.md if scope exceeds) |
| **Template** | `_praxis/templates/product-brief.md` |
| **Quality** | Every FR has acceptance criteria; every NFR has measurable target (not "fast" but "< 200ms p95") |

##### Step 2: VALIDATE (Requirement Quality Gates)

| Aspect | Detail |
|--------|--------|
| **Agent** | Validator (always autonomous) |
| **Input** | Product brief or PRD from Step 1 |
| **Process** | 5-step validation pipeline: |
| | **Step 0 — Granularity**: Scan for compound requirements (connected by "and"/"or") → flag for splitting |
| | **Step 1 — INVEST + IEEE 830**: 9 criteria per requirement (Independent, Negotiable, Valuable, Estimable, Small, Testable, Unambiguous, Complete, Consistent) |
| | **Step 2 — Completeness**: List all entities → verify definitions; check happy/error/edge paths; verify NFR targets are measurable and dependencies identified |
| | **Step 2.1 — Conflict Resolution**: Cross-reference all requirements pairwise for contradictions, priority conflicts, ambiguous boundaries |
| | **Step 3 — What/Where/Why**: Every requirement must answer all three |
| **Output** | Validation results annotated on the requirements (PASS/FAIL per check with specifics) |
| **Gate 3 Criteria** | All 5 checks must PASS. On FAIL → specific failures listed with remediation guidance; returns to Plan for correction |

##### Step 3: ARCHITECT (System Design)

| Aspect | Detail |
|--------|--------|
| **Agent** | Architect |
| **Input** | Validated requirements (product brief/PRD), tech stack, project architecture context, knowledge base (JIT-loaded) |
| **Process** | (1) Read validated requirements and tech stack → (2) Consult knowledge base router for architecture style selection → (3) Create architecture document with: System Overview (diagram + components + data flow), Component Breakdown (responsibility, structure, dependencies, owned entities), Data Model (ER diagram, entities with fields/types/constraints/relationships/indexes), API Design (method, path, request/response schemas, auth, rate limit), Auth & Authorization (method, token lifecycle, RBAC/ABAC, roles matrix), NFR Strategies (per NFR: implementation strategy, tech choices, target, monitoring), Integration Points (external systems, methods, data formats), Technology Decisions (ADRs for significant choices) |
| **Output** | `_praxis-output/architecture/architecture.md` + `_praxis-output/architecture/adrs/ADR-{NNN}.md` |
| **Template** | `_praxis/templates/architecture.md` |
| **Knowledge base** | Router (`_praxis/guidelines/knowledge-base.md`) is always loaded; detailed catalogs (`architecture-styles-backend.md`, `design-patterns.md`, etc.) are loaded JIT as needed per decision point |

##### Step 4: READINESS CHECK

| Aspect | Detail |
|--------|--------|
| **Agent** | Architect |
| **Input** | Architecture document + validated requirements |
| **Process** | Score 7 dimensions against requirements coverage: |

| Dimension | Weight | What's Evaluated |
|-----------|--------|-----------------|
| Component Coverage | 20% | All features have a component owner |
| Data Model Completeness | 20% | All referenced entities fully defined |
| API Coverage | 20% | All required operations have endpoints |
| NFR Strategies | 15% | All NFRs have strategy with measurable targets |
| Integration Points | 10% | All external systems documented |
| Security Model | 10% | Auth + Authorization defined |
| Observability | 5% | Logging, monitoring, error tracking defined |

| **Output** | Readiness score (0–100%) + Gate 4 result |
| **Gate 4** | ≥90% → PASS (checkpoint created). <90% → FAIL (list gaps by weight, remediate, re-score) |

##### Step 5: STORIES (Epic Breakdown)

| Aspect | Detail |
|--------|--------|
| **Agent** | Scrum Master |
| **Input** | Validated requirements + architecture document |
| **Process** | (1) Identify epics (group related FRs) → (2) Break into stories (each story = 1–3 FRs, ≤3 endpoints OR ≤5 components, ≤500 lines estimated) → (3) Write story files using `_praxis/templates/story.md` with the full **REASONS Canvas** (R/E/A/S/O/N/Safeguards — see §3.5; embedded at L2, standalone at L3/L4): |
| | • **Data Model** — entity/field/type/constraints table |
| | • **API Contracts** — method/path/request/response JSON schemas, validation rules, error codes |
| | • **Business Logic** — pseudocode steps for service layer |
| | • **UI Components** — component names, props, state, behavior (if frontend) |
| | • **File Map** — exact file paths per architecture pattern |
| | • **Edge Cases** — scenarios with expected HTTP status codes |
| | (4) Verify requirement traceability (every FR → ≥1 story) → (5) Estimate effort (XS: <2h, S: 2–4h, M: 4–8h, L: 1–2d, XL: 2+d → split) → (6) Create sprint plan |
| **Output** | `_praxis-output/stories/epics/{epic-name}/STORY-{NNN}.md` (per story) + `_praxis-output/stories/sprint-plan.yaml` |
| **Gate 6** | All requirements traced to ≥1 story; all stories estimated; sprint plan created; no circular dependencies |

**Why REASONS Canvas matters**: The canvas eliminates hallucination by providing exact entity fields (§E), API contracts with JSON schemas + method-level Operations (§O), file paths (§S), and forbidden patterns / hard limits / edge-case error codes (§Safeguards). Without it, agents invent field names, fabricate API paths, and produce inconsistent error handling. With HITL Gate 6 approval as the binding signature (§3.12 HA-2), code regeneration after that point is autonomous within the canvas's bounds.

##### Step 6: BUILD (Per-Story Implementation)

| Aspect | Detail |
|--------|--------|
| **Agent** | Backend Developer and/or Frontend Developer (auto-selected per story type) |
| **Input** | Story file (STORY-NNN.md) with embedded REASONS Canvas (or `Canvas:` link to standalone canvas at L3/L4), architecture document, dev guidelines |
| **Process** | For each story in sprint order: **(0) Run full project test suite baseline + verify canvas approval** — record passing count; if any test fails before coding, STOP; if canvas `approved_by` is null, emit `CANVAS_NOT_APPROVED` and route back to Phase 6 → (1) Read canvas §R / §O / §Safeguards → (2) Read architecture for pattern → (3) Implement from canvas §O Operations layer-by-layer per §S file map: |
| | **Layered**: Model → Repository → Service → Controller/Router |
| | **Hexagonal**: Domain → Ports → UseCases → Adapters |
| | **Frontend**: Service → Hook → Component → Page → Styles |
| | (4) Per-layer: mini-check (SRP, input validation, error handling, no secrets) + commit → (5) Batch limit check (≤500 lines per story; if exceeded → split and continue next invocation) |
| **Blast Radius** | Each story documents affected dependencies in the story template. Code Reviewer verifies that no undocumented dependents are impacted. At L2+ the full Blast Radius section (dependents table + mitigation) is required. |
| **Output** | Production source code |
| **Gate 7** | Full check: compiles, formatter, linter (0 errors), type checker (strict), CC ≤10, ≤500 lines, architecture followed, input validation, no secrets, **full project test suite passes** (compared against Step 0 baseline — any regression is BLOCKING) |

##### Step 7: TEST

| Aspect | Detail |
|--------|--------|
| **Agent** | Test Engineer |
| **Input** | Source code, story acceptance criteria, QA guidelines |
| **Process** | (1) Create test strategy (risk classification, technique selection per ISTQB) → (2) Generate unit tests (70% of test effort): happy path, edge cases (null/empty/boundary), error handling; AAA pattern → (3) Generate integration tests (20%): request/response validation, auth, persistence → (4) Generate UI tests (10%, if frontend): rendering, interactions, state changes → (5) Verify coverage targets |
| **Output** | Test files in project test directories + coverage report |
| **Gate 8** | ≥80% line coverage, ≥70% branch coverage, **full project test suite passes**, acceptance criteria covered |
| **ISTQB Techniques** | High-risk: EP + BVA + Decision Table + ≥90% coverage; Medium: EP + BVA + ≥80%; Low: EP + ≥70% |

##### Step 8: REVIEW (Full Multi-Agent)

| Aspect | Detail |
|--------|--------|
| **Agents** | Security Reviewer + Accessibility Checker + Documentation Reviewer (all autonomous) |
| **Input** | Source code, test results, architecture, governance checklists |
| **Sub-Reviews** | |
| | **Security Review** (4 domains): OWASP Web A01–A10, [if AI] OWASP LLM LLM01–10, [if agentic] OWASP Agentic ASI01–10, NIST AI RMF governance |
| | **Accessibility Review**: Semantic HTML, ARIA, keyboard nav, color contrast (4.5:1 text, 3:1 UI), media alt-text, dynamic content announcements |
| | **Documentation Review**: Docstrings (Google/TSDoc), OpenAPI/Swagger, service contracts, README |
| | **Efficiency Review**: Unbounded queries, missing caching, polling vs events, O(n²+) on user-scaled data, idle resource retention. Severity controlled by `config.yaml → green_enforcement`: `enforce` = High severity (blocking, for greenfield), `advise` = Medium severity (advisory, for brownfield). |
| **Output** | `security-review-{date}.md`, `accessibility-review-{date}.md`, `doc-review-{date}.md` |
| **Gate 9** | Security: 0 Critical + 0 High; Accessibility: 0 Level A + 0 Level AA violations; Documentation: only Low findings |

#### 2.2.3 Execution Guide

##### Prerequisites

- Project initialized with context (tech stack, domain, architecture preferences)
- Feature set identified and describable
- For Tier 2, expect a multi-step process over several hours

##### How to Start

1. **Invoke the planning brief workflow** — describe your feature set to the Product Manager agent
2. The framework orchestrates the full 7-phase pipeline automatically
3. Each phase produces artifacts that feed the next

##### What to Expect Step-by-Step

| Step | What Happens | Duration | Human Action |
|------|-------------|----------|-------------|
| Plan | PM creates product brief with FRs/NFRs/MoSCoW | 5–15 min | Review and approve brief |
| Validate | Validator runs 5-step check autonomously | 2–5 min | Review validation results |
| Architect | Architect designs system with diagrams, APIs, data model | 10–30 min | Review and approve architecture |
| Readiness | Architect scores 7 dimensions | 2–5 min | Review gaps if <90% |
| Stories | Scrum Master creates stories with REASONS Canvas | 10–20 min | Review and approve canvases (binding Gate 6) + sprint plan |
| Build (×N) | Dev implements each story layer-by-layer | 15–30 min per story | Review code per story |
| Test | Test Engineer generates test suites | 10–20 min | Review coverage report |
| Review | 3 reviewers produce reports | 10–15 min | Review security/a11y findings |

##### Key Transition Points

| From → To | What Triggers Next | What to Check Before Proceeding |
|-----------|-------------------|-------------------------------|
| Plan → Validate | Gate 2 passes (FRs have ACs, NFRs measurable) | Requirements are clear and complete |
| Validate → Architect | Gate 3 passes (all 5 checks PASS) | No compound or conflicting requirements |
| Architect → Readiness | Architecture document complete | Diagrams and APIs are accurate |
| Readiness → Stories | Gate 4 passes (≥90%) | All gaps addressed |
| Stories → Build | Gate 6 passes (all traced, estimated, HITL canvas approval signed) | REASONS Canvas is complete and accurate (HA Skills met: Abstraction First, Intent Alignment, Iterative Review) |
| Build → Test | Gate 7 passes per story | Code follows architecture |
| Test → Review | Gate 8 passes (coverage targets met) | Tests are meaningful, not trivial |
| Review → Done | Gate 9 passes (0 Critical/High) | Findings are real, not false positives |

#### 2.2.4 Human-in-the-Loop Analysis

Tier 2 introduces **interactive mode** — human review at strategic decision points.

##### Intervention Points

| Step | Intervention | Type | Why |
|------|-------------|------|-----|
| Plan | Review product brief | **Mandatory** | Requirements shape everything downstream |
| Plan | Approve FRs and priorities | **Mandatory** | MoSCoW decisions are business decisions |
| Validate | Review validation results | **Recommended** | Some INVEST failures may be intentional trade-offs |
| Architect | Review architecture design | **Mandatory** | Architecture is the highest-leverage decision |
| Architect | Review ADRs | **Mandatory** | Trade-off decisions need business context |
| Readiness | Review gaps if <90% | **Conditional** | Must decide which gaps to address |
| Stories | Review and approve REASONS Canvas (binding Gate 6 signature) | **Required** | Canvas approval is the binding Gate 6 verdict — code regen runs autonomously within its bounds |
| Build | Review code per story | **Recommended** | Verify architecture compliance |
| Test | Review coverage adequacy | **Optional** | Coverage numbers don't guarantee test quality |
| Review | Review security findings | **Mandatory** | Final gate — must validate findings are real |
| Review | Review accessibility findings | **Mandatory** | WCAG compliance has legal implications |

##### Autonomy Configuration

| Agent | Mode | Override? |
|-------|------|----------|
| Product Manager | Interactive | No — always asks for requirements confirmation |
| Validator | Always Autonomous | No — technical validation doesn't need interaction |
| Architect | Interactive | No — architecture decisions need approval |
| Scrum Master | Interactive | Can set to autonomous for experienced teams |
| Backend/Frontend Dev | Always Autonomous | No — execute within spec boundaries |
| Test Engineer | Interactive at strategy → Autonomous at generation | Can be fully autonomous |
| Security Reviewer | Always Autonomous | Presents findings interactively (no autonomous remediation) |
| Accessibility Checker | Always Autonomous | Same pattern — report only |
| Documentation Reviewer | Interactive | Reports findings for review |

##### Approval Mode by Phase

| Phase | Approval Mode | Tool Access | Human Role |
|-------|--------------|-------------|-----------|
| Plan | `approve_always` | Read-only | Review every output |
| Validate | `approve_always` | Read-only | Review assessment |
| Architect | `approve_always` | Read + write artifacts | Approve design decisions |
| Stories | `auto_edit` | Read + write artifacts | Review sprint plan |
| Build | `auto_edit` | Full | Monitor progress |
| Test | `auto_edit` | Full | Review coverage |
| Review | `approve_always` | Read-only + report write | Final quality gate |

#### 2.2.5 Adaptation Guide — Implementing Tier 2 with Any LLM/Tool

Tier 2 is the **first tier requiring multi-agent orchestration** and **robust context management**. The tool must support structured prompting, context files, and ideally custom commands.

##### Minimum Tool Capabilities Required

| Capability | Required? | Purpose |
|-----------|-----------|---------|
| File reading/writing | ✅ Yes | Create and manage artifacts across phases |
| File creation | ✅ Yes | Spec files, story files, review reports, architecture docs |
| Terminal/shell | ✅ Yes | Run tests, formatter, linter, type checker |
| Multi-turn conversation | ✅ Yes | 8-step sequential workflow |
| Context files / system instructions | ✅ Yes | Architecture, guidelines, knowledge base must be loadable |
| Multi-agent or role-switching | ⬜ Recommended | Different agents per phase (PM, Architect, Dev, Tester, Reviewer) |
| Custom commands or workflows | ⬜ Recommended | Invoke phases by name |
| Approval/confirmation prompts | ⬜ Recommended | Human review at Plan, Architect, Review phases |
| Sandboxing | ⬜ Recommended | Build phase generates real code |
| Hooks / pre-commit | ⬜ Recommended | Gate 7 automation |
| Checkpointing | ⬜ Recommended | Rollback to last gate if issues found |

##### How to Map PRAXIS Tier 2 to Any Tool

**Multi-Agent Orchestration**: If your tool doesn't support multiple agents, simulate by **switching system prompts** per phase:

```
Phase 1 (Plan):    "You are a Product Manager. Create a product brief..."
Phase 2 (Validate): "You are a Requirements Validator. Run 5-step check..."
Phase 3 (Architect): "You are a Software Architect. Design the system..."
...
```

**Context Management**: Each phase reads its predecessor's output. Ensure:
- Artifacts are saved to known file paths
- Each phase prompt includes `@{predecessor_artifact}` or reads the file
- Total context per phase stays under 500 lines

**Quality Gates**: Implement as **validation prompts** between phases:
```
"Before proceeding to architecture, verify:
 - All FRs have Given-When-Then acceptance criteria
 - All NFRs have measurable targets
 - MoSCoW priorities assigned
 Report PASS or FAIL with specifics."
```

**Architecture Readiness Score**: Can be calculated by having the architect agent self-evaluate against 7 dimensions with weights, or by using a structured prompt that asks for coverage percentages.

**REASONS Canvas**: The key anti-hallucination feature. Include the canvas template (`reasons-canvas.md` for L3/L4 standalone, `story.md` for L2 embedded, `story-lite.md` for L0/L1 slim) in your system prompt and require agents to fill in §E Entities, §S Structure, §O Operations, and §Safeguards before coding. Enforce HA-1 Abstraction-First ordering (E and S must be complete before O). This works with ANY LLM.

##### Minimal Tier 2 Implementation Checklist

- [ ] Product brief template available as context
- [ ] Validation criteria (INVEST + IEEE 830) in system prompt
- [ ] Architecture template available as context
- [ ] Story / canvas template with REASONS sections (R/E/A/S/O/N/Safeguards) available
- [ ] Dev guidelines (coding standards, batch limits) in system prompt
- [ ] QA guidelines (ISTQB techniques, coverage targets) in system prompt
- [ ] Security review checklist (at minimum OWASP Web Top 10) available
- [ ] Pre-commit hook for Gate 7 (formatter + linter + type checker)
- [ ] Artifact naming convention documented
- [ ] Human review points identified and enforced

---

### 2.3 Tier 3 — Large

> **Scope**: Full system increment requiring all 10 phases
> **Max Files**: 40
> **Phases Active**: All 10 — Discover → Plan → Validate → Architect → Design → Stories → Build → Test → Review → Retro
> **Phases Skipped**: None
> **Typical Duration**: 1–2 weeks (multi-sprint)
> **Use Cases**: New system module, major feature with UX, multi-service integration, significant architecture change

Tier 3 is the **first tier that activates the complete PRAXIS pipeline** — all 16 agents participate, all 10 phases run, and the full governance system (DoR/DoD, 4-domain security, WCAG, DORA alignment) is enforced.

#### 2.3.1 Tier Diagram

##### Mermaid Diagram

```mermaid
graph TD
    Start(["🎯 TIER 3 — LARGE<br/>System increment, ≤40 files, all 10 phases"])
    Start --> Discover["PHASE 1: DISCOVER<br/>👤 Analyst<br/>━━━━━━━━━━━━<br/>• Market research<br/>• Brainstorm (8 techniques)<br/>• Domain research<br/>• Ubiquitous language"]

    Discover --> Gate1{"GATE 1<br/>✓ Problem articulated?<br/>✓ Users identified?<br/>✓ Competitors mapped?"}

    Gate1 -->|PASS| Plan["PHASE 2: PLAN<br/>👤 Product Manager<br/>━━━━━━━━━━━━<br/>• Full PRD (FR-NNN, NFR-NNN)<br/>• PRFAQ (optional)<br/>• MoSCoW + Success Metrics<br/>• Fairness/Bias section"]

    Plan --> Gate2{"GATE 2<br/>✓ FRs with ACs?<br/>✓ NFRs measurable?<br/>✓ Success metrics?"}

    Gate2 -->|PASS| Validate["PHASE 3: VALIDATE<br/>👤 Validator<br/>━━━━━━━━━━━━<br/>• 5-step quality check<br/>• INVEST + IEEE 830<br/>• Conflict resolution"]

    Validate --> Gate3{"GATE 3<br/>✓ All 5 checks PASS?"}

    Gate3 -->|PASS| Architect["PHASE 4: ARCHITECT<br/>👤 Architect<br/>━━━━━━━━━━━━<br/>• Full system design<br/>• Data model + APIs<br/>• NFR strategies<br/>• ADRs + readiness ≥90%"]

    Architect --> Gate4{"GATE 4<br/>✓ Readiness ≥ 90%?"}

    Gate4 -->|PASS| Design["PHASE 5: DESIGN<br/>👤 UX Designer<br/>━━━━━━━━━━━━<br/>• User flows per feature<br/>• Wireframes (verbal)<br/>• WCAG 2.2 AA planning<br/>• Design tokens"]

    Design --> Gate5{"GATE 5<br/>✓ All features have flows?<br/>✓ WCAG documented?<br/>✓ States covered?"}

    Gate5 -->|PASS| Stories["PHASE 6: STORIES<br/>👤 Scrum Master<br/>━━━━━━━━━━━━<br/>• Epic breakdown<br/>• STORY-NNN with REASONS Canvas<br/>• HITL approval (binding Gate 6)<br/>• Sprint planning<br/>• Dependency graph"]

    Stories --> Gate6{"GATE 6<br/>✓ All traced?<br/>✓ All estimated?<br/>✓ Sprint plan?"}

    Gate6 -->|PASS| Build["PHASE 7: BUILD<br/>👤 Backend + Frontend Dev<br/>━━━━━━━━━━━━<br/>• Per-story, per-layer<br/>• ≤500 lines/story<br/>• Code review per story"]

    Build --> Gate7{"GATE 7<br/>Full check per story"}

    Gate7 -->|PASS| Test["PHASE 8: TEST<br/>👤 Test Engineer<br/>━━━━━━━━━━━━<br/>• Strategy + generation<br/>• Unit/Integration/E2E<br/>• Gherkin scenarios<br/>• ≥80%/70% coverage"]

    Test --> Gate8{"GATE 8<br/>✓ Coverage met?<br/>✓ All pass?"}

    Gate8 -->|PASS| Review["PHASE 9: REVIEW<br/>👤 Security + A11y + Docs<br/>━━━━━━━━━━━━<br/>• 4-domain security<br/>• WCAG 2.2 AA audit<br/>• Documentation audit<br/>• Code review (full)"]

    Review --> Gate9{"GATE 9<br/>✓ 0 Critical/High?<br/>✓ 0 A/AA violations?"}

    Gate9 -->|PASS| Retro["PHASE 10: RETRO<br/>👤 Process Analyst<br/>━━━━━━━━━━━━<br/>• Sprint metrics<br/>• What went well/improve<br/>• Action items<br/>• Canvas-churn report<br/>• Process adjustments"]

    Retro --> Gate10{"GATE 10<br/>✓ Retro created?<br/>✓ Actions assigned?"}

    Gate10 -->|PASS| Done(["✅ DONE<br/>Full pipeline complete"])

    Gate1 -->|FAIL| FixD["More research needed"]
    Gate2 -->|FAIL| FixP["Refine requirements"]
    Gate3 -->|FAIL| FixV["Fix & re-validate"]
    Gate4 -->|FAIL| FixA["Address gaps"]
    Gate5 -->|FAIL| FixDE["Complete designs"]
    Gate6 -->|FAIL| FixS["Refine stories"]
    Gate7 -->|FAIL| FixB["Fix code issues"]
    Gate8 -->|FAIL| FixT["Add tests"]
    Gate9 -->|FAIL| FixR["Remediate findings"]

    style Start fill:#339af0,color:#fff
    style Discover fill:#74c0fc,color:#000
    style Plan fill:#63e6be,color:#000
    style Validate fill:#63e6be,color:#000
    style Architect fill:#ffd43b,color:#000
    style Design fill:#ffd43b,color:#000
    style Stories fill:#ffa94d,color:#000
    style Build fill:#ff8787,color:#000
    style Test fill:#b197fc,color:#000
    style Review fill:#ff6b6b,color:#fff
    style Retro fill:#868e96,color:#fff
    style Done fill:#51cf66,color:#000
```

##### ASCII Fallback

```
┌──────────────────────────────────────────────────────────────┐
│                    🎯 TIER 3 — LARGE                         │
│         System increment, ≤40 files, all 10 phases           │
└────────────────────────────┬─────────────────────────────────┘
                             │
    ┌────────────────────────┴────────────────────────┐
    │  PHASE 1: DISCOVER — Agent: Analyst             │
    │  • Market/domain research, brainstorm, users    │
    │  Output: research-brief.md                      │
    └────────────────────────┬────────────────────────┘
                     GATE 1  │
    ┌────────────────────────┴────────────────────────┐
    │  PHASE 2: PLAN — Agent: Product Manager         │
    │  • Full PRD (FR-NNN, NFR-NNN, MoSCoW)          │
    │  Output: PRD.md                                 │
    └────────────────────────┬────────────────────────┘
                     GATE 2  │
    ┌────────────────────────┴────────────────────────┐
    │  PHASE 3: VALIDATE — Agent: Validator           │
    │  • 5-step requirement quality check             │
    │  Output: Annotated PRD                          │
    └────────────────────────┬────────────────────────┘
                     GATE 3  │
    ┌────────────────────────┴────────────────────────┐
    │  PHASE 4: ARCHITECT — Agent: Architect          │
    │  • System design + ADRs + readiness ≥90%        │
    │  Output: architecture.md, ADR-NNN.md            │
    └────────────────────────┬────────────────────────┘
                     GATE 4  │
    ┌────────────────────────┴────────────────────────┐
    │  PHASE 5: DESIGN — Agent: UX Designer           │
    │  • User flows, wireframes, WCAG, design tokens  │
    │  Output: ux-design.md                           │
    └────────────────────────┬────────────────────────┘
                     GATE 5  │
    ┌────────────────────────┴────────────────────────┐
    │  PHASE 6: STORIES — Agent: Scrum Master         │
    │  • Epics → STORY-NNN.md with REASONS Canvas    │
    │  Output: story files + sprint-plan.yaml         │
    └────────────────────────┬────────────────────────┘
                     GATE 6  │
    ┌────────────────────────┴────────────────────────┐
    │  PHASE 7: BUILD — Agents: Backend + Frontend Dev│
    │  • Per-story, per-layer, ≤500 lines             │
    │  Output: Production source code                 │
    └────────────────────────┬────────────────────────┘
                     GATE 7  │ (per story)
    ┌────────────────────────┴────────────────────────┐
    │  PHASE 8: TEST — Agent: Test Engineer           │
    │  • Strategy + unit/integration/E2E + Gherkin    │
    │  Output: Test suites + coverage report          │
    └────────────────────────┬────────────────────────┘
                     GATE 8  │
    ┌────────────────────────┴────────────────────────┐
    │  PHASE 9: REVIEW — Security + A11y + Docs       │
    │  • 4-domain security, WCAG AA, documentation    │
    │  Output: Review reports                         │
    └────────────────────────┬────────────────────────┘
                     GATE 9  │
    ┌────────────────────────┴────────────────────────┐
    │  PHASE 10: RETRO — Agent: Process Analyst       │
    │  • Metrics, learnings, action items             │
    │  Output: retro-sprint-N.md                      │
    └────────────────────────┬────────────────────────┘
                     GATE 10 │
                             ▼
                    ┌────────────────┐
                    │    ✅ DONE     │
                    └────────────────┘
```

#### 2.3.2 Step-by-Step Detailed Explanation

Tier 3 activates all 10 phases documented in Section 1.6. Here we detail the **additional capabilities** that Tier 3 activates beyond Tier 2:

##### Phase 1: DISCOVER (New at Tier 3)

| Aspect | Detail |
|--------|--------|
| **Agent** | Analyst |
| **Workflows** | Three discovery workflows available: |
| | **Brainstorm**: 8 ideation techniques — Problem Reversal, SCAMPER, Five Whys, Mind Mapping, Analogous Domains, Constraint Removal, User Journey Mapping, Impact/Effort Matrix → synthesize top 3 ideas |
| | **Market Research**: Define problem space → identify 2–3 target user segments → analyze competitive landscape (direct + indirect, ≥3 competitors) → identify market gaps → assess opportunities |
| | **Domain Research**: Identify domain boundaries → extract ubiquitous language (Term, Definition, Code name, Example table) → map entities & relationships → document business rules → identify domain events → define bounded contexts |
| **Output** | `_praxis-output/discovery/research-brief.md` (< 150 lines), updates to domain context |
| **Gate 1** | Problem articulated with target users; competitive landscape mapped (≥3 competitors); market gaps identified |

##### Phase 2: PLAN (Expanded at Tier 3)

| Tier 3 Addition | Detail |
|-----------------|--------|
| **PRFAQ option** | For strategic features, can use Amazon's "Working Backwards" approach: Press Release (customer perspective) → External FAQ (5–10 customer questions) → Internal FAQ (5–10 stakeholder questions) |
| **Full PRD** | Uses `_praxis/templates/prd.md` instead of product-brief.md. Includes: Executive Summary, FR-NNN (with GWT acceptance criteria), NFR-NNN (with measurable targets per category), User Stories, MoSCoW, Out of Scope, Success Metrics, Fairness & Bias Considerations, Dependencies & Assumptions |
| **Output** | `_praxis-output/planning/PRD.md` (~400 lines) |

##### Phase 5: DESIGN (New at Tier 3)

| Aspect | Detail |
|--------|--------|
| **Agent** | UX Designer |
| **Input** | PRD + Architecture document |
| **Process** | For each user-facing feature: (1) User Flow (numbered steps, decision points, entry/exit) → (2) Page Layout (zones, navigation, hierarchy — verbal wireframes) → (3) Interaction Patterns (hover, click, validation, confirmations) → (4) State Variations (empty/loading/error/populated/disabled for each view) → (5) Responsive behavior (desktop/tablet/mobile breakpoints) |
| **WCAG Planning** | Semantic HTML requirements, ARIA patterns, keyboard navigation plan, color contrast targets (4.5:1 text, 3:1 UI), media alt-text requirements, dynamic content announcement strategy |
| **Design Tokens** | Colors, typography, spacing, breakpoints — established for consistency |
| **Output** | `_praxis-output/design/ux-design.md` |
| **Gate 5** | All PRD features have user flows; state variations defined; WCAG compliance documented; responsive behavior defined |

##### Phase 8: TEST (Expanded at Tier 3)

| Tier 3 Addition | Detail |
|-----------------|--------|
| **Test Strategy** | Full test strategy document: test pyramid allocation (70/20/10), risk classification per component, ISTQB technique selection, coverage targets, tool recommendations |
| **Gherkin Scenarios** | BDD-style Given-When-Then feature files generated from story acceptance criteria using domain language |
| **Test Data Catalog** | Factory functions or fixture files with valid datasets, edge cases (empty/max/unicode/special chars/boundary), relationship models, null/undefined handling |

##### Phase 10: RETRO (New at Tier 3)

| Aspect | Detail |
|--------|--------|
| **Agent** | Process Analyst |
| **Process** | (1) Gather metrics (planned vs. completed stories, velocity, cycle time, gates passed/failed, finding trends) → (2) What went well (patterns, clean implementations, smooth phases) → (3) What could improve (friction, recurring issues, bottlenecks, estimation accuracy) → (4) Action items (owner, priority: do now / next sprint / backlog, done-when criteria) → (5) Process adjustments (workflow modifications, guideline updates, template improvements) |
| **Output** | `_praxis-output/retro/retro-sprint-{N}.md` |
| **Gate 10** | Retrospective created, metrics included, action items assigned with owners |
| **Feeds next cycle** | Retro learnings inform the next sprint's planning phase |

##### All other phases (3, 4, 6, 7, 9)

These phases operate the same as documented in Tier 2 (Section 2.2.2), with no additional changes at Tier 3. The key difference is that Tier 3 adds Discover, Design, and Retro — turning the 7-phase Tier 2 pipeline into the complete 10-phase pipeline.

**Inherited quality mechanisms (from Tier 2):**
- **Step 0 Test Baseline**: Every story begins with a full project test suite run before any code changes. Pre-existing failures block the build.
- **Gate 7 per story**: Each story independently passes Gate 7 (9 checks including full test suite passes compared against baseline). No story proceeds to Test until Gate 7 passes.
- **Gate 8 after all stories**: Full test suite runs again with ≥80% line / ≥70% branch coverage targets.
- **Gate 9 full 4-domain review**: Security (OWASP Web + LLM + Agentic + NIST), Accessibility (WCAG 2.2 AA), Documentation, Efficiency.
- **Blast Radius**: Each story documents affected dependencies; Code Reviewer verifies no undocumented impact (full Blast Radius section with dependents table at L2+).
- **green_enforcement**: `config.yaml → green_enforcement` controls efficiency finding severity — `enforce` (blocking) or `advise` (advisory).

**Per-story gate sequence at Tier 3**: Since Tier 3 has more stories (5–15+), it is critical that each story independently clears Gate 7 before the next story begins. The sequence is: Story 1 → Gate 7 → Story 2 → Gate 7 → … → Story N → Gate 7 → Gate 8 (collective) → Gate 9 (collective).

#### 2.3.3 Execution Guide

##### Prerequisites

- Project initialization complete (`/project:setup` + `/project:verify`)
- Stakeholder buy-in for the initiative
- Domain knowledge available (SMEs or documentation)
- Team ready for multi-sprint commitment

##### How to Start

1. **Begin with Discovery** — invoke the research workflow to explore the problem space
2. The framework guides you through all 10 phases sequentially
3. Each phase's Gate must pass before proceeding
4. Expect the process to span multiple days or sprints

##### Recommended Execution Sequence

| Day/Sprint | Phases | Focus |
|-----------|--------|-------|
| Day 1 | Discover + Plan | Understand problem, define requirements |
| Day 1–2 | Validate + Architect + Design | Quality-check requirements, design system, plan UX |
| Day 2–3 | Stories | Break into implementable units with REASONS Canvas + HITL approval |
| Days 3–N | Build + Test (per sprint) | Implement stories iteratively, test each |
| Final | Review + Retro | Multi-domain review, capture learnings |

##### What to Expect: Phase Transitions

Each gate is a decision point. Typical scenarios:

| Gate | Common Outcome | If FAIL |
|------|---------------|---------|
| Gate 1 (Discover) | PASS with minor refinements | Need more market data or user research |
| Gate 2 (Plan) | PASS after 1–2 requirement refinement rounds | NFRs lack measurable targets → add p95 latency, uptime SLA |
| Gate 3 (Validate) | Usually 1–3 compound requirements found → split | Conflicting requirements must be resolved with stakeholder input |
| Gate 4 (Architect) | First pass often 70–85% → iterate to ≥90% | Usually missing observability or security model details |
| Gate 5 (Design) | PASS with state variation additions | Missing error states or mobile responsive behavior |
| Gate 6 (Stories) | PASS after dependency ordering | Orphan requirements (not traced) → add missing stories |
| Gate 7 (Build) | Per-story; usually passes after formatting | Architecture violations → refactor to correct layer |
| Gate 8 (Test) | Coverage gaps in error paths → add tests | Integration tests often need more attention |
| Gate 9 (Review) | Medium/Low findings common; Critical/High rare | Auth/authz issues, missing input validation → fix and re-review |
| Gate 10 (Retro) | Always passes (informational) | Action items must have assigned owners |

#### 2.3.4 Human-in-the-Loop Analysis

Tier 3 is **interactive by default** — human oversight at every strategic decision.

##### Intervention Matrix

| Phase | Human Role | Intervention Type | Key Decision |
|-------|-----------|------------------|-------------|
| Discover | **Guide research direction** | Mandatory | Which problem to solve, which users to target |
| Plan | **Approve requirements** | Mandatory | Feature scope, priorities, success metrics |
| Validate | **Resolve conflicts** | Conditional | Some conflicts need business trade-off decisions |
| Architect | **Approve architecture** | Mandatory | Technology choices, trade-offs, ADR decisions |
| Design | **Review UX flows** | Mandatory | User experience is subjective — needs human judgment |
| Stories | **Review sprint plan** | Recommended | Verify story dependencies and sprint balance |
| Build | **Monitor progress** | Optional | Can intervene if agent makes unexpected decisions |
| Test | **Review test strategy** | Recommended | Validate risk classification and technique selection |
| Review | **Act on findings** | Mandatory | Security/accessibility findings require human remediation decisions |
| Retro | **Validate learnings** | Mandatory | Action items need human ownership and commitment |

##### Autonomous Execution Zones

Even in Tier 3's interactive mode, certain agents remain autonomous:

| Agent | Mode | Reasoning |
|-------|------|-----------|
| Validator | Autonomous | Technical validation — no judgment needed |
| Backend Dev | Autonomous within canvas bounds | Implementing per approved REASONS Canvas (§O Operations + §Safeguards) |
| Frontend Dev | Autonomous within story scope | Same |
| Code Reviewer | Autonomous (report only) | Produces findings — doesn't remediate |
| Security Reviewer | Autonomous (report only) | Same |
| Accessibility Checker | Autonomous (report only) | Same |

**Key distinction**: "Autonomous" means the agent executes without asking permission. It does NOT mean unreviewed. All outputs are reviewed at gate checkpoints.

##### Can Tier 3 Run Fully Autonomous?

**Not recommended.** Tier 3 involves strategic decisions (which problem to solve, architecture trade-offs, UX flows) that benefit from human judgment. However, for experienced teams with established conventions, you CAN:

1. Set all phases to `auto_edit` mode
2. Review only at Gate 9 (final quality gate)
3. Run Retro interactively to capture learnings

This "semi-autonomous" mode is suitable when repeating a well-known pattern (e.g., building a standard CRUD module in an existing system).

#### 2.3.5 Adaptation Guide — Implementing Tier 3 with Any LLM/Tool

Tier 3 requires the **full multi-agent orchestration pipeline** with 10 phases, 16 agents, and complete governance.

##### Minimum Tool Capabilities Required

| Capability | Required? | Purpose |
|-----------|-----------|---------|
| File read/write/create | ✅ Yes | Manage all artifacts across 10 phases |
| Terminal/shell | ✅ Yes | Tests, formatting, linting, builds |
| Multi-turn / long conversation | ✅ Yes | 10 sequential phases in one project |
| Context files / knowledge base | ✅ Yes | Architecture, guidelines, governance, templates |
| Multi-agent support | ✅ Yes | 16 different agents with distinct roles |
| Custom commands / workflows | ✅ Yes | Phase invocation, gate checks |
| Approval / interactive prompts | ✅ Yes | Human review at 6+ phases |
| Sandboxing | ⬜ Recommended | Build phase isolation |
| Hooks / automation | ⬜ Recommended | Gate automation, audit logging |
| Checkpointing / rollback | ⬜ Recommended | Rollback to last passing gate |
| Session persistence | ⬜ Recommended | Project spans multiple sessions |

##### Multi-Agent Implementation Strategies

If your tool doesn't natively support multiple agents, you have three options:

**Option A: Sequential System Prompt Switching** (Works with any LLM)
```
Session 1: "You are an Analyst agent..." → Discover phase
Session 2: "You are a Product Manager..." → Plan phase
Session 3: "You are a Validator..." → Validate phase
...
```
Context is passed via artifact files between sessions.

**Option B: Single Agent with Role Instructions** (Simpler but less precise)
```
"You are a PRAXIS development agent. For the current phase ({phase}),
adopt the role of {agent} and follow these specific instructions: ..."
```
Less ideal because switching roles mid-conversation can cause behavior bleed.

**Option C: Orchestrator Pattern** (Most sophisticated, but NOT how PRAXIS v1.1 does it)
Use a meta-agent (Orchestrator) that delegates to specialized sub-agents:
```
Orchestrator → Determines current phase → Invokes phase-specific agent
                                          → Collects output → Validates gate
                                          → Proceeds or blocks
```
This is the canonical "orchestrator-as-prompt" pattern. Many AI-development frameworks adopt it.

> **PRAXIS v1.1 deliberately does NOT use this pattern.** The orchestrator-as-prompt approach has known problems: the LLM hallucinates routing decisions, drifts from its role under load, and burns tokens deciding things that should be a pure lookup. PRAXIS v1.1 replaces the orchestrator agent with a **State Engine** — deterministic table-lookup routing in `_praxis/governance/orchestration-rules.md` (see §3.11). If you are adapting PRAXIS to a tool that lacks deterministic-routing primitives (no TOML/hook system), Option C is a reasonable fallback — but accept the antipattern's limitations and ensure the orchestrator's prompt loads `orchestration-rules.md` §2 as authoritative routing logic so it behaves as close to a deterministic lookup as a prompt-driven loop allows.

##### Context Management at Scale

With 10 phases producing artifacts, context management becomes critical:

| Strategy | How | When |
|----------|-----|------|
| **Artifact-based** | Each phase reads predecessor's file, not conversation history | Default for all tools |
| **JIT loading** | Only load guidelines relevant to current phase/decision | Essential above ~5K context |
| **Summarization** | Compress previous phase outputs to key decisions | When context window is limited |
| **File-based routing** | A knowledge-base router file points to detailed catalogs | Recommended for architecture decisions |

##### Key Adaptation Challenges at Tier 3

| Challenge | Solution |
|-----------|---------|
| **10-phase state tracking** | Maintain a `status.yaml` equivalent — track phase completion, gate results, artifacts |
| **Quality gate enforcement** | Implement gates as validation prompts or automated scripts between phases |
| **Architecture readiness scoring** | Use structured prompts with dimension weights — works with any LLM |
| **Retrospective** | Can be a human-only activity if the tool doesn't support reflection |
| **Audit trail** | Log phase completions, gate results, and decision rationale to files |

---

### 2.4 Tier 4 — Enterprise

> **Scope**: Full product development with multi-sprint cycles
> **Max Files**: Unlimited (>40)
> **Phases Active**: All 10 + sprint cycling + performance/contract testing + course correction
> **Phases Skipped**: None
> **Typical Duration**: Weeks to months
> **Use Cases**: Greenfield product, platform rebuild, multi-service system, enterprise product launch

Tier 4 extends Tier 3 with: strategic planning (PRFAQ), multi-sprint management, performance testing, contract testing, mid-sprint course correction, and scheduled maintenance.

#### 2.4.1 Tier Diagram

##### Mermaid Diagram

```mermaid
graph TD
    Start(["🎯 TIER 4 — ENTERPRISE<br/>Full product, >40 files, multi-sprint"])

    Start --> PRFAQ["PHASE 0: STRATEGIC BRIEF<br/>👤 Product Manager<br/>━━━━━━━━━━━━<br/>• Press Release (customer POV)<br/>• External FAQ (5-10 Q&A)<br/>• Internal FAQ (5-10 Q&A)<br/>• Working Backwards method"]

    PRFAQ --> Discover["PHASE 1: DISCOVER<br/>👤 Analyst<br/>━━━━━━━━━━━━<br/>• Full market research<br/>• Domain deep dive<br/>• Brainstorm + top 3 ideas"]

    Discover --> Plan["PHASE 2: PLAN<br/>👤 Product Manager<br/>━━━━━━━━━━━━<br/>• Comprehensive PRD<br/>• FR/NFR/MoSCoW/Metrics<br/>• Fairness & Bias analysis"]

    Plan --> Validate["PHASE 3: VALIDATE<br/>👤 Validator"]
    Validate --> Architect["PHASE 4: ARCHITECT<br/>👤 Architect"]
    Architect --> Design["PHASE 5: DESIGN<br/>👤 UX Designer"]

    Design --> Stories["PHASE 6: STORIES<br/>👤 Scrum Master<br/>━━━━━━━━━━━━<br/>• Multi-sprint planning<br/>• Dependency graph<br/>• Sprint balancing"]

    Stories --> SprintLoop{{"SPRINT CYCLE<br/>(repeat per sprint)"}}

    SprintLoop --> Build["PHASE 7: BUILD<br/>👤 Backend + Frontend Dev"]
    Build --> Test["PHASE 8: TEST<br/>👤 Test Engineer<br/>━━━━━━━━━━━━<br/>• + Performance testing<br/>• + Contract testing<br/>• + Test data catalog"]

    Test --> Review["PHASE 9: REVIEW<br/>👤 All Reviewers<br/>━━━━━━━━━━━━<br/>• Full 4-domain security<br/>• WCAG AA audit<br/>• Documentation audit"]

    Review --> Gate9{"GATE 9"}

    Gate9 -->|PASS need another sprint| CourseCorrect["MID-SPRINT CHECK<br/>👤 Process Analyst<br/>━━━━━━━━━━━━<br/>• Progress vs plan<br/>• At-risk stories (incl. high canvas-churn)<br/>• Defer/split/reprioritize<br/>• Recommendation only (Scrum Master edits sprint-plan)"]

    CourseCorrect --> SprintLoop

    Gate9 -->|"PASS (final sprint)"| Retro["PHASE 10: RETRO<br/>👤 Process Analyst<br/>━━━━━━━━━━━━<br/>• Full sprint retro<br/>• Cross-sprint metrics<br/>• Canvas-churn report<br/>• Process adjustments<br/>• Action items"]

    Retro --> Done(["✅ DONE<br/>Product complete"])

    style Start fill:#339af0,color:#fff
    style PRFAQ fill:#20c997,color:#000
    style Discover fill:#74c0fc,color:#000
    style Plan fill:#63e6be,color:#000
    style Validate fill:#63e6be,color:#000
    style Architect fill:#ffd43b,color:#000
    style Design fill:#ffd43b,color:#000
    style Stories fill:#ffa94d,color:#000
    style SprintLoop fill:#e599f7,color:#000
    style Build fill:#ff8787,color:#000
    style Test fill:#b197fc,color:#000
    style Review fill:#ff6b6b,color:#fff
    style CourseCorrect fill:#e599f7,color:#000
    style Retro fill:#868e96,color:#fff
    style Done fill:#51cf66,color:#000
```

##### ASCII Fallback

```
┌─────────────────────────────────────────────────────────────────┐
│                     🎯 TIER 4 — ENTERPRISE                      │
│           Full product, >40 files, multi-sprint cycles           │
└──────────────────────────┬──────────────────────────────────────┘
                           │
    ┌──────────────────────┴──────────────────────┐
    │  PHASE 0: STRATEGIC BRIEF (PRFAQ)           │
    │  Agent: Product Manager                      │
    │  Output: PRFAQ.md (Press Release + FAQs)     │
    └──────────────────────┬──────────────────────┘
                           │
    ┌──────────────────────┴──────────────────────┐
    │  PHASES 1-5: DISCOVER → PLAN → VALIDATE     │
    │              → ARCHITECT → DESIGN            │
    │  (Same as Tier 3, full pipeline)             │
    └──────────────────────┬──────────────────────┘
                           │
    ┌──────────────────────┴──────────────────────┐
    │  PHASE 6: STORIES (Multi-Sprint)             │
    │  Agent: Scrum Master                         │
    │  • Multiple sprints planned                  │
    │  • Dependency graph across sprints           │
    │  • Must-have in early sprints                │
    │  Output: sprint-plan.yaml (multi-sprint)     │
    └──────────────────────┬──────────────────────┘
                           │
              ╔════════════╧════════════╗
              ║    SPRINT CYCLE LOOP    ║
              ║  (repeats per sprint)   ║
              ╠═════════════════════════╣
              ║                         ║
              ║  Per story:             ║
              ║    Step 0: TEST BASELINE║
              ║    7. BUILD (per layer) ║
              ║    GATE 7 (9 checks     ║
              ║      + full test suite) ║
              ║  Repeat per story...    ║
              ║         ↓               ║
              ║  8. TEST (+ perf +      ║
              ║     contract tests)     ║
              ║  GATE 8 (coverage +     ║
              ║     all pass)           ║
              ║         ↓               ║
              ║  9. REVIEW (full        ║
              ║     4-domain + green)   ║
              ║  GATE 9 (0 Crit/High)  ║
              ║         ↓               ║
              ║  COURSE CORRECTION      ║
              ║  (if more sprints)      ║
              ║         ↓               ║
              ║  → Next Sprint          ║
              ╚════════════╤════════════╝
                           │ (final sprint)
    ┌──────────────────────┴──────────────────────┐
    │  PHASE 10: RETRO (Cross-Sprint)              │
    │  Agent: Process Analyst                      │
    │  • Cross-sprint metrics and velocity         │
    │  • Process improvements                      │
    │  Output: retro-sprint-N.md                   │
    └──────────────────────┬──────────────────────┘
                           │
                  ┌────────┴────────┐
                  │    ✅ DONE      │
                  └─────────────────┘
```

#### 2.4.2 Step-by-Step Detailed Explanation

Tier 4 builds on everything in Tier 3 (all 10 phases). Here we document only the **additions unique to Tier 4**:

##### Phase 0: STRATEGIC BRIEF (PRFAQ — New at Tier 4)

| Aspect | Detail |
|--------|--------|
| **Agent** | Product Manager |
| **Purpose** | Apply Amazon's "Working Backwards" method to define the product vision from the customer's perspective before any technical work |
| **Process** | (1) Write a Press Release — describe the product as if launching to customers (who, what, why, key benefit, customer quote) → (2) Write External FAQ — 5–10 questions customers would ask (pricing, availability, how it works, what makes it different) → (3) Write Internal FAQ — 5–10 questions stakeholders would ask (cost, timeline, risks, team, dependencies, competitive response) |
| **Output** | `_praxis-output/planning/PRFAQ.md` |
| **Value** | Forces clarity on customer value BEFORE technical design. If you can't write a compelling press release, the product isn't ready to build. |
| **Feeds** | Discovery phase (refines research direction) and Plan phase (PRD scope and priorities) |

##### Phase 6: STORIES — Multi-Sprint Planning (Expanded at Tier 4)

| Tier 4 Addition | Detail |
|-----------------|--------|
| **Multi-sprint plan** | Stories are distributed across multiple sprints with: Must-have (Sprint 1–2), Should-have (Sprint 2–3), Could-have (Sprint 3+) |
| **Cross-sprint dependencies** | Dependency graph spans sprints — infrastructure stories in early sprints, feature stories later |
| **Sprint balancing** | Each sprint has: sprint goal, estimated total effort, balanced mix of backend + frontend + test |
| **Sprint plan format** | `sprint-plan.yaml` with multiple sprint blocks, dependency references, effort tracking |

##### Phase 8: TEST — Enterprise Additions (Expanded at Tier 4)

| Tier 4 Addition | Detail |
|-----------------|--------|
| **Performance Testing** | (1) Extract performance requirements (response time, throughput, concurrent users, error rate) from NFRs → (2) Identify critical endpoints (high traffic, complex processing, DB-intensive) → (3) Define scenarios (Load: ramp-up + sustain, Stress: beyond capacity, Spike: sudden burst, Soak: extended duration) → (4) Establish baselines (avg response, p50/p95/p99, throughput, error rate) → (5) Recommend tools (k6, Locust, Artillery, JMeter) |
| **Contract Testing** | (1) Identify contracts (Frontend→Backend, Service→Service, Service→External) → (2) Generate consumer tests (mock provider, verify interactions, generate pact file) → (3) Generate provider tests (load pact, verify provider satisfies) → (4) Detect breaking changes (removed fields/endpoints vs. safe: added optional fields) |
| **Test Data Catalog** | Comprehensive factory functions with: valid datasets (minimum, complete, variations), edge cases (empty, max length, unicode, special chars, whitespace, negative numbers), boundary values, null/undefined, date/time edge cases, relationship models (parent-child, many-many, circular, empty collections) |

##### Sprint Cycle: Course Correction (New at Tier 4)

| Aspect | Detail |
|--------|--------|
| **Agent** | Process Analyst |
| **Trigger** | Mid-sprint, when progress tracking shows deviation from plan |
| **Process** | (1) Analyze progress (completed vs. planned at this point, in-progress, not started, blocked stories) → (2) Identify at-risk stories (slow progress, blocked, scope larger than estimated) → (3) Recommend adjustments: defer Could-have if Must/Should at risk, split oversized stories, reprioritize based on learnings, resequence per dependencies → (4) Update sprint plan, recalculate effort |
| **Output** | Updated `sprint-plan.yaml` + course correction report |
| **Human involvement** | Human reviews and approves adjustments — especially deferrals and priority changes |

##### Phase 10: RETRO — Cross-Sprint Retrospective (Expanded at Tier 4)

| Tier 4 Addition | Detail |
|-----------------|--------|
| **Cross-sprint metrics** | Velocity trend across sprints, cycle time evolution, cumulative coverage, finding density trend |
| **Process evolution** | Track how estimation accuracy improves sprint-over-sprint; which phases cause most rework |
| **Strategic learning** | Did the PRFAQ vision hold? Were assumptions validated? Market changes to address? |

##### Inherited Quality Mechanisms (All from Tier 2 + Tier 3)

Tier 4, as the highest tier, enforces **all** quality mechanisms from lower tiers at maximum strictness:

| Mechanism | Detail | Source |
|-----------|--------|--------|
| **Step 0 Test Baseline** | Every story begins with a full project test suite run. Pre-existing failures BLOCK the build. Baseline count is recorded and compared after Gate 7. | `implement-story.md` Step 0 |
| **Gate 7 per story** | Each story independently passes 9 checks: compile, format, lint, type check, CC ≤10, ≤500 lines, architecture, input validation, no secrets, **full project test suite passes** (compared against baseline — any regression is BLOCKING). | `implement-story.md` Step 7 |
| **Gate 8 collective** | After all sprint stories: ≥80% line / ≥70% branch coverage, all tests pass, edge cases covered. | Gate 8 |
| **Gate 9 full 4-domain** | Security (OWASP Web + LLM + Agentic + NIST AI RMF), Accessibility (WCAG 2.2 AA), Documentation, Efficiency — 0 Critical + 0 High. | Gate 9 |
| **Blast Radius** | Every story at L2+ includes a Blast Radius section with dependents table and mitigation strategy. Code Reviewer verifies no undocumented impact on other modules/services. | `story.md` template, Code Reviewer |
| **green_enforcement** | `config.yaml → green_enforcement` controls efficiency finding severity: `enforce` = High severity (blocking, for greenfield) or `advise` = Medium severity (advisory, for brownfield). Applies to Efficiency Review in Gate 9 and Code Review dimension 6. | `config.yaml`, Code Reviewer |

##### Per-Story Gate Sequence Within Each Sprint (Tier 4)

Each sprint follows this strict sequence where **every story independently passes Gate 7 before the next story begins**:

```
Sprint N:
  Story-A → Step 0 (baseline) → Build → Gate 7 (9 checks, full test suite) ✓
  Story-B → Step 0 (baseline) → Build → Gate 7 (9 checks, full test suite) ✓
  Story-C → Step 0 (baseline) → Build → Gate 7 (9 checks, full test suite) ✓
  ...
  All stories built → Gate 8 (≥80%/70% coverage, all pass) ✓
  Gate 8 passed → Gate 9 (4-domain security, WCAG, docs, efficiency) ✓
  Gate 9 passed → Course Correction (if more sprints) OR Retro (if final)
```

This ensures that no story can introduce regressions that compound across subsequent stories.

#### 2.4.3 Execution Guide

##### Prerequisites

- Executive/stakeholder sponsorship for the initiative
- Product vision or problem statement
- Team allocated for multi-sprint commitment
- Infrastructure for CI/CD, monitoring, and deployment
- Project fully initialized with all context files

##### How to Start

1. **Begin with PRFAQ** — write the press release and FAQs to crystallize the product vision
2. Then follow the full 10-phase pipeline from Discovery through Retro
3. Plan for multiple sprints from the Stories phase onward
4. Each sprint runs Build → Test → Review → Course Correction

##### Multi-Sprint Execution Pattern

```
Sprint 0 (Foundation):
  Discover → Plan → Validate → Architect → Design → Stories

Sprint 1 (Must-Have Core):
  Build (must-have stories) → Test → Review
  Course Correction → Update sprint plan

Sprint 2 (Must-Have + Should-Have):
  Build (remaining must-have + should-have) → Test → Review
  Course Correction → Update sprint plan

Sprint N (Final):
  Build (remaining stories) → Test → Review (final)
  Retro (cross-sprint retrospective)
```

##### What to Expect: Enterprise Scale

| Aspect | Tier 3 | Tier 4 Difference |
|--------|--------|-------------------|
| Stories | 5–15 | 15+ (possibly 50+) |
| Sprints | 1–2 | 3–10+ |
| Architecture decisions | 3–5 ADRs | 10+ ADRs, possibly multi-service |
| Test types | Unit + Integration + E2E | + Performance + Contract |
| Reviews per sprint | 1 review cycle | 1 per sprint + final |
| Course corrections | None | 1 per sprint |
| Retrospectives | 1 final | 1 per sprint + final cross-sprint |

#### 2.4.4 Human-in-the-Loop Analysis

Tier 4 has the **most extensive human involvement** — strategic decisions compound across sprints.

##### Intervention Matrix

| Phase | Human Role | Type | Key Decisions |
|-------|-----------|------|--------------|
| PRFAQ | **Author/co-author** | Mandatory | Product vision, customer personas, value proposition |
| Discover | **Guide direction** | Mandatory | Market positioning, target users, competitive strategy |
| Plan | **Approve PRD** | Mandatory | Feature scope, MoSCoW priorities, success metrics |
| Validate | **Resolve conflicts** | Conditional | Business trade-offs between conflicting requirements |
| Architect | **Approve architecture** | Mandatory | Tech choices, service boundaries, deployment model |
| Design | **Approve UX** | Mandatory | User experience, interaction patterns |
| Stories | **Approve sprint plan** | Mandatory | Sprint priorities, dependency ordering, team allocation |
| Build | **Monitor progress** | Recommended | Track velocity, identify blockers early |
| Test | **Approve strategy** | Recommended | Risk classification, performance baselines |
| Review | **Act on findings** | Mandatory | Security remediation decisions, a11y business trade-offs |
| Course Correction | **Approve adjustments** | Mandatory | Deferrals, re-prioritization, scope changes |
| Retro | **Own action items** | Mandatory | Process improvements, team commitments |

##### Enterprise Autonomous Zones

Despite Tier 4's interactive nature, the following remain autonomous to avoid bottlenecks:

- **Validator** — technical validation is mechanical, not judgmental
- **Backend/Frontend Dev (within story)** — executing against approved REASONS Canvas
- **All reviewers (report only)** — produce findings, never auto-remediate
- **Test generation** — generating tests from specs is formulaic

**Human checkpoints** are concentrated at: Plan approval, Architecture approval, Sprint plan approval, Course correction approval, Review remediation, Retro actions.

##### Can Tier 4 Run Fully Autonomous?

**No.** Tier 4 involves strategic product decisions that cannot be delegated to AI: market positioning, competitive strategy, business trade-offs, sprint priority changes, and security remediation urgency. Semi-autonomous mode (auto-Build/Test with human Review) is possible within individual sprints, but planning, architecture, and course correction phases require human judgment.

#### 2.4.5 Adaptation Guide — Implementing Tier 4 with Any LLM/Tool

Tier 4 is the **most demanding tier to implement** on any platform. It requires all Tier 3 capabilities plus multi-sprint management, performance testing integration, contract testing, and course correction workflows.

##### Minimum Tool Capabilities Required

| Capability | Required? | Purpose |
|-----------|-----------|---------|
| Everything from Tier 3 | ✅ Yes | Foundation |
| Session persistence / project memory | ✅ Yes | Multi-sprint project state across sessions |
| Multi-sprint state tracking | ✅ Yes | Track velocity, progress, plan across sprints |
| Scheduled / async execution | ⬜ Recommended | Parallel story implementation across sprints |
| Performance test integration | ⬜ Recommended | k6, Locust, or equivalent invocation |
| Contract test generation | ⬜ Recommended | Pact or equivalent |
| CI/CD integration | ⬜ Recommended | Automated gate enforcement on merge |
| Dashboard / visibility | ⬜ Recommended | Sprint progress, velocity, coverage trends |

##### Enterprise-Specific Adaptation Challenges

| Challenge | Solution |
|-----------|---------|
| **Multi-sprint state** | Maintain `status.yaml` with sprint-level tracking; persist across sessions |
| **PRFAQ authoring** | Can be done outside the AI tool (Google Docs, Notion) — import as artifact |
| **Performance testing** | Integrate with external tools (k6, Locust); framework defines requirements, tool executes |
| **Contract testing** | Generate Pact contracts during Build; verify during Test |
| **Course correction** | Compare sprint plan to actual progress; AI recommends adjustments, human approves |
| **Cross-sprint retro** | Aggregate metrics across sprint retro files; identify trends |
| **Parallel implementation** | If tool supports async agents (like Jules), multiple stories can be implemented in parallel |

##### Enterprise Tool Selection Guide

| Tool Capability | Minimum for Tier 4 | Optimal |
|----------------|--------------------|---------| 
| **Orchestration** | CLI with workflow automation | AI agent platform with multi-agent support |
| **Implementation** | Single-agent code editing | Parallel async implementation (multiple agents) |
| **Review** | Manual code review | AI-assisted multi-domain review |
| **Testing** | Unit test generation | Full pyramid + performance + contract |
| **State management** | File-based (status.yaml) | Integrated project management (Jira, Linear) |
| **Audit** | File logging | Structured audit trail with timestamps |
| **CI/CD** | Manual gate checks | Automated pipeline with quality gates |

##### Recommended Multi-Tool Architecture for Tier 4

Most enterprise implementations combine multiple tools for optimal coverage:

```
Planning & Governance:  Primary AI agent (full context, interactive)
                        ↓ produces specs, stories, architecture
Implementation:         Async AI agent(s) (parallel story implementation)
                        + IDE AI assistant (inline completions, quick fixes)
                        ↓ produces code
Review & Quality:       Primary AI agent (full review checklists)
                        + Static analysis tools (SonarQube, CodeClimate)
                        + CI/CD pipeline (automated gates)
State & Audit:          File-based (status.yaml, audit logs)
                        + Project management integration (optional)
```

This multi-tool architecture is exactly what PRAXIS enables through its model-agnostic core — define the methodology once, implement across any combination of tools.

---

## 3. Cross-Cutting Concerns

### 3.1 Quality Gates Summary

All 10 quality gates with their tier applicability, criteria, and checkpoint protocol:

| # | Gate | Phase | Checkpoint Name | Pass Criteria | L0 | L1 | L2 | L3 | L4 |
|---|------|-------|----------------|---------------|----|----|----|----|-----|
| 1 | Discover | Phase 1 | `praxis-gate-1-discover` | Problem articulated, users identified, ≥3 competitors mapped | — | — | — | ✅ | ✅ |
| 2 | Plan | Phase 2 | `praxis-gate-2-plan` | All FRs have ACs, NFRs measurable, MoSCoW complete | — | ✅¹ | ✅ | ✅ | ✅ |
| 3 | Validate | Phase 3 | `praxis-gate-3-validate` | INVEST compliant, atomic, conflict-free, what/where/why | — | — | ✅ | ✅ | ✅ |
| 4 | Architect | Phase 4 | `praxis-gate-4-architect` | Readiness score ≥ 90% across 7 dimensions | — | — | ✅ | ✅ | ✅ |
| 5 | Design | Phase 5 | `praxis-gate-5-design` | All features have flows, WCAG documented, states covered | — | — | — | ✅ | ✅ |
| 6 | Stories | Phase 6 | `praxis-gate-6-stories` | All requirements traced, all stories estimated, sprint plan | — | — | ✅ | ✅ | ✅ |
| 7 | Build | Phase 7 | `praxis-gate-7-build` | Compiles, formatted, linted, typed, CC ≤10, ≤500 lines | ✅² | ✅ | ✅ | ✅ | ✅ |
| 8 | Test | Phase 8 | `praxis-gate-8-test` | All pass, ≥80% line / ≥70% branch coverage | ✅³ | ✅⁴ | ✅ | ✅ | ✅ |
| 9 | Review | Phase 9 | `praxis-gate-9-review` | 0 Critical/High security, 0 A/AA a11y violations | — | ✅⁵ | ✅ | ✅ | ✅ |
| 10 | Retro | Phase 10 | `praxis-gate-10-retro` | Retro created, metrics included, actions assigned | — | — | — | ✅ | ✅ |

¹ L1 uses product-brief (lite) instead of full PRD
² L0 Gate 7 is the mini-check (8 criteria including full test suite and spec archival, no linter/type checker)
³ L0 Gate 8 only verifies existing tests pass (no coverage target)
⁴ L1 Gate 8 requires ≥1 new test (no formal coverage percentage)
⁵ L1 review is Code Review only (no security/accessibility/docs review)

#### Gate Protocol

Every gate follows this protocol:

1. **Evaluate** — Run automated criteria against phase output
2. **Report** — Output PASS or FAIL with per-criterion details
3. **On PASS** — Create checkpoint (named `praxis-gate-{N}-{phase}`), update `status.yaml` with phase completion, recommend next phase
4. **On FAIL** — Report specific failures with remediation guidance, block progress, do NOT create checkpoint

**Checkpoint-as-Gate**: Each gate creates a named checkpoint that serves as a rollback point. If downstream issues are discovered, the project can roll back to the last passing gate.

---

### 3.2 Builder System

The Builder agent enables extensibility without modifying the core framework. It creates custom agents, workflows, and templates that integrate seamlessly with the existing pipeline.

#### Builder Capabilities

| Command/Workflow | Creates | Output Location | Also Creates |
|-----------------|---------|-----------------|-------------|
| Create Agent | Custom agent definition | `_praxis/agents/{name}.md` | Command file for invocation |
| Create Workflow | Custom workflow steps | `_praxis/workflows/{phase}/{name}.md` | Command file for invocation |
| Create Template | Custom document template | `_praxis/templates/{name}.md` | — |

#### How It Works

1. **Invoke the builder** with a description of what you need
2. Builder asks clarifying questions: functional description, which phases, inputs/outputs, scope boundary
3. Builder generates the definition file following the standard agent/workflow/template structure
4. Builder generates the invocation command (platform-specific)
5. New component is immediately available in the framework

#### When to Use the Builder

| Scenario | Builder Action |
|----------|---------------|
| Need a database migration reviewer | Create agent with DB migration checklist |
| Need a changelog generator workflow | Create workflow in the Build phase |
| Need an API versioning template | Create template for API version docs |
| Need a compliance auditor (SOC2, HIPAA) | Create agent with compliance-specific checklists |

#### Builder Constraints

- Does **not** duplicate existing agent/workflow/template functionality
- New agents follow the standard definition structure (role, scope, I/O, autonomy rules)
- New workflows specify phase, lead agent, steps, and gate criteria
- New templates specify purpose, sections, and which workflow uses them

---

### 3.3 Knowledge Base Architecture

PRAXIS uses a **JIT (Just-In-Time) knowledge loading** system to prevent agent hallucination without overloading context. This is "file-based RAG without RAG infrastructure."

#### Architecture

```
┌──────────────────────────────────────────────────────────┐
│  ALWAYS LOADED (~250 lines)                              │
│  knowledge-base.md — router with decision trees,         │
│  pattern index, file mapping                             │
├──────────────────────────────────────────────────────────┤
│  JIT-LOADED (on demand, per decision point)              │
│                                                          │
│  principles.md              — SOLID, DRY, KISS (~350 L)  │
│  arch-styles-backend.md     — 16 backend patterns        │
│  arch-styles-frontend.md    — 9 frontend patterns        │
│  design-patterns.md         — GoF + DDD + architectural  │
│  integration-patterns.md    — API Gateway, BFF, etc      │
│  agentic-architecture.md    — Agent patterns, MCP, A2A   │
│  refactoring-guidelines.md  — Code smells & techniques   │
│  observability-guidelines.md— Metrics, logs, traces      │
└──────────────────────────────────────────────────────────┘
```

**Total**: ~5,800 lines across 9 files. No single file exceeds ~1,200 lines.

#### How It Works

1. The **router** (`knowledge-base.md`) is always loaded. It contains decision trees and an index of all patterns with `@` file references.
2. When an agent encounters an architecture decision, it follows the router's decision tree.
3. The router points to the specific catalog file and section relevant to the decision.
4. The agent loads ONLY that section — not the entire catalog.
5. This keeps per-decision context under 500 lines while providing access to 4,700+ lines of reference.

#### Why This Matters

| Without JIT KB | With JIT KB |
|---------------|------------|
| Agent invents architecture patterns | Agent selects from validated catalog |
| Inconsistent pattern application | Consistent, documented patterns |
| Full context overload (5,800 lines) | ~250 lines always + ~200 lines per decision |
| Hallucinated trade-off analysis | Documented trade-offs per pattern |

---

### 3.4 Pre-Commit Quality Gates

Every commit passes through automated quality checks. The specific tools depend on the tech stack:

#### Python Stack

| Check | Tool | Auto-Fix? | Blocks Commit? |
|-------|------|-----------|---------------|
| **Formatting** | Black + isort | ✅ Yes (on save) | Yes (if not formatted) |
| **Linting** | Ruff | ❌ Manual | Yes (on errors) |
| **Type Checking** | MyPy (strict mode) | ❌ Manual | Yes (on errors) |
| **Complexity** | Radon (CC ≤ 10) | ❌ Manual | Yes (on violation) |
| **Coverage** | pytest-cov | ❌ Manual | On merge (if < threshold) |

#### JavaScript/TypeScript Stack

| Check | Tool | Auto-Fix? | Blocks Commit? |
|-------|------|-----------|---------------|
| **Formatting** | Prettier | ✅ Yes (on save) | Yes (if not formatted) |
| **Linting** | ESLint (with complexity rules) | ❌ Manual | Yes (on errors) |
| **Type Checking** | tsc --noEmit (strict mode) | ❌ Manual | Yes (on errors) |
| **Complexity** | ESLint max-complexity (≤ 10) | ❌ Manual | Yes (on violation) |
| **Coverage** | c8 / istanbul | ❌ Manual | On merge (if < threshold) |

#### Commit Convention

All commits follow the conventional format:

```
{type}({scope}): {description}

Types: feat, fix, test, docs, refactor, chore, perf, ci
Scope: module/component affected
Description: imperative mood, lowercase, no period
```

One commit per logical layer (Model, Repository, Service, Controller) during Build phase.

---

### 3.5 REASONS Canvas (formerly AI Implementation Specs)

The **REASONS Canvas** is PRAXIS's primary anti-hallucination mechanism — the binding implementation specification for every story. v1.1 evolves the original "AI Implementation Spec" into a structured 7-section canvas (R/E/A/S/O/N/Safeguards) drawn from SPDD, with explicit HITL approval as the binding gate.

> **v1.0 → v1.1 mapping**: Data Model → §E Entities. API Contracts + Business Logic + UI Components → §O Operations. File Map + Blast Radius → §S Structure. Edge Cases + DoD invariants → §Safeguards. AC + Description → §R Requirements. New: §A Approach (strategic direction, JIT-linked patterns) and §N Norms (JIT-linked standards).

#### What a REASONS Canvas Contains

| Section | Content | Purpose |
|---|---|---|
| **R — Requirements** | Problem, AC (Given-When-Then), DoD with testable scenarios | Anchors intent; SPDD Step 2 alignment |
| **E — Entities** | Domain entities, fields, types, constraints, relationships, invariants | Domain model authored BEFORE Operations (HA-1 Abstraction First) |
| **A — Approach** | Strategic direction + JIT-linked patterns from `knowledge-base.md` | Names the architectural approach without pasting pattern descriptions |
| **S — Structure** | File map + dependencies + blast radius merged | Every file Operations write to is enumerated here |
| **O — Operations** | Method-level signatures + step-by-step bodies + API contracts | Code is generated from these directly — no improvisation |
| **N — Norms** | JIT-linked standards (parameterized queries, structured logging, complexity ≤10, etc.) | Cross-cutting requirements applicable to this story |
| **Safeguards** | Forbidden libraries/patterns, hard limits, edge cases with error codes, security rules | Non-negotiable boundaries — violations fail Gate 7 |

#### Hybrid Template Strategy (tier-gated)

| Tier | Canvas location | Template | Rationale |
|---|---|---|---|
| L0 / L1 | Slim REASONS embedded in `.gemini/specs/SPEC-{NNN}.md` | `_praxis/templates/story-lite.md` | Single file, fast spec; canvas-churn at this scale is rare |
| L2 | Full REASONS embedded in `STORY-{NNN}.md` | `_praxis/templates/story.md` (frontmatter `canvas_mode: embedded`) | Single file, low canvas churn at L2 |
| L3 / L4 | Standalone canvas at `_praxis-output/stories/epics/{epic}/canvases/STORY-{NNN}-canvas.md` | `_praxis/templates/reasons-canvas.md`; story is a thin wrapper | Canvas updates produce isolated git diffs — honors SPDD's "prompts as versioned artifacts" |

The **canvas-location-resolution** rule (`_praxis/helpers.md#canvas-location-resolution`) is a single helper consumed by `/build:story`, `/spdd:prompt-update`, `/spdd:sync`, and Code Reviewer. Agents do not branch on tier internally.

#### Why It Works

Without a canvas, agents commonly:
- Invent field names not in the data model
- Create inconsistent API endpoints
- Hallucinate business rules
- Place files in wrong architecture layers
- Return inconsistent error responses
- **Patch missing edge cases in code** instead of fixing the underlying spec

With a canvas, the agent has explicit contracts for every technical decision. **Sync-not-Handoff routing (§3.12)** ensures spec drift is caught and fixed in the canvas — not in code.

---

### 3.6 Extending PRAXIS to Custom LLMs and Tools

PRAXIS's model-agnostic core means every concept maps to a generic capability that any sufficiently capable tool can implement.

#### Concept-to-Capability Mapping

| PRAXIS Concept | Generic Capability | Minimum Implementation | Optimal Implementation |
|---------------|-------------------|----------------------|----------------------|
| Agent definitions | System prompts / custom instructions | Prompt text with role + rules | Persistent agent profiles |
| Slash commands | Workflow invocation | Prompt templates | Custom commands / automation |
| Quality gates | Validation checkpoints | Manual checklists | Automated gate scripts |
| Artifact chain | File-based context | Read/write files between phases | Structured artifact pipeline |
| Governance layers | Settings + permissions | Prompt rules only | Platform-enforced permissions |
| Phase-contextual enforcement | Dynamic permission changes | Manual mode switching | Automated per-phase config |
| Knowledge base (JIT) | Reference document loading | Pre-load relevant docs per phase | Dynamic `@import` or RAG |
| Builder system | Template-based creation | Manual file creation | Interactive scaffolding |
| Batch limits | Output constraints | Prompt instructions | Platform-enforced limits |
| Checkpointing | Rollback capability | Git tags per gate | Platform snapshot/restore |

#### Platform Capabilities Matrix

| Capability | VS Code Extensions | CLI Tools | Web IDEs | Dedicated AI Platforms |
|-----------|-------------------|-----------|---------|----------------------|
| File read/write | ✅ | ✅ | ✅ | ✅ |
| Terminal access | ✅ | ✅ | ⚠️ Limited | ✅ |
| Custom commands | ✅ | ✅ | ⚠️ Varies | ✅ |
| Context files | ✅ | ✅ | ⚠️ Varies | ✅ |
| Multi-agent | ⚠️ Via extensions | ⚠️ Sequential | ⚠️ Varies | ✅ |
| Approval modes | ✅ | ✅ | ⚠️ Varies | ✅ |
| Hooks | ⚠️ Via scripts | ✅ | ❌ Usually not | ✅ |
| Sandboxing | ⚠️ Varies | ✅ Docker | ✅ Usually | ✅ |
| Checkpointing | ⚠️ Git only | ✅ Git + platform | ⚠️ Varies | ✅ |

#### Minimum Viable PRAXIS per Tier

| Tier | Minimum Tool Requirements |
|------|--------------------------|
| **0** | File edit + terminal (run tests). Any AI chat tool works. |
| **1** | + Multi-turn conversation + file creation (specs). Most coding assistants work. |
| **2** | + Context files + multi-agent (or role switching) + validation prompts. Requires configurable AI tools. |
| **3** | + Full knowledge base + session persistence + 10 sequential phases. Requires dedicated AI platforms. |
| **4** | + Multi-sprint state + async execution + CI/CD integration. Requires enterprise AI platforms or multi-tool architecture. |

---

### 3.7 Green by Design

PRAXIS treats sustainability as a **built-in quality attribute**, not an afterthought. Rather than measuring carbon emissions (which itself produces more waste than it prevents), PRAXIS eliminates computational waste structurally through mechanisms already embedded in the framework.

#### Existing Green Mechanisms

| Mechanism | What it prevents | Where enforced |
|-----------|-------------------|----------------|
| **Batch limits (≤500 lines)** | Runaway code generation and review cycles | `config.yaml`, DoD, Builder |
| **JIT knowledge loading** | Loading entire knowledge bases when only one catalog is needed | Knowledge Base router |
| **Artifact chain** | Redundant context — each phase reads only its predecessor’s output | All 10 phases |
| **Phase skipping** | Unnecessary work — Tier 0 skips 7 of 10 phases | `config.yaml` phase_skip_rules |
| **CC ≤10** | Complex code that wastes CPU cycles on branching logic | Code Reviewer, Pre-Commit |
| **Event-driven patterns** | Polling loops that waste resources waiting | Architecture styles catalog |
| **Caching patterns** | Redundant computation and data fetching | Design patterns catalog |
| **Rate limiting** | Unbounded API calls that waste compute and bandwidth | Security guidelines |

#### Added Enforcement

| Addition | Description |
|----------|-------------|
| **Efficiency & Resource Review** | Efficiency review dimension in Code Reviewer: unbounded queries, missing caching, polling vs events, O(n²+) algorithms, async preference, idle resources |
| **Refactoring Smell Detection** | Refactoring review dimension in Code Reviewer: Long Method, Large Class, Duplicate Code, Feature Envy, Long Parameter List, Dead Code, Primitive Obsession — following Refactoring Guru methodology |
| **Observability Posture** | Observability review dimension in Code Reviewer: structured logging, log levels, no PII in logs, correlation IDs, metrics instrumentation, trace context propagation |
| **Resource Efficiency (Readiness)** | Advisory dimension in architecture readiness check — caching, async, pagination, and right-sizing strategies |
| **DoD Efficiency criteria** | 6 new criteria at L2+, 1 at L1, 1 at L0 covering pagination, caching, event patterns, and algorithm efficiency |
| **Tiered enforcement** | `config.yaml → green_enforcement`: `enforce` (blocking, for greenfield) or `advise` (advisory, for brownfield) |
| **Refactoring enforcement** | `config.yaml → refactoring_mode`: `advise` (advisory, user-driven default) or `enforce` (blocking, for strict code-health policies) |
| **Observability enforcement** | `config.yaml → observability_enforcement`: `enforce` (blocking, for projects with telemetry), `advise` (advisory default), or `off` (skip for prototypes) |

#### Why Not Measure CO₂?

Measuring carbon emissions from code analysis requires additional inference calls, benchmarking, and profiling — all of which consume compute resources. The measurement paradox: the act of measuring would produce more emissions than it prevents. PRAXIS takes the opposite approach: **prevent waste at design time** through enforced patterns, making measurement unnecessary. Eliminating an unbounded query before it reaches production is worth more than measuring how much CO₂ it would have generated.

---

### 3.8 Safe by Design

PRAXIS treats safety as a **structural property of every workflow**, not an optional configuration or afterthought. Unlike frameworks that rely on behavioral instructions alone (which models can ignore), PRAXIS embeds human-in-the-loop confirmation, blast radius analysis, spec traceability, and full test suite anti-regression into every tier — making unsafe autonomous execution impossible by design.

#### Why Safe by Design Matters

The risk of autonomous AI agents operating without human awareness has been demonstrated in industry: fully autonomous agents delegated with bug fixes, feature work, or infrastructure changes can cascade failures when they misunderstand scope, miss dependencies, or introduce subtle regressions. The cost of a 30-second HITL confirmation step is negligible compared to the cost of unreviewed autonomous changes in production.

#### Safety Mechanisms (All Tiers)

| Mechanism | What it prevents | Where enforced |
|-----------|-------------------|----------------|
| **HITL plan confirmation** | Agent writes code without human awareness | Tier 0: Step 1 (Plan); Tier 1+: Spec creation step |
| **Spec traceability** | Changes with no record — impossible to trace what changed and why | All tiers: SPEC-NNN / STORY-NNN artifacts |
| **Blast radius analysis** | Agent modifies a file without understanding its dependents | Tier 0: Plan step; Tier 1: story-lite; Tier 2+: full blast radius in story |
| **Full test suite baseline** | Building on broken ground — pre-existing failures mask new regressions | All tiers: Step 0 / Step 2 (baseline before coding) |
| **Full test suite anti-regression** | Running only affected tests misses regressions in unrelated modules | All tiers: full project suite, compared against baseline |
| **Escalation triggers** | Undersized treatment of complex changes | All tiers: DoR checks, scope validation, automatic tier escalation |
| **Human repository ownership** | Agent pushes code without human approval | All tiers: agent recommends commits, human manages repository |
| **Quality gates** | Defective code progresses to later phases | All tiers: blocking gates with specific remediation |
| **Checkpoint rollback** | Failed changes cannot be undone | Tiers 1+: checkpoint-as-gate pattern |

#### Tier-by-Tier Safety Matrix

| Safety Feature | Tier 0 | Tier 1 | Tier 2 | Tier 3 | Tier 4 |
|---------------|--------|--------|--------|--------|--------|
| HITL plan confirmation | ✅ | ✅ | ✅ | ✅ | ✅ |
| Spec traceability | ✅ (story-lite) | ✅ (story-lite) | ✅ (full story) | ✅ (full story) | ✅ (full story) |
| Blast radius analysis | ✅ (dependencies) | ✅ (dependencies) | ✅ (full table) | ✅ (full table) | ✅ (full table) |
| Full test suite baseline | ✅ | ✅ | ✅ | ✅ | ✅ |
| Full test suite anti-regression | ✅ | ✅ | ✅ | ✅ | ✅ |
| Escalation triggers | ✅ | ✅ | ✅ | ✅ | ✅ |
| Human repository ownership | ✅ | ✅ | ✅ | ✅ | ✅ |
| Code review | — | ✅ (lite) | ✅ (full) | ✅ (full) | ✅ (full) |
| Security review | — | — | ✅ | ✅ | ✅ |
| Architecture review | — | — | ✅ | ✅ | ✅ |

#### Jules / Async Agent Adaptation

For asynchronous agents (like Jules) that cannot pause for interactive HITL confirmation, the safety guarantee is preserved by shifting the HITL gate to the **pull request review**: the agent creates the spec, implements the fix, and submits a PR. The human reviews the spec, blast radius, and code changes in the PR before merging. No code reaches the main branch without human awareness.

#### Enforcement

Safe by Design is **not configurable** — it is always active at every tier. Unlike Green by Design (which can be set to `enforce` or `advise`) or Refactoring (which can be `advise` or `enforce`), safety mechanisms cannot be weakened or disabled. This is a deliberate design choice: there is no valid scenario where a developer should want less safety.

---

### 3.9 Refactoring — Guided Code Health

PRAXIS integrates refactoring as a core capability following the **Refactoring Guru** methodology. Green by Design prevents waste in new code; refactoring cures waste in existing code. Together they form the code-health lifecycle: prevention → detection → cure.

#### Philosophy

Refactoring is **advisory by default** (`refactoring_mode: advise`). The framework detects code smells and maps them to proven techniques, but the decision to refactor is always user-driven. This is deliberate: refactoring involves modifying working code, which carries risk. The framework informs; the developer decides.

#### Code Smell Detection (5 Categories)

| Category | Example Smells |
|----------|---------------|
| **Bloaters** | Long Method, Large Class, Long Parameter List, Primitive Obsession |
| **OO Abusers** | Switch Statements, Parallel Inheritance Hierarchies |
| **Change Preventers** | Divergent Change, Shotgun Surgery |
| **Dispensables** | Dead Code, Duplicate Code, Speculative Generality |
| **Couplers** | Feature Envy, Inappropriate Intimacy |

#### Refactoring Techniques (5 Groups)

Each detected smell maps to proven techniques from the Refactoring Guru catalog:

| Technique Group | Example Techniques |
|----------------|-------------------|
| **Composing Methods** | Extract Method, Inline Method, Replace Temp with Query |
| **Moving Features** | Move Method, Extract Class, Hide Delegate |
| **Simplifying Conditionals** | Decompose Conditional, Replace Conditional with Polymorphism |
| **Simplifying Method Calls** | Rename Method, Introduce Parameter Object |
| **Dealing with Generalization** | Pull Up Field, Extract Subclass, Replace Inheritance with Delegation |

#### Skill Commands

| Command | Purpose | Availability |
|---------|---------|--------------|
| `/refactor:analyze {scope}` | Detect smells, map techniques, assess blast radius | L1+ |
| `/refactor:plan {scope}` | Generate ordered refactoring plan with safety steps | L1+ |

#### Enforcement

```yaml
# config.yaml
refactoring_mode: advise  # advise (Medium, default) | enforce (High, blocking)
```

The Code Reviewer's **Refactoring Smell Detection** dimension (one of 8 review dimensions) applies this enforcement during `/build:review`.

See `_praxis/guidelines/refactoring-guidelines.md` for the full smell catalog (§14.2), technique reference (§14.3), smoke→technique mapping (§14.4), and safety checklist (§14.5).

---

### 3.10 Observability — Three-Pillar Telemetry

PRAXIS integrates observability as a core quality dimension covering **metrics, logs, and traces** across three focus areas: backend, frontend, and agentic systems. Observability is advisory by default but enforces when projects already have telemetry infrastructure.

#### Three Pillars

| Pillar | What It Answers | Key Patterns |
|--------|----------------|--------------|
| **Metrics** | "Is the system healthy?" | RED method (Rate, Errors, Duration), Core Web Vitals, agentic cost/latency/quality |
| **Logs** | "What happened?" | Structured JSON, leveled output, correlation IDs, no PII |
| **Traces** | "Where did time go?" | Distributed spans, W3C traceparent propagation, sampling strategies |

#### Three Focus Areas

| Focus | Metrics Approach | Key Concerns |
|-------|-----------------|--------------|
| **Backend** | RED (Rate, Errors, Duration) | Service boundaries, database queries, external calls |
| **Frontend** | Core Web Vitals (LCP, FID, CLS) | User experience, resource loading, interaction latency |
| **Agentic** | Cost, Latency, Quality | Token usage, tool call success/failure, hallucination rate |

#### Skill Command

| Command | Purpose | Availability |
|---------|---------|--------------|
| `/review:observability {scope}` | Evaluate telemetry coverage across all three pillars | L2+ |

#### Enforcement

```yaml
# config.yaml
observability_enforcement: advise  # enforce (High) | advise (Medium, default) | off (skip)
```

The Code Reviewer's **Observability Posture** dimension (one of 8 review dimensions) applies this enforcement during `/build:review`. PII in logs is **ALWAYS High severity** regardless of enforcement mode.

The Architect's readiness check includes an Observability dimension (5% weight) referencing `observability-guidelines.md §15.8`.

See `_praxis/guidelines/observability-guidelines.md` for the full three-pillar reference (§15.2–§15.4), implementation decision guide (§15.8), and OpenTelemetry patterns (§15.10).

---

## 4. Quick Reference

### 4.1 Command Reference

All PRAXIS commands grouped by phase, with tier availability:

| Phase | Command | Purpose | L0 | L1 | L2 | L3 | L4 |
|-------|---------|---------|----|----|----|----|-----|
| **Project** | `/project:setup` | Interactive project initialization | ✅ | ✅ | ✅ | ✅ | ✅ |
| | `/project:verify` | Verify configuration completeness | ✅ | ✅ | ✅ | ✅ | ✅ |
| | `/task:classify {desc}` | Determine project level (0–4) | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Discover** | `/discover:brainstorm` | Generate problem hypotheses (8 techniques) | — | — | — | ✅ | ✅ |
| | `/discover:research` | Market and user research | — | — | — | ✅ | ✅ |
| | `/discover:domain` | Domain deep dive (ubiquitous language) | — | — | — | ✅ | ✅ |
| **Plan** | `/plan:brief` | Lightweight product brief | — | — | ✅ | ✅ | ✅ |
| | `/plan:prd` | Full PRD with FR/NFR/MoSCoW | — | — | ✅ | ✅ | ✅ |
| | `/plan:prfaq` | Press Release / FAQ (Working Backwards) | — | — | — | — | ✅ |
| **Validate** | `/validate:requirements` | 5-step requirement quality check | — | — | ✅ | ✅ | ✅ |
| **Architect** | `/architect:design` | System architecture design | — | — | ✅ | ✅ | ✅ |
| | `/architect:readiness` | Architecture readiness scoring | — | — | ✅ | ✅ | ✅ |
| **Design** | `/design:ux` | UX flow and wireframe design | — | — | — | ✅ | ✅ |
| **Stories** | `/stories:breakdown` | Epic/story breakdown with REASONS Canvas (HITL Gate 6) | — | — | ✅ | ✅ | ✅ |
| | `/stories:sprint` | Sprint planning and sequencing | — | — | ✅ | ✅ | ✅ |
| **Build** | `/build:story {id}` | Implement a specific story | — | — | ✅ | ✅ | ✅ |
| | `/build:review {files}` | Code review specified files | — | ✅ | ✅ | ✅ | ✅ |
| | `/build:quick {desc}` | Micro hotfix (Tier 0 entry) | ✅ | — | — | — | — |
| | `/build:spec {desc}` | Lightweight spec + build (Tier 1 entry) | — | ✅ | — | — | — |
| **Test** | `/test:strategy` | Test strategy with ISTQB techniques | — | — | ✅ | ✅ | ✅ |
| | `/test:generate {scope}` | Generate test suites | — | — | ✅ | ✅ | ✅ |
| | `/test:gherkin {feature}` | Generate Gherkin BDD scenarios | — | — | ✅ | ✅ | ✅ |
| | `/test:performance` | Performance test plan | — | — | — | — | ✅ |
| | `/test:contract` | API contract tests (Pact) | — | — | — | — | ✅ |
| | `/test:data` | Test data catalog (factories/fixtures) | — | — | — | ✅ | ✅ |
| **Review** | `/review:security {scope}` | 4-domain security review | — | — | ✅ | ✅ | ✅ |
| | `/review:accessibility {scope}` | WCAG 2.2 AA audit | — | — | ✅ | ✅ | ✅ |
| | `/review:docs {scope}` | Documentation audit | — | — | ✅ | ✅ | ✅ |
| | `/review:observability {scope}` | Three-pillar telemetry check | — | — | ✅ | ✅ | ✅ |
| **Refactor** | `/refactor:analyze {scope}` | Detect smells, map techniques | — | ✅ | ✅ | ✅ | ✅ |
| | `/refactor:plan {scope}` | Generate refactoring plan | — | ✅ | ✅ | ✅ | ✅ |
| **Retro** | `/retro:run` | Sprint retrospective | — | — | — | ✅ | ✅ |
| | `/retro:course-correct` | Mid-sprint course correction | — | — | — | — | ✅ |
| **System** | `/status` | Project state and next steps | ✅ | ✅ | ✅ | ✅ | ✅ |
| | `/help` | Contextual help | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Builder** | `/builder:create-agent` | Create custom agent | — | ✅ | ✅ | ✅ | ✅ |
| | `/builder:create-workflow` | Create custom workflow | — | ✅ | ✅ | ✅ | ✅ |
| | `/builder:create-template` | Create custom template | — | ✅ | ✅ | ✅ | ✅ |

---

### 4.2 Agent Activation Matrix

Which agents are active at each tier:

| Agent | L0 | L1 | L2 | L3 | L4 | Mode |
|-------|----|----|----|----|-----|------|
| Project Setup | ✅ | ✅ | ✅ | ✅ | ✅ | Interactive |
| Analyst | — | — | — | ✅ | ✅ | Interactive |
| Product Manager | — | ⚠️¹ | ✅ | ✅ | ✅ | Interactive |
| Validator | — | — | ✅ | ✅ | ✅ | Always Autonomous |
| Architect | — | — | ✅ | ✅ | ✅ | Interactive |
| UX Designer | — | — | — | ✅ | ✅ | Interactive |
| Scrum Master | — | — | ✅ | ✅ | ✅ | Interactive |
| Backend Developer | ✅ | ✅ | ✅ | ✅ | ✅ | Always Autonomous |
| Frontend Developer | ✅ | ✅ | ✅ | ✅ | ✅ | Always Autonomous |
| Test Engineer | ✅² | ✅ | ✅ | ✅ | ✅ | Interactive |
| Code Reviewer | — | ✅ | ✅ | ✅ | ✅ | Always Autonomous |
| Security Reviewer | — | — | ✅ | ✅ | ✅ | Always Autonomous |
| Accessibility Checker | — | — | ✅ | ✅ | ✅ | Always Autonomous |
| Documentation Reviewer | — | — | ✅ | ✅ | ✅ | Interactive |
| Process Analyst | — | — | — | ✅ | ✅ | Interactive |
| Builder | — | ✅ | ✅ | ✅ | ✅ | Interactive |

¹ L1: PM role is handled by the Build agent (spec creation), not standalone
² L0: Test Engineer is implicit (existing tests run, no new tests generated)

---

### 4.3 Artifact Output Map

Where each phase writes its artifacts:

| Phase | Output File | Directory | Format | Used By |
|-------|------------|-----------|--------|---------|
| Discover | `research-brief.md` | `_praxis-output/discovery/` | Markdown | Plan phase |
| Plan (L0-L1) | `product-brief.md` | `_praxis-output/planning/` | Markdown | Validate, Architect |
| Plan (L2+) | `PRD.md` | `_praxis-output/planning/` | Markdown | Validate, Architect, Stories |
| Plan (L4) | `PRFAQ.md` | `_praxis-output/planning/` | Markdown | Discover, Plan |
| Validate | Annotated PRD | `_praxis-output/planning/` | Markdown | Architect |
| Architect | `architecture.md` | `_praxis-output/architecture/` | Markdown | Design, Stories, Build |
| Architect | `ADR-{NNN}.md` | `_praxis-output/architecture/adrs/` | Markdown | Reference |
| Design | `ux-design.md` | `_praxis-output/design/` | Markdown | Stories, Frontend Build |
| Stories | `STORY-{NNN}.md` | `_praxis-output/stories/epics/{epic}/` | Markdown | Build, Test |
| Stories | `sprint-plan.yaml` | `_praxis-output/stories/` | YAML | Build, Retro |
| Build (L1) | `SPEC-{NNN}.md` | `.gemini/specs/` | Markdown | Build |
| Test | Test files | `tests/` (project structure) | Code | Review |
| Test | Coverage report | `_praxis-output/reviews/` | Markdown | Review |
| Review | `security-review-{date}.md` | `_praxis-output/reviews/` | Markdown | Remediation |
| Review | `accessibility-review-{date}.md` | `_praxis-output/reviews/` | Markdown | Remediation |
| Review | `doc-review-{date}.md` | `_praxis-output/reviews/` | Markdown | Remediation |
| Review | `code-review-{date}.md` | `_praxis-output/reviews/` | Markdown | Remediation |
| Review | `observability-check-{date}.md` | `_praxis-output/reviews/` | Markdown | Remediation |
| Refactor | `refactoring-analysis-{date}.md` | `_praxis-output/reviews/` | Markdown | Remediation |
| Retro | `retro-sprint-{N}.md` | `_praxis-output/retro/` | Markdown | Next sprint |
| Status | `status.yaml` | `_praxis-output/` | YAML | All phases |
| Audit | `session-{date}.yaml` | `_praxis-output/audit/` | YAML | Compliance |

---

### 4.4 Governance Checklist

Quick-reference DoR/DoD checklists per tier:

#### DoR Quick Reference

| Criterion | L0 | L1 | L2+ |
|-----------|----|----|-----|
| Single-file change | ✅ Required | — | — |
| ≤3 files identified | — | ✅ Required | — |
| Clear purpose (1-2 sentences) | ✅ | ✅ | ✅ |
| No public contract change | ✅ | ✅ | — (allowed) |
| ≥1 verifiable AC | — | ✅ | ✅ (in GWT format) |
| INVEST compliant | — | — | ✅ |
| IEEE 830 quality | — | — | ✅ |
| Entities defined | — | — | ✅ |
| Happy + error paths | — | — | ✅ |
| NFRs measurable | — | — | ✅ |
| No conflicts | — | — | ✅ |
| What/Where/Why answered | — | — | ✅ |

#### DoD Quick Reference

| Criterion | L0 | L1 | L2+ |
|-----------|----|----|-----|
| Compiles | ✅ | ✅ | ✅ |
| Formatted | ✅ | ✅ | ✅ |
| Tests pass (existing) | ✅ | ✅ | ✅ |

> **"Tests pass"** at every level means the **full project test suite** — not just tests for the affected scope. Every test that existed before the change must still pass. This is enforced at Gate 7 (Build) and Gate 8 (Test) as a blocking check.

| No secrets | ✅ | ✅ | ✅ |
| Input safe | ✅ | ✅ | ✅ |
| No sensitive logs | ✅ | ✅ | ✅ |
| ≥1 test covers change | — | ✅ | ✅ |
| Linter clean | — | ✅ | ✅ |
| [if AI] LLM output safe | — | ✅ | ✅ |
| Spec completed | — | ✅ | — |
| Unbounded queries blocked | ✅ | ✅ | ✅ |
| Efficient patterns | — | ✅ | ✅ |
| Caching strategy defined | — | — | ✅ |
| No polling where events exist | — | — | ✅ |
| Type checker (strict) | — | — | ✅ |
| CC ≤ 10 | — | — | ✅ |
| Architecture followed | — | — | ✅ |
| ≥80% line / ≥70% branch | — | — | ✅ |
| Security review (0 C/H) | — | — | ✅ |
| A11y review (0 A/AA) | — | — | ✅ |
| Docstrings complete | — | — | ✅ |
| Conventional commits | — | — | ✅ |
| Checkpoint created | — | — | ✅ |
| Story → requirement traced | — | — | ✅ |
| `status.yaml` updated | — | — | ✅ |

---

## Appendix

### A. Glossary

| Term | Definition |
|------|-----------|
| **AC** | Acceptance Criteria — testable conditions for requirement satisfaction |
| **ADR** | Architecture Decision Record — documents a significant technology choice |
| **Artifact** | Output document or file produced by a phase |
| **Artifact Chain** | The sequence of artifacts flowing between phases |
| **Batch Limit** | Maximum 500 lines of generated code per invocation |
| **CC** | Cyclomatic Complexity — measure of code path complexity |
| **Checkpoint** | Named snapshot at a gate boundary; enables rollback |
| **DoD** | Definition of Done — criteria that must be met for completion |
| **DoR** | Definition of Ready — criteria that must be met before starting |
| **DORA** | DevOps Research and Assessment — industry benchmark framework |
| **FR** | Functional Requirement — describes what the system should do |
| **Gate** | Quality checkpoint at phase boundaries; blocks on failure |
| **Green by Design** | PRAXIS sustainability principle — preventing computational waste through structural enforcement rather than measurement |
| **GWT** | Given-When-Then — acceptance criteria format |
| **INVEST** | Independent, Negotiable, Valuable, Estimable, Small, Testable |
| **ISTQB** | International Software Testing Qualifications Board |
| **JIT** | Just-In-Time — loading context only when needed |
| **MoSCoW** | Must/Should/Could/Won't — prioritization framework |
| **NFR** | Non-Functional Requirement — quality attribute (performance, security, etc.) |
| **PRFAQ** | Press Release / FAQ — Amazon's "Working Backwards" method |
| **SRP** | Single Responsibility Principle — one reason to change |
| **SOLID** | SRP + Open/Closed + Liskov + Interface Segregation + Dependency Inversion |
| **Tier/Level** | Scale classification (0–4) determining active phases and governance |
| **WCAG** | Web Content Accessibility Guidelines |

### B. Template Reference

| Template | Purpose | Used By | Location |
|----------|---------|---------|----------|
| `architecture.md` | System design document | `/architect:design` | `_praxis/templates/` |
| `prd.md` | Comprehensive requirements | `/plan:prd` | `_praxis/templates/` |
| `product-brief.md` | Lightweight requirements | `/plan:brief` | `_praxis/templates/` |
| `story.md` | Full story with AI Impl Spec | `/stories:breakdown` (L2+) | `_praxis/templates/` |
| `story-lite.md` | Lightweight spec | `/build:spec` (L0-L1) | `_praxis/templates/` |
| `test-strategy.md` | Test planning document | `/test:strategy` | `_praxis/templates/` |
| `security-review.md` | Security findings report | `/review:security` | `_praxis/templates/` |
| `retrospective.md` | Sprint retrospective | `/retro:run` | `_praxis/templates/` |

### C. Platform Adaptation Checklist

Use this checklist when implementing PRAXIS on a new tool/platform:

**Foundation (Required for any tier):**
- [ ] Agent can read project files
- [ ] Agent can write/edit project files
- [ ] Agent can run terminal commands
- [ ] Agent has access to project context (architecture, conventions)

**Tier 1+ (Spec-based workflow):**
- [ ] Agent can create new files (specs, tests)
- [ ] Agent supports multi-turn conversation or workflows
- [ ] Story-lite template is available as context
- [ ] DoR/DoD checklists are in system prompt or context

**Tier 2+ (Full governance):**
- [ ] Multiple agent roles configurable (or role-switching via prompts)
- [ ] Context files loadable per phase (architecture, guidelines, knowledge base)
- [ ] Validation prompts between phases (gate enforcement)
- [ ] Pre-commit hook for Gate 7 (formatter + linter + type checker)
- [ ] Story / canvas template with REASONS sections available
- [ ] Security review checklist (minimum OWASP Web Top 10) available

**Tier 3+ (Full pipeline):**
- [ ] 10 sequential phases manageable across sessions
- [ ] Session persistence / state tracking (status.yaml equivalent)
- [ ] JIT knowledge loading (or pre-select relevant catalogs per phase)
- [ ] Checkpointing / rollback capability (Git-based minimum)
- [ ] Audit trail logging

**Tier 4 (Enterprise):**
- [ ] Multi-sprint state tracking across sessions
- [ ] Async / parallel agent execution (or manual parallelization)
- [ ] Performance test tool integration
- [ ] Contract test generation capability
- [ ] CI/CD pipeline integration for automated gates

---

### 3.11 Orchestration as Code

PRAXIS v1.1 replaces the orchestrator agent with a **State Engine** — deterministic routing through TOML commands, hooks, and the rulebook at `_praxis/governance/orchestration-rules.md`. No agent decides "what comes next" via LLM judgment.

#### Why this exists

The "orchestrator-as-prompt" antipattern is well-documented: an LLM asked to dispatch other LLMs hallucinates routing decisions, drifts from its role, and consumes tokens deciding things that should be pure lookup. PRAXIS v1.0 had this problem — every `/status` invocation re-derived routing from prose. v1.1 makes routing a table.

#### The rulebook structure

`_praxis/governance/orchestration-rules.md` is system law (Layer 1 + Layer 3) — not a persona. It contains:

1. **§1 State variables** — exact keys read from `status.yaml`: `project.level`, `phases.{name}.status`, `current.phase`, `gates.gate_{N}.status`, `gates.gate_{N}.score`, `gates.gate_{N}.blocking_findings`, `metrics.gates_passed`, `last_classification`, `routing.next_command`.
2. **§2 Phase transition table** — IF/THEN rows. `(current_phase, gate_status, project.level)` → `(next_command, agent, approval_mode)`. Tier-aware skip resolution consults `config.yaml.project.phase_skip_rules`.
3. **§3 Gate verdict schema** — every gate emits a structured block with `status`, `score`, `blocking_findings`, `reasons[].code`, `reasons[].detail`, `reasons[].artifact`, optional `canvas_drift`. Reason codes are stable strings (`EDGE_CASE_MISSING_FROM_SAFEGUARDS`, `OPERATIONS_NOT_IMPLEMENTED`, `SAFEGUARD_VIOLATION`, `CANVAS_DRIFT_REFACTOR`, `READINESS_BELOW_THRESHOLD`, `COVERAGE_BELOW_THRESHOLD`, `CRITICAL_OR_HIGH_FINDINGS`, `BATCH_LIMIT_EXCEEDED`, `INPUT_VALIDATION_MISSING`, `SECRET_DETECTED`).
4. **§4 SYNC routing** — see §3.12 (SPDD).
5. **§5 Status update protocol** — extends `_praxis/helpers.md#status-update-protocol`. After each gate, the gate-verdict script writes the verdict block + checkpoint name to status.yaml. Agents never own these writes.
6. **§6 Agent dispatch contract** — TOML commands load only the specific agent + workflow + helpers needed; commands terminate without recommending the next phase. Engine decides via §2.
7. **§7 HITL gate anchors** — Gate 6 canvas approval is binding. `approve_always` rows in §2 preserve user confirmation. Anti-regression baseline (full test suite) precedes Gate 7.
8. **§8 Extension points** — Builder edits §2 and §3. Builder NEVER creates an "orchestrator", "coordinator", or "router" agent.

#### Implementation

| Surface | Mechanism |
|---|---|
| Routing query | `/status` (Gemini) and `.agents/workflows/status.md` (Antigravity) — table lookup; no inference |
| Pure router | `/praxis:next` and `.agents/workflows/praxis-next.md` — single-line output, hooks parse it |
| Verdict writer | `.gemini/scripts/gate-verdict.{sh,ps1}` — pure shell + yq, zero LLM tokens |
| Drift detection | `.gemini/scripts/sync-check.{sh,ps1}` — AfterTool hook on source-file writes |
| Hooks | `.gemini/settings.json` AfterTool entries invoke verdict + sync-check + canvas-audit scripts |

#### Custom orchestration extensions

Builders extend the engine by editing `orchestration-rules.md`:
1. Add a row to §2 for a new phase transition.
2. Add a reason code to §3 if the new workflow can fail in a new way.
3. Create the TOML command at `.gemini/commands/{phase}/{name}.toml`.
4. Verify the gate-verdict script handles the new reason code (extend if needed).

**Forbidden:** Creating an agent that decides phase routing via LLM judgment.

---

### 3.12 Structured-Prompt Driven Development (SPDD)

PRAXIS v1.1 integrates the SPDD methodology (Wei Zhang & Jessie Jie Xia, martinfowler.com/articles/structured-prompt-driven) — treating the structured prompt as a first-class, versioned implementation artifact that anchors collaboration on intent before code.

#### Three pillars

1. **REASONS Canvas as the binding spec** — see §3.5. R/E/A/S/O/N/Safeguards. Tier-gated rendering (slim/embedded/external).
2. **Sync-not-Handoff** — when Gate 7/8 fails for a SYNC-class reason, the engine routes the canvas update path, not a code patch.
3. **HA Skills (Human-AI competencies) as Gate 6 criteria** — explicit failure conditions in `_praxis/governance/definition-of-ready.md`.

#### SPDD 6-step workflow → PRAXIS phase mapping

| SPDD Step | PRAXIS phase / artifact | Implementation |
|---|---|---|
| 1. Create initial requirements | Phase 2 (Plan) — PRD with FR-NNN | Product Manager |
| 2. Clarify analysis (DoD) | Phase 3 (Validate) — annotated PRD; canvas §R DoD with testable scenarios | Validator + Scrum Master |
| 3. Generate analysis context | Phase 4 (Architect) — architecture.md; canvas §A Approach + §E Entities | Architect (informs Scrum Master) |
| 4. Generate structured prompt | Phase 6 (Stories) — REASONS Canvas | Scrum Master (`/stories:breakdown`) |
| 5. Generate code | Phase 7 (Build) — code from §O Operations | Backend / Frontend Developer (`/build:story`) |
| 6. Generate unit tests | Phase 8 (Test) — tests derived from §R AC + §O + §Safeguards | Test Engineer (`/test:generate`) |

#### HA Skills → Gate 6 criteria

| Skill | Operationalization | Failure code |
|---|---|---|
| **HA-1 Abstraction First** | Canvas §E and §S are complete BEFORE §O is written. Author order in the canvas reflects this. Every Operation references only entities/files present in §E/§S. | `ABSTRACTION_FIRST_VIOLATED` |
| **HA-2 Intent Alignment** | HITL approval signature on the canvas (`approved_by`, `approved_at`, `canvas_version`) is the binding Gate 6 verdict. Code regeneration is autonomous within the canvas's bounds. Any further behavioral change requires SYNC-1 + re-approval. | `CANVAS_NOT_APPROVED` |
| **HA-3 Iterative Review** | HITL effort moves left — humans review the canvas, not raw code. Operations are method-level (callable signatures + step-by-step bodies). Norms are JIT-linked, not pasted. | `OPERATIONS_NOT_METHOD_LEVEL` |

#### Sync-not-Handoff (Rules SYNC-1 and SYNC-2)

**Rule SYNC-1 — Logic Correction (Canvas → Code):**

- **Trigger:** Gate 7 or Gate 8 fails with reason in `{EDGE_CASE_MISSING_FROM_SAFEGUARDS, OPERATIONS_NOT_IMPLEMENTED, SAFEGUARD_VIOLATION}`.
- **Action:** State Engine routes to `/spdd:prompt-update {story-id}`. Developer agent is **forbidden** from patching code in place.
- **Procedure:**
  1. Scrum Master updates the canvas (Operations and/or Safeguards).
  2. Canvas-audit hook writes a `canvas_events: { event: updated, sync_direction: SYNC-1 }` entry.
  3. Engine re-invokes Gate 6 against the updated canvas (HITL re-approval).
  4. On Gate 6 pass, engine re-enters `/build:story` to regenerate from the corrected canvas.
- **Rationale:** Patching costs 5–10× the tokens of regenerating from a corrected canvas. SPDD: "When reality diverges, fix the prompt first — then update the code."

**Rule SYNC-2 — Refactor (Code → Canvas):**

- **Trigger:** Non-behavioral change to a file mapped in canvas §S (rename, extract method, magic-number-to-constant).
- **Action:** Refactor PR fails Gate 7 until `/spdd:sync` runs and the canvas §S reflects the change. **Operations and Safeguards must NOT be modified by SYNC-2** — those are behavior-bearing and require SYNC-1.

#### Granularity rules (from SPDD)

- User stories follow INVEST (1–5 days of work).
- Operations decompose to method-level detail.
- Each canvas revision addresses specific, localized changes — never wholesale regeneration.
- Decomposition is required: large cross-domain scope is broken into smaller, self-contained units.

#### Two new commands

| Command | Purpose | Approval mode |
|---|---|---|
| `/spdd:prompt-update {story-id}` | Update canvas after Gate 7/8 fail (SYNC-1) | `approve_always` (re-approval mandatory) |
| `/spdd:sync {story-id}` | Mirror non-behavioral refactors into canvas §S (SYNC-2) | `auto_edit` |

#### Code Reviewer's 9th dimension: Canvas-Code Sync

Every code review verifies:
- Every §O Operation is implemented (else `OPERATIONS_NOT_IMPLEMENTED`)
- No §Safeguards violations (else `SAFEGUARD_VIOLATION`)
- Every test traces to §R/§O/§Safeguards (else `EDGE_CASE_MISSING_FROM_SAFEGUARDS`)
- §S file map matches actual files (else `CANVAS_DRIFT_REFACTOR`)
- Sync trail intact: behavior changes have SYNC-1 events, refactors have SYNC-2 events

Canvas-Code Sync findings route to `/spdd:prompt-update` (logic) or `/spdd:sync` (refactor). The Code Reviewer never proposes in-place edge-case patches.

#### Canvas evolution as version-controlled artifact

The L3/L4 split (standalone canvas file) operationalizes the SPDD principle: **prompts are first-class, versioned delivery artifacts**. At scale, canvas updates produce isolated git diffs — reviewers can read "what changed in the spec for STORY-042" without scrolling through unrelated story metadata.

#### Cross-iteration closure

Within a sprint: SYNC-1 (logic) and SYNC-2 (refactor) prevent silent drift between canvas and code.
Across sprints: accumulated canvases (domain models, decisions, norms) become starting context for the next enhancement. The Process Analyst's canvas-churn report (§3.13) summarizes patterns surfaced across the sprint, fed JIT into the next `/stories:breakdown` — closing the SPDD "iterative review across iterations" loop without re-loading full canvas history.

---

### 3.13 Canvas Audit & Churn Metrics

Canvas events (created / updated / synced) are tracked as **first-class audit entries**. The Process Analyst (Phase 10 owner) consumes them to compute canvas-churn metrics — a leading indicator of abstraction quality.

#### Audit event schema

```yaml
canvas_events:
  - id: "evt-{ulid}"
    timestamp: "{ISO-8601}"
    story_id: "STORY-NNN"
    canvas_path: "<resolved path>"
    event: "created" | "updated" | "synced"
    sync_direction: "SYNC-1" | "SYNC-2" | null    # null only for "created"
    trigger: "stories:breakdown" | "spdd:prompt-update" | "spdd:sync" | "gate-7-fail" | "gate-8-fail" | "manual"
    sections_changed: ["R", "E", "A", "S", "O", "N", "Safeguards"]
    diff_hash: "sha256:..."                       # canonical hash
    actor: "scrum-master" | "code-reviewer" | "human"
    gate_context:                                  # populated when triggered by gate failure
      gate: 7 | 8
      reason_code: "<from §3.11 reason-code list>"
```

#### Triggers and writers

| Command / event | Event type | sync_direction | Writer |
|---|---|---|---|
| `/stories:breakdown` writes a new canvas | `created` | `null` | `audit-canvas.{sh,ps1}` (zero LLM tokens) |
| `/spdd:prompt-update` updates a canvas | `updated` | `SYNC-1` | same |
| `/spdd:sync` mirrors a refactor into canvas | `synced` | `SYNC-2` | same |
| `sync-check` hook detects drift | `updated` | `SYNC-2` | same (trigger: `manual`) |

Events accumulate in `_praxis-output/audit/session-{date}.yaml` under a `canvas_events:` block (additive — does not displace existing audit fields). Optionally, `config.yaml.canvas_health.audit_events_dir` enables a dedicated stream directory for high-volume installations.

#### Canvas-churn metrics

**Per-story signals:**
- `canvas_updates_count` — total `updated` events
- `sync_events_count` — total `synced` events
- `gate_triggered_updates` — updates triggered by Gate 7/8 fails (vs. proactive refinement)
- `sections_volatility` — top-3 most-changed sections (heatmap input)
- `time_to_first_pass` — duration from canvas `created` to first Gate 7 `pass`

**Per-sprint aggregates:**
- `mean_canvas_updates_per_story` — sprint health KPI
- `high_churn_stories` — stories with `canvas_updates_count > config.canvas_health.high_churn_threshold` (default: 2)
- `safeguards_late_addition_rate` — % of canvases where Safeguards first appeared in a gate-triggered update (proxy for missed-upfront-thinking)
- `sync_1_to_sync_2_ratio` — high SYNC-1 ratio indicates under-specified canvases at story-creation time

#### Process Analyst's three retro outputs

| Output | Path | Audience |
|---|---|---|
| Retrospective | `_praxis-output/retro/retro-sprint-{N}.md` | Team — what went well/badly + action items |
| Course Correction | `_praxis-output/retro/course-correction-{N}.md` | Sprint plan adjustments with quantitative justification |
| **Canvas Churn Report** | `_praxis-output/retro/canvas-churn-{N}.md` | Engineering leads — abstraction-quality trends, stories to flag for re-templating, training signal for Scrum Master prompts |

#### Canvas-churn report shape

```markdown
# Canvas Churn Report — Sprint {N}

## Summary
- Mean canvas updates per story: {value}
- High-churn stories (> {threshold}): {count} of {total}
- Safeguards late-addition rate: {pct}%
- SYNC-1 / SYNC-2 ratio: {ratio}

## High-Churn Stories
| Story | Updates | Sync-1 | Sync-2 | Volatile Sections | Time to First Pass |
| STORY-NNN | n | n | n | O, Safeguards, S | Xh Ym |

## Section Heatmap
1. {Section} — {N updates}
2. ...

## Patterns to Surface to Scrum Master (next sprint JIT input)
- "auth flows consistently miss Safeguards on token expiry" → recommend pre-loading `web-security-guidelines.md#token-handling` in canvases for this domain

## Recommendations
- Concrete: re-template story X / adjust DoR Gate 6 criterion / load Y guideline by default in domain Z
```

#### The cross-iteration loop

The "Patterns to Surface" section is JIT-loaded by the Scrum Master at the start of the next sprint's `/stories:breakdown` (per `_praxis/agents/scrum-master.md`). Surfaced patterns become input to next-sprint canvas authoring — closing SPDD's "iterative review across iterations" loop without burning context every sprint. Only the report's summary is loaded; full canvas history stays out of the context window.

#### Configuration (`_praxis/config.yaml`)

```yaml
canvas_health:
  high_churn_threshold: 2        # canvas_updates_count > N triggers high_churn flag
  safeguards_late_max_pct: 30    # % above which churn report flags abstraction debt
  audit_events_dir: "_praxis-output/audit/canvas-events/"   # optional dedicated dir
```

---

> **HTML Documentation**: Open `praxis-docs.html` in a browser (served via local HTTP) for an interactive view with sidebar navigation, search, Mermaid diagram rendering, and tabbed Core/Google Ecosystem sections.

---

*End of PRAXIS Framework — Core Reference Manual*

