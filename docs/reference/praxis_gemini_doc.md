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

# PRAXIS Framework — Google Ecosystem Implementation Guide

> **Version**: 1.1 | **Date**: May 2026
> **Type**: Google Ecosystem Implementation Manual
> **Companion**: See `praxis_core_doc.md` for the model-agnostic core reference.
> **Google Tools Covered**: Gemini CLI, Gemini Code Assist, Google Antigravity IDE, Jules
>
> **v1.1 ecosystem changes**:
> - **State Engine** implemented via TOML commands + AfterTool hooks. New scripts: `gate-verdict.{sh,ps1}`, `sync-check.{sh,ps1}`, `audit-canvas.{sh,ps1}`. New commands: `/praxis:next`, `/spdd:prompt-update`, `/spdd:sync` (41 commands total).
> - **Antigravity**: orchestrator skill removed; `process-analyst/SKILL.md` added; new workflows `praxis-next.md`, `spdd-prompt-update.md`, `spdd-sync.md`.
> - **Jules Input Contract**: Jules consumes an approved REASONS Canvas (path resolved by tier); on Safeguard violation it HALTS and PR-comments — never patches.
> - **Code Assist**: positioned as the "Iterative Review" surface for canvas refinement (HA-3) before passing to Gemini CLI / Jules for code generation.
> - New sections: §3.6.x State Engine Implementation, §3.7.x SPDD Commands, §3.8.x Canvas Audit Pipeline.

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
  - [3.6 Ecosystem Integration Matrix](#36-ecosystem-integration-matrix)
  - [3.7 Green by Design](#37-green-by-design)
  - [3.8 Safe by Design](#38-safe-by-design)
  - [3.9 Refactoring — Guided Code Health](#39-refactoring--guided-code-health)
  - [3.10 Observability — Three-Pillar Telemetry](#310-observability--three-pillar-telemetry)
  - [3.11 Orchestration as Code (NEW v1.1)](#311-orchestration-as-code)
  - [3.12 Structured-Prompt Driven Development (SPDD) (NEW v1.1)](#312-structured-prompt-driven-development-spdd)
  - [3.13 Canvas Audit & Churn Metrics (NEW v1.1)](#313-canvas-audit--churn-metrics)
- [4. Quick Reference](#4-quick-reference)
  - [4.1 Complete Command Reference](#41-complete-command-reference)
  - [4.2 Agent Activation Matrix](#42-agent-activation-matrix)
  - [4.3 Artifact Output Map](#43-artifact-output-map)
  - [4.4 Governance Checklist](#44-governance-checklist)
- [Appendix](#appendix)
  - [A. Glossary](#a-glossary)
  - [B. Template Reference](#b-template-reference)
  - [C. Google Tool Feature Comparison Matrix](#c-google-tool-feature-comparison-matrix)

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

#### Google Ecosystem Implementation

This document covers the complete implementation of PRAXIS on **four Google AI development tools**:

| Tool | Role in PRAXIS | Key Mechanism | Governance Layers |
|------|---------------|---------------|-------------------|
| **Gemini CLI** | Primary State Engine surface (TOML + hooks; deterministic routing — no LLM persona) | TOML custom commands, `GEMINI.md` context hierarchy, hooks (`gate-verdict`, `sync-check`, `canvas-audit`), checkpointing, plan mode | All 4 layers (full enforcement) |
| **Gemini Code Assist** | IDE development accelerator | `GEMINI.md` context injection, agent mode, MCP integration | Layers 1–2 (behavioral) |
| **Google Antigravity** | IDE with native agent framework | `.agents/rules/`, `.agents/workflows/`, `.agents/skills/`, permissions, sandboxing | All 4 layers (via agent config) |
| **Jules** | Async autonomous agent | `AGENTS.md` inline rules, prompt templates, VM isolation, scheduled tasks | Layers 1–3 (no phase-contextual) |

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

#### Google Ecosystem Layer Coverage

| Layer | Gemini CLI | Code Assist | Antigravity | Jules |
|-------|-----------|-------------|-------------|-------|
| **Layer 1: Methodology** | ✅ Full (TOML commands, GEMINI.md) | ⚠️ Partial (GEMINI.md only) | ✅ Full (.agents/ + rules) | ⚠️ Partial (AGENTS.md inline) |
| **Layer 2: Governance** | ✅ Full (@-imports load all docs) | ⚠️ Partial (GEMINI.md refs) | ✅ Full (rules + skills) | ⚠️ Partial (inline in AGENTS.md) |
| **Layer 3: Infrastructure** | ✅ Full (settings.json, hooks, sandbox, checkpoints) | ⚠️ Limited (IDE settings only) | ✅ Full (permissions, sandbox, agent modes) | ✅ Native (VM isolation) |
| **Layer 4: Phase-Contextual** | ✅ Full (approval_mode per phase) | ❌ None (no phase awareness) | ✅ Full (agent modes per task) | ❌ Manual (user sets context in prompt) |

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

| # | Phase | Lead Agent | Gemini CLI Command | Gate Checkpoint |
|---|-------|-----------|-------------------|-----------------|
| 1 | **Discover** | Analyst | `/discover:brainstorm`, `/discover:research`, `/discover:domain` | `praxis-gate-1-discover` |
| 2 | **Plan** | Product Manager | `/plan:brief`, `/plan:prd`, `/plan:prfaq` | `praxis-gate-2-plan` |
| 3 | **Validate** | Validator | `/validate:requirements` | `praxis-gate-3-validate` |
| 4 | **Architect** | Architect | `/architect:design`, `/architect:readiness` | `praxis-gate-4-architect` |
| 5 | **Design** | UX Designer | `/design:ux` | `praxis-gate-5-design` |
| 6 | **Stories** | Scrum Master | `/stories:breakdown`, `/stories:sprint` | `praxis-gate-6-stories` |
| 7 | **Build** | Backend/Frontend Dev | `/build:story {id}`, `/build:quick {desc}`, `/build:spec {desc}` | `praxis-gate-7-build` |
| 8 | **Test** | Test Engineer | `/test:strategy`, `/test:generate`, `/test:gherkin`, `/test:performance` | `praxis-gate-8-test` |
| 9 | **Review** | Security/Accessibility/Docs | `/review:security`, `/review:accessibility`, `/review:docs` | `praxis-gate-9-review` |
| 10 | **Retro** | Process Analyst | `/retro:run`, `/retro:course-correct` | `praxis-gate-10-retro` |

**Gate Protocol**: At every phase boundary, the framework: (1) runs automated criteria evaluation → (2) reports PASS or FAIL with details → (3) on PASS: creates checkpoint, updates `status.yaml`, recommends next phase → (4) on FAIL: reports specific failures with remediation guidance, blocks progress.

---

### 1.7 The 5-Level Scale Adaptation

Not every project needs all 10 phases. PRAXIS uses a **5-level scale** that determines which phases run and how much governance is applied:

| Level | Name | Scope | Max Files | Project Type | Phases Active | Phases Skipped | Gemini CLI Entry |
|-------|------|-------|-----------|-------------|---------------|----------------|------------------|
| **0** | Micro | 1 file | 1 | Bug fix, hotfix | Build + Test | 8 phases skipped | `/build:quick {desc}` |
| **1** | Small | ≤3 files | 3 | Single feature | Plan → Build → Test → Review | 4 phases skipped | `/build:spec {desc}` |
| **2** | Medium | ≤10 files | 10 | Feature set | Plan → ... → Review | 1 phase skipped | `/plan:brief` |
| **3** | Large | ≤40 files | 40 | System increment | All 10 phases | None | `/discover:research` |
| **4** | Enterprise | >40 files | Unlimited | Full product | All 10 + sprint cycles | None | `/discover:brainstorm` |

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

**Prospective** (before work begins): Use `/task:classify` to evaluate 6 criteria:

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

#### Gemini Ecosystem Context File Hierarchy

In addition to PRAXIS artifacts, the Google ecosystem uses a **context file hierarchy** that auto-loads based on working directory:

```
project-root/
├── GEMINI.md              ← Root context: methodology, golden rules, command reference
├── AGENTS.md              ← Jules-compatible: inline rules, DoD, coding standards
├── JULES.md               ← Jules integration guide: prompt templates, setup scripts
├── .gemini/
│   ├── settings.json      ← Infrastructure: approval modes, hooks, sandboxing
│   ├── commands/           ← TOML custom command definitions (Gemini CLI only)
│   ├── context/            ← Project-specific context (tech stack, domain knowledge)
│   └── specs/              ← Lightweight specs for Level 0–1 tasks
├── .agents/                ← Antigravity IDE integration
│   ├── rules/              ← Agent behavioral rules
│   ├── workflows/          ← Markdown-based workflow definitions
│   └── skills/             ← Auto-discovered skill files
├── backend/
│   └── GEMINI.md           ← Auto-loaded when working in backend/
├── frontend/
│   └── GEMINI.md           ← Auto-loaded when working in frontend/
└── tests/
    └── GEMINI.md           ← Auto-loaded when working in tests/
```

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

**Gemini ecosystem enforcement**: Golden Rules are loaded via `GEMINI.md` `@_praxis/governance/golden-rules.md` import for Gemini CLI/Code Assist, inlined directly in `AGENTS.md` for Jules (since Jules cannot follow `@{...}` file imports), and placed in `.agents/rules/` for Antigravity.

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

| Phase | Approval Mode | Tool Access | Gemini CLI Setting | Rationale |
|-------|--------------|-------------|-------------------|-----------|
| Discover / Plan | `approve_always` | Read-only | `"approval_mode": "approve_always"` | Critical decisions — human reviews everything |
| Validate | `approve_always` | Read-only | `"approval_mode": "approve_always"` | Quality gate — assessment only |
| Architect / Design | `approve_always` | Read + write artifacts | `"approval_mode": "approve_always"` | Foundational decisions need approval |
| Stories | `auto_edit` | Read + write artifacts | `"approval_mode": "auto_edit"` | Formulaic generation — auto-approve safe |
| Build | `auto_edit` | Full (write, terminal, edit) | `"approval_mode": "auto_edit"` | Fast iteration bounded by batch limits |
| Test | `auto_edit` | Full (write, terminal) | `"approval_mode": "auto_edit"` | Test generation safe within scope |
| Review | `approve_always` | Read-only + report write | `"approval_mode": "approve_always"` | Final gate before merge |
| Retro | `approve_always` | Read + write artifacts | `"approval_mode": "approve_always"` | Insights need human validation |

---

## 2. Tier-by-Tier Deep Dive

This section provides an exhaustive breakdown of each tier. Every tier follows the same 5-subsection structure:

1. **Tier Diagram** — Visual overview of the tier's workflow
2. **Step-by-Step Detail** — Detailed explanation of each step with exact Gemini CLI commands
3. **Execution Guide** — How to run it with the Google ecosystem tools
4. **Human-in-the-Loop** — Where and why humans intervene, with Gemini-specific settings
5. **Google Ecosystem Implementation** — Per-tool implementation for Gemini CLI, Code Assist, Antigravity, and Jules *(this subsection is unique to the Gemini doc)*

---

### 2.0 Tier 0 — Micro

> **Scope**: Single-file bug fix, hotfix, or micro-task
> **Max Files**: 1
> **Phases Active**: Plan (lite) + Build + Test (3 of 10)
> **Phases Skipped**: Discover, Validate, Architect, Design, Stories, Review, Retro
> **Typical Duration**: Minutes
> **Gemini CLI Entry**: `/build:quick {description}`
> **Use Cases**: Bug fixes, hotfixes, typo corrections, config changes, small refactors
> **Safe by Design**: Every change — even a 1-line fix — is planned, presented to the user, traced via spec, and validated against the full test suite.

#### 2.0.1 Tier Diagram

##### Mermaid Diagram

```mermaid
graph TD
    Start(["🎯 TIER 0 — MICRO<br/>Single-file bug fix or hotfix<br/><code>/build:quick {desc}</code>"])
    Start --> DoR{"DoR L0 Check<br/>✓ Single file?<br/>✓ Clear purpose?<br/>✓ No API changes?"}

    DoR -->|FAIL| Escalate["⬆️ Escalate to Tier 1+<br/>Use /build:spec or /plan:brief"]
    DoR -->|PASS| Plan["STEP 1: PLAN<br/>👤 Backend or Frontend Dev<br/>━━━━━━━━━━━━━━━━<br/>• Create spec (story-lite)<br/>• Identify blast radius<br/>• Present plan to user<br/>• ⏸️ WAIT for confirmation<br/>• GEMINI.md + layer GEMINI loaded"]

    Plan --> HITL{"🧑 HITL Gate<br/>User confirms plan?"}

    HITL -->|REJECT| Revise["Revise plan<br/>→ Return to Plan"]
    Revise --> Plan
    HITL -->|APPROVE| Baseline["STEP 2: TEST BASELINE<br/>Run full project test suite<br/>━━━━━━━━━━━━━━━━<br/>• Record passing count<br/>• FAIL → STOP"]

    Baseline -->|FAIL| StopBaseline["🛑 STOP<br/>Report pre-existing failures"]
    Baseline -->|PASS| Build["STEP 3: BUILD<br/>👤 Backend or Frontend Dev<br/>━━━━━━━━━━━━━━━━<br/>• Implement fix per spec<br/>• ≤500 lines changed<br/>• GEMINI.md + backend/ or frontend/ GEMINI.md loaded"]

    Build --> Gate7{"GATE 7 Mini-Check<br/>✓ Compiles?<br/>✓ Formatted?<br/>✓ No secrets?<br/>✓ Input safe?<br/>✓ No sensitive logs?"}

    Gate7 -->|FAIL| FixBuild["Fix Issues<br/>→ Return to Build"]
    FixBuild --> Build
    Gate7 -->|PASS| Test["STEP 4: TEST<br/>👤 Test Engineer (implicit)<br/>━━━━━━━━━━━━━━━━<br/>• Run full test suite<br/>• Compare vs. baseline<br/>• tests/GEMINI.md loaded"]

    Test --> Gate8{"GATE 8 Lite<br/>✓ All existing tests pass?<br/>✓ No regressions?"}

    Gate8 -->|FAIL| FixTest["Fix Regressions<br/>→ Return to Build"]
    FixTest --> Build
    Gate8 -->|PASS| DoD{"DoD L0 Check<br/>✓ Compiles<br/>✓ Formatted<br/>✓ Tests pass<br/>✓ No secrets<br/>✓ Input safe<br/>✓ No sensitive logs<br/>✓ Spec archived"}

    DoD -->|PASS| Done(["✅ DONE<br/>Spec completed + commit<br/>+ update status.yaml<br/>Checkpoint: praxis-gate-7-build"])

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
│       /build:quick {description}                     │
│       Single-file bug fix or hotfix                  │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
              ┌─────────────────┐
              │   DoR L0 Check  │
              │ • Single file?  │
              │ • Clear purpose?│
              │ • No API chg?   │
              └───────┬─────────┘
                 PASS │          FAIL → Escalate (/build:spec or /plan:brief)
                      ▼
    ┌────────────────────────────────────┐
    │  STEP 1: PLAN                      │
    │  Agent: Backend/Frontend Dev       │
    │  Context: GEMINI.md + layer GEMINI │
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
    │  Context: GEMINI.md + layer GEMINI │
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
    │  Context: tests/GEMINI.md           │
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
              │ + checkpoint      │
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
| **Gemini CLI** | Agent auto-validates when invoked via `/build:quick`; for manual classification use `/task:classify` |

##### Step 1: PLAN (Spec Creation + Blast Radius + HITL Confirmation)

**Purpose**: Create a traceable spec, analyze blast radius, and confirm the plan with the user before writing any code.

| Aspect | Detail |
|--------|--------|
| **Agent** | Backend Developer (if backend file) or Frontend Developer (if frontend file) — auto-selected by file location |
| **Gemini CLI Command** | `/build:quick Fix the null pointer exception when an expired JWT token is passed to the /auth/refresh endpoint` |
| **Context Loaded** | Root `GEMINI.md` + `backend/GEMINI.md` or `frontend/GEMINI.md` (auto-loaded by directory) + `_praxis/governance/definition-of-done-L0-L1.md` + `_praxis/governance/definition-of-ready-L0-L1.md` + `_praxis/templates/story-lite.md` |
| **Input** | Bug description (from command argument), project context |
| **Process** | (1) Determine next spec number (highest SPEC-NNN + 1) → (2) Read the user's description and locate the affected file → (3) Read existing code in the affected area → (4) Identify affected dependencies (blast radius) → (5) Generate lightweight spec from story-lite template (Level 0 sections) → (6) **Present plan to user**: what will change, blast radius, proposed approach, risks → (7) **WAIT for user confirmation** |
| **Output** | Spec file at `.gemini/specs/SPEC-{NNN}.md` using the story-lite template (Level 0) |
| **Template** | `_praxis/templates/story-lite.md` — lightweight spec with: metadata, what/why, affected file (max 1), affected dependencies, technical context, acceptance criteria (1 AC), security check, verification command, DoD checklist |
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
| **Context Loaded** | Root `GEMINI.md` + `backend/GEMINI.md` or `frontend/GEMINI.md` (auto-loaded by directory) |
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
| **Context Loaded** | `tests/GEMINI.md` (auto-loaded when working in tests/) |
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

- Project is initialized (`/project:setup` completed, `_praxis-output/project-context.md` exists)
- `GEMINI.md` is configured at project root
- The affected file and bug/issue are identified
- Existing test suite is runnable

##### How to Start with Gemini CLI

1. **Open Gemini CLI** in the project directory
2. **Invoke the quick-build command**:
   ```
   /build:quick Fix the null pointer exception when an expired JWT token is passed to the /auth/refresh endpoint
   ```
3. Gemini CLI automatically:
   - Loads `GEMINI.md` (root) → reads golden rules, standards, command reference
   - Loads DoR L0-L1 governance via `@_praxis/governance/definition-of-ready-L0-L1.md`
   - Loads DoD L0-L1 governance via `@_praxis/governance/definition-of-done-L0-L1.md`
   - Loads story-lite template via `@_praxis/templates/story-lite.md`
   - Validates DoR L0 (single file, no API changes)
   - Creates a lightweight spec with blast radius analysis
   - **Presents the plan to the user and waits for confirmation**
   - After confirmation: runs test baseline, implements the fix, runs Gate 7 + full test suite
   - Archives the spec and creates checkpoint on success

##### What to Expect Step-by-Step

| Step | What Happens | Gemini CLI Output | Duration |
|------|-------------|-------------------|----------|
| Context load | GEMINI.md hierarchy loaded | `Reading GEMINI.md...` | Seconds |
| DoR check | Agent confirms task is Tier 0 scope | Agent reports "Level 0 confirmed" or escalates | Seconds |
| Plan | Agent creates spec + blast radius analysis | Spec details + blast radius presented to user | 1–2 minutes |
| **HITL confirmation** | **Agent waits for user to confirm/reject plan** | **"Confirm plan? [Y/N]"** | **User-dependent** |
| Test baseline | Full project test suite runs | Terminal shows test runner output | Depends on suite |
| Build | Agent reads file, applies fix per spec | Code changes shown in diff format; auto-approved via `auto_edit` | 1–3 minutes |
| Gate 7 | Agent runs automated checks + full test suite | Checklist output (PASS/FAIL per criterion) | Seconds |
| Test | Full project test suite executes | Terminal shows test runner output | Depends on suite |
| Gate 8 | Agent confirms full project test suite passes | "All N tests passed" or failure details | Seconds |
| DoD | Agent confirms 8/8 criteria met | Completion summary | Seconds |
| Commit | Agent commits with conventional format | `fix(scope): SPEC-NNN — description` | Seconds |
| Checkpoint | Git checkpoint created | `Checkpoint: praxis-gate-7-build` | Seconds |

##### How to Continue After Completion

- The spec in `.gemini/specs/` is archived with `status: completed`
- The `status.yaml` file is updated with the completed task
- If the fix is insufficient or creates new issues → run another `/build:quick` or escalate with `/build:spec`
- No retrospective is required at Tier 0
- Use `/status` to verify the current project state

##### Troubleshooting

| Issue | Cause | Resolution |
|-------|-------|-----------|
| Agent escalates to Tier 1 | Task exceeds Tier 0 scope (>1 file, API change) | Accept and use `/build:spec` for Tier 1 |
| Gate 7 fails on formatting | Code doesn't match project formatter config | Ensure formatter config exists (`.prettierrc`, `pyproject.toml`) |
| Tests fail after fix | Fix introduced a regression | Review the test failure; adjust the fix |
| Agent modifies wrong file | Ambiguous bug description | Provide explicit file path in the `/build:quick` description |
| Context not loading | `GEMINI.md` missing or misconfigured | Run `/project:verify` to check setup |
| Approval prompts appearing | `approval_mode` set to `approve_always` | For Tier 0, set `"approval_mode": "auto_edit"` in `.gemini/settings.json` |

#### 2.0.4 Human-in-the-Loop Analysis

Tier 0 is designed for **speed with safety** — the human confirms the plan before autonomous execution proceeds.

##### Intervention Points

| Point | Type | Human Action | Why |
|-------|------|-------------|-----|
| **Task description** | Mandatory | Provide clear 1-sentence bug description via `/build:quick` | Agent needs unambiguous intent |
| **Plan confirmation** | **Mandatory** | **Review spec + blast radius → confirm or reject** | **Safe by Design: no code is written without human awareness** |
| **DoR escalation** | Conditional | Accept or override escalation decision | Human may know scope better than agent |
| **Code review** | Recommended | Review the diff before commit | Quick sanity check (optional at Tier 0) |
| **Test failures** | Conditional | Investigate if agent can't resolve | Some regressions need human judgment |

##### Autonomy Configuration — Gemini CLI

| Setting | Tier 0 Value | `.gemini/settings.json` |
|---------|-------------|------------------------|
| Agent mode | **Autonomous** (after HITL confirmation) | N/A (controlled by `config.yaml` `mode_by_level.level_0: autonomous`) |
| Approval mode | **auto_edit** | `{ "approval_mode": "auto_edit" }` |
| Tool access | **Full** (write, terminal, edit) | Default — no tool restrictions needed |

##### Gemini CLI `settings.json` for Tier 0

```json
{
  "approval_mode": "auto_edit",
  "sandbox_mode": false
}
```

- `auto_edit`: Gemini applies file edits automatically without prompting for approval. This is appropriate for Tier 0 because changes are spec-bounded (single file, ≤500 lines) and the user has already confirmed the plan via the HITL gate.
- `sandbox_mode: false`: Sandboxing is unnecessary for Tier 0 — scope is too small to warrant isolation overhead.

##### Triggering Autonomous vs. Human-in-the-Loop

- **Default flow**: Agent receives `/build:quick` → creates spec + blast radius → **presents plan to user** → user confirms → agent executes Build + Test autonomously → commits. The HITL gate is built into every Tier 0 invocation.
- **Enhanced HITL**: Change `settings.json` to `"approval_mode": "approve_always"` — agent will pause after each tool use for human approval. Useful when debugging critical production systems.

##### When to Override Default Autonomy

- **Production hotfix on critical system** → Set `"approval_mode": "approve_always"` to review each change
- **Unfamiliar codebase** → Set `"approval_mode": "approve_always"` to understand agent reasoning
- **Security-sensitive code** → Set `"approval_mode": "approve_always"` and review agent's fix before committing

#### 2.0.5 Google Ecosystem Implementation — Tier 0

This section provides **per-tool implementation details** for executing Tier 0 on each Google AI development tool.

##### A. Gemini CLI — Primary State Engine Surface

Gemini CLI is the **recommended tool for Tier 0** due to full 4-layer governance support, TOML custom commands, and automatic context loading.

###### Command Definition

The `/build:quick` command is defined as a TOML custom command in `.gemini/commands/`:

```toml
# .gemini/commands/build_quick.toml
[command]
name = "build:quick"
description = "Tier 0 micro-fix: single-file bug fix or hotfix"

[command.args]
description = { type = "string", description = "1-sentence description of the bug/fix", required = true }

[command.steps]
prompt = """
You are a PRAXIS Level 0 bug-fix agent.

Read and follow:
- @_praxis/governance/definition-of-ready-L0-L1.md (DoR L0 section)
- @_praxis/governance/definition-of-done-L0-L1.md (DoD L0 section)
- @_praxis/governance/golden-rules.md
- @_praxis/templates/story-lite.md

TASK: Fix this bug → ${{description}}

WORKFLOW:
1. VALIDATE DoR L0: Single file change? Clear purpose? No API changes?
   → If ANY criterion fails → STOP and explain why this needs /build:spec or higher

2. PLAN — Create lightweight spec + blast radius:
   a. Determine next SPEC-NNN number in .gemini/specs/
   b. IDENTIFY the affected file and read it
   c. IDENTIFY affected dependencies (files that import/depend on the affected file)
   d. GENERATE a story-lite spec (Level 0 sections) at .gemini/specs/SPEC-{NNN}.md
   e. PRESENT to the user: what will change, blast radius, proposed approach, risks
   f. WAIT for user confirmation before proceeding

3. TEST BASELINE: Run the full project test suite before any changes
   → Record baseline count. If any fail → STOP.

4. IMPLEMENT the fix per the confirmed spec:
   - Follow existing code style and conventions
   - Maximum 500 lines of changes
   - Validate/sanitize input at entry points
   - No hardcoded secrets
   - No sensitive data in logs

5. VERIFY (Gate 7 Mini-Check):
   - [ ] Compiles
   - [ ] Formatted
   - [ ] No secrets
   - [ ] Input safe
   - [ ] No sensitive logs
   - [ ] Complexity ≤ 10

6. TEST: Run full project test suite — ALL tests must pass (compare vs. baseline)

7. ARCHIVE spec (status: completed)

8. COMMIT: fix({scope}): SPEC-{NNN} — {description}

9. Report DoD L0 status (8 criteria)
"""
```

###### Context Hierarchy at Tier 0

```
GEMINI.md (root)                    ← Always loaded
├── @_praxis/governance/golden-rules.md   ← Loaded by /build:quick prompt
├── @_praxis/governance/definition-of-ready-L0-L1.md  ← Loaded by prompt
├── @_praxis/governance/definition-of-done-L0-L1.md   ← Loaded by prompt
└── backend/GEMINI.md OR frontend/GEMINI.md  ← Auto-loaded by working directory
```

###### `settings.json` for Tier 0

```json
{
  "approval_mode": "auto_edit",
  "sandbox_mode": false
}
```

###### Hooks at Tier 0

No hooks are required for Tier 0. Optional hooks for enhanced enforcement:

```json
// Optional: .gemini/settings.json with hooks
{
  "approval_mode": "auto_edit",
  "hooks": {
    "AfterTool": {
      "edit_file": "npx prettier --check ${file} && npx eslint ${file}"
    }
  }
}
```

This would automatically run formatter + linter after every file edit, providing programmatic Gate 7 enforcement.

###### Checkpoint Protocol

After successful build + test, Gemini CLI creates a checkpoint:
- **Checkpoint name**: `praxis-gate-7-build`
- **Purpose**: Rollback point if subsequent changes cause issues
- **Usage**: `gemini checkpoint restore praxis-gate-7-build` to revert

###### Example Session

```
$ gemini

> /build:quick Fix the null pointer exception when an expired JWT token is passed to /auth/refresh

[Gemini] Reading GEMINI.md...
[Gemini] Loading DoR L0-L1... Loading DoD L0-L1... Loading golden-rules... Loading story-lite template...
[Gemini] DoR L0 Check:
  ✓ Single file change: backend/services/auth_service.py
  ✓ Clear purpose: Fix NPE on expired JWT
  ✓ No API changes: No public contract modification
  → Level 0 CONFIRMED

[Gemini] Creating spec SPEC-042...
[Gemini] Reading backend/services/auth_service.py...
[Gemini] Loading backend/GEMINI.md...
[Gemini] Analyzing blast radius...
  → Affected file: backend/services/auth_service.py
  → Dependencies: backend/routes/auth_router.py (imports auth_service)
  → Dependencies: backend/middleware/jwt_middleware.py (uses token validation)

[Gemini] 📋 PLAN — Awaiting your confirmation:
  ┌──────────────────────────────────────────────────┐
  │ SPEC-042: Fix NPE on expired JWT token           │
  │ File: backend/services/auth_service.py           │
  │ Approach: Add null check for token.expiry         │
  │   before comparison (line 47). Add early return   │
  │   with 401 Unauthorized response.                 │
  │ Blast radius: 2 dependents (auth_router,          │
  │   jwt_middleware) — validated by full test suite   │
  │ Risk: Low — defensive null check, no API change   │
  └──────────────────────────────────────────────────┘
  Confirm plan? [Y/N]

> Y

[Gemini] Running test baseline: python -m pytest tests/ -x
  ✓ 142 tests passed — baseline recorded

[Gemini] Implementing fix per SPEC-042...
  → Added null check for token.expiry before comparison (line 47)
  → Added early return with 401 Unauthorized response

[Gemini] Gate 7 Mini-Check:
  ✓ Compiles
  ✓ Formatted (Black)
  ✓ No secrets
  ✓ Input validated
  ✓ No sensitive logs
  ✓ Complexity: 3 (≤10)

[Gemini] Running tests: python -m pytest tests/ -x
  ✓ 142 tests passed, 0 failed (matches baseline)

[Gemini] DoD L0: 8/8 criteria met
[Gemini] Archiving SPEC-042 (status: completed)
[Gemini] Committing: fix(auth): SPEC-042 — prevent null pointer on expired JWT token
[Gemini] Checkpoint created: praxis-gate-7-build
```

---

##### B. Gemini Code Assist — IDE Development Accelerator

Code Assist provides **inline AI assistance within the IDE** (VS Code, JetBrains). For Tier 0, it complements Gemini CLI by providing real-time code suggestions while the developer manually applies the fix.

###### Role at Tier 0

| Capability | Tier 0 Support | Notes |
|-----------|---------------|-------|
| Inline code completion | ✅ Yes | Suggests fix completions as you type |
| Chat-based assistance | ✅ Yes | Ask about the bug, get fix suggestions |
| Agent mode (bounded tasks) | ✅ Yes | Can implement small fixes autonomously |
| Context from GEMINI.md | ✅ Yes | Reads `GEMINI.md` for project conventions |
| TOML command execution | ❌ No | Cannot run `/build:quick` — use Gemini CLI |
| Hooks / checkpoints | ❌ No | No infrastructure enforcement |
| Phase-contextual mode | ❌ No | No phase awareness |

###### How to Use Code Assist for Tier 0

1. **Open the affected file** in your IDE
2. **Open Code Assist chat** and describe the bug:
   ```
   Fix the null pointer exception in auth_service.py when an expired JWT token
   is passed to the /auth/refresh endpoint. Follow the rules in GEMINI.md.
   Single file change only, max 500 lines.
   ```
3. Code Assist reads `GEMINI.md` and `backend/GEMINI.md` for context
4. **Review the suggested fix** and apply it
5. **Run tests manually** — Code Assist does not auto-run test suites
6. **Commit manually** with conventional format

###### Context Injection

Code Assist automatically reads `GEMINI.md` files based on directory hierarchy:
- Working in `backend/` → loads root `GEMINI.md` + `backend/GEMINI.md`
- Working in `frontend/` → loads root `GEMINI.md` + `frontend/GEMINI.md`
- Working in `tests/` → loads root `GEMINI.md` + `tests/GEMINI.md`

###### Limitations at Tier 0

- No governance enforcement beyond behavioral rules in `GEMINI.md`
- No automatic gate checking — developer must self-verify DoD L0
- No checkpoint creation — use git manually
- No status.yaml updates — use `/status` in Gemini CLI after

###### When to Use Code Assist Instead of Gemini CLI for Tier 0

| Scenario | Recommended Tool |
|----------|-----------------|
| Quick inline fix while reading code | Code Assist |
| Formal bug fix with full governance | Gemini CLI (`/build:quick`) |
| Exploring fix options before committing | Code Assist chat |
| Automated test execution + checkpoint | Gemini CLI |

---

##### C. Google Antigravity — IDE with Native Agent Framework

Antigravity provides a **full agent framework within the IDE** with rules, workflows, skills, and permissions. For Tier 0, it can execute the entire flow with moderate governance.

###### Configuration for Tier 0

**Agent Rule** (`.agents/rules/praxis-tier0.md`):

```markdown
# PRAXIS Tier 0 — Micro Bug Fix

## Scope
Single-file bug fixes, hotfixes, and micro-tasks.

## Rules
1. Create a lightweight spec (story-lite) documenting: what changes, why, affected dependencies
2. Present the plan to the user and wait for confirmation before writing any code
3. Only modify ONE file per task
4. Maximum 500 lines of changes
5. Follow existing code style and architectural patterns
6. Never hardcode secrets (API keys, passwords, tokens)
7. Validate/sanitize input at entry points
8. Do not log sensitive data (PII, credentials)
9. Run existing tests after fix — all must pass
10. Archive the spec (status: completed) when done
11. Commit with conventional format: fix(scope): SPEC-NNN — description

## Quality Gate (DoD L0)
Before completing, verify:
- [ ] Spec archived
- [ ] Compiles
- [ ] Formatted
- [ ] Tests pass (existing)
- [ ] No secrets
- [ ] Input safe
- [ ] No sensitive logs
```

**Agent Workflow** (`.agents/workflows/build-quick.md`):

```markdown
# Build Quick — Tier 0

## Trigger
User requests a bug fix, hotfix, or micro-task.

## Steps
1. Validate: Is this single-file? No API changes? → If not, suggest Tier 1+
2. Read the affected file
3. Implement the fix following rules in `.agents/rules/praxis-tier0.md`
4. Run formatter
5. Run existing tests
6. Report DoD L0 status
7. Commit with conventional format
```

###### Agent Permissions for Tier 0

```json
// Antigravity agent settings
{
  "agent_mode": "autonomous",
  "permissions": {
    "file_edit": true,
    "terminal_execute": true,
    "file_create": false,
    "file_delete": false
  },
  "sandbox_mode": false
}
```

Key: `file_create: false` and `file_delete: false` prevent the agent from exceeding Tier 0 scope (single file modification only).

###### Sandboxing at Tier 0

Sandboxing is **not recommended** for Tier 0 — the overhead of container setup outweighs the risk of a single-file change. Enable sandboxing only if modifying security-critical code.

###### Task Groups

Not applicable at Tier 0 — single-task execution only.

###### When to Use Antigravity for Tier 0

| Scenario | Recommended Tool |
|----------|-----------------|
| Already working in Antigravity IDE | Antigravity |
| Need strict permission controls | Antigravity (file_create: false, file_delete: false) |
| Want full agent workflow with rules | Antigravity |
| Need TOML commands + checkpoints | Gemini CLI (Antigravity doesn't support TOML) |

---

##### D. Jules — Async Autonomous Agent

Jules operates as an **asynchronous agent** — it receives a task, works in an isolated VM, and submits results as a pull request. For Tier 0, Jules can prepare bug fixes that the human reviews via the pull request — the PR itself serves as the HITL confirmation gate.

> **Safe by Design note**: Jules cannot pause for interactive HITL confirmation during execution. Instead, the HITL gate is shifted to the **pull request review**: Jules creates the spec, implements the fix, and submits a PR. The human reviews the spec + changes + blast radius in the PR before merging. This preserves the Safe by Design guarantee — no code reaches the main branch without human awareness.

###### AGENTS.md Configuration

Jules reads `AGENTS.md` at the project root. The relevant rules for Tier 0 are already inlined:

```markdown
# From AGENTS.md — Rules applicable to Tier 0

## Rules
1. Read `_praxis-output/status.yaml` to understand current project state
2. Create a lightweight spec (story-lite) before implementing: what changes, why, blast radius
4. Follow coding standards in `_praxis/guidelines/dev-guidelines.md`
5. Follow golden rules in `_praxis/governance/golden-rules.md`
6. Max 500 lines per task. Commit after each logical layer.
8. Run tests after implementation. All tests must pass.
9. Archive spec (status: completed) when done.

## Build Phase Quality Gate (DoD — Inline for Jules)
- [ ] Spec created and archived
- [ ] Code compiles / parses without errors
- [ ] Formatter applied
- [ ] Linter clean — no new warnings
- [ ] All existing tests pass
- [ ] No secrets or credentials in code
- [ ] Commit uses conventional format: fix(scope): SPEC-NNN — description
```

###### Prompt Template for Tier 0 Bug Fix

```
## Task
Fix: {describe the bug}

## Context
- Reproduce: {steps to reproduce or error message}
- Expected: {expected behavior}
- Actual: {actual behavior}

## Constraints
- Single file change only
- No public API changes
- No new dependencies
- Follow the rules in AGENTS.md

## Verification
- Bug is fixed (describe how to verify)
- All existing tests pass
- Add a regression test for the fix
```

###### Example Jules Task Submission

```
## Task
Fix: Null pointer exception when expired JWT token is passed to /auth/refresh

## Context
- Reproduce: POST /auth/refresh with expired token → 500 Internal Server Error
- Expected: 401 Unauthorized with clear error message
- Actual: NullPointerException at auth_service.py:47

## Constraints
- Single file change only (backend/services/auth_service.py)
- No public API changes
- No new dependencies
- Follow the rules in AGENTS.md

## Verification
- POST /auth/refresh with expired token returns 401
- All existing tests pass
- Add a regression test for expired token handling
```

###### What Jules Can Do at Tier 0

| Capability | Support | Notes |
|-----------|---------|-------|
| Read source files | ✅ | Reads the affected file + project context |
| Modify source file | ✅ | Applies the fix |
| Run tests | ✅ | Executes test suite in VM |
| Create regression test | ✅ | Optionally adds a test (recommended) |
| Commit with convention | ✅ | Uses conventional commit format |
| Submit as PR | ✅ | Creates a pull request for review |

###### What Jules Cannot Do at Tier 0

| Capability | Limitation | Workaround |
|-----------|-----------|------------|
| Execute `/build:quick` | No TOML command support | Describe task directly in prompt |
| Load hooks | No hook execution | Include verification steps in prompt |
| Create checkpoints | No checkpoint mechanism | Git commits serve as restore points |
| Update `status.yaml` | Can modify but no phase awareness | Update manually after reviewing Jules PR |
| Follow `@{...}` imports | Cannot resolve file references | Critical rules inlined in AGENTS.md |

###### Handoff Pattern: CLI → Jules → CLI

```
1. [Gemini CLI] Identify the bug using /status or manual review
2. [Jules]      Submit bug fix task with prompt template
3. [Jules]      Jules works in isolated VM, creates PR
4. [Human]      Review Jules PR (code review)
5. [Gemini CLI] After merge, run /status to verify state
```

This hybrid approach uses Jules for async execution and Gemini CLI for governance bookkeeping.

###### When to Use Jules for Tier 0

| Scenario | Recommended Tool |
|----------|-----------------|
| Bug fixes that can wait for async PR | Jules |
| Batch bug fixes (submit multiple tasks) | Jules (parallel VMs) |
| Real-time interactive fix | Gemini CLI (`/build:quick`) |
| Need immediate test feedback | Gemini CLI |
| Off-hours/overnight maintenance | Jules (scheduled tasks) |

###### Jules Scheduled Tasks for Tier 0

Jules supports scheduled bug-fix patterns via its task scheduler:

| Schedule | Use Case | Prompt |
|----------|---------|--------|
| Daily | Fix linting errors | "Fix all linting errors in backend/. Single commit per file. Max 500 lines total." |
| Weekly | Fix deprecation warnings | "Update deprecated API calls in backend/services/. Run tests after each change." |

---

##### E. Tool Selection Matrix — Tier 0 Summary

| Criterion | Gemini CLI | Code Assist | Antigravity | Jules |
|-----------|-----------|-------------|-------------|-------|
| **Best For** | Formal bug fix with governance | Quick inline fix | Strict permissions | Async/batch fixes |
| **Governance** | ✅ Full (4 layers) | ⚠️ Behavioral only | ✅ Rules + permissions | ⚠️ AGENTS.md inline |
| **Autonomy** | ✅ Full (auto_edit) | Manual | ✅ Full (agent mode) | ✅ Full (VM isolated) |
| **Test Execution** | ✅ Automatic | ❌ Manual | ✅ Automatic | ✅ Automatic (VM) |
| **Checkpointing** | ✅ Yes | ❌ No | ❌ No | ❌ No (git commit) |
| **Speed** | Fast (minutes) | Fastest (seconds) | Fast (minutes) | Slow (async, minutes–hours) |
| **Human Review** | Optional (auto_edit) | Always (manual apply) | Configurable | PR-based review |
| **Recommendation** | ⭐ **Primary** | Complementary | Alternative primary | Async/batch use |

---

### 2.1 Tier 1 — Small

> **Scope**: Single feature, small enhancement, or bounded task
> **Max Files**: 3
> **Phases Active**: Plan → Build → Test → Review (4 of 10)
> **Phases Skipped**: Discover, Validate, Design, Retro
> **Typical Duration**: 30 minutes – 2 hours
> **Gemini CLI Entry**: `/build:spec {description}`
> **Use Cases**: Add a new endpoint, implement a simple feature, add a UI component, refactor a module

#### 2.1.1 Tier Diagram

##### Mermaid Diagram

```mermaid
graph TD
    Start(["🎯 TIER 1 — SMALL<br/>Single feature, ≤3 files<br/><code>/build:spec {desc}</code>"])
    Start --> Classify{"Task Classification<br/>/task:classify<br/>✓ ≤3 files?<br/>✓ No contract change?<br/>✓ No new deps?"}

    Classify -->|FAIL| Escalate["⬆️ Escalate to Tier 2+<br/>Use /plan:brief"]
    Classify -->|PASS| Plan["STEP 1: PLAN<br/>👤 Backend or Frontend Dev<br/>━━━━━━━━━━━━━━━━<br/>• Create spec file (story-lite)<br/>• Define affected files<br/>• Write acceptance criteria<br/>• DoR L1 check"]

    Plan --> DoR{"DoR L1 Check<br/>✓ ≤3 files?<br/>✓ Clear purpose?<br/>✓ No contract changes?<br/>✓ Files identified?<br/>✓ ≥1 verifiable AC?"}

    DoR -->|FAIL| Escalate2["⬆️ Escalate to Tier 2+<br/>or refine spec"]
    DoR -->|PASS| Baseline["STEP 2: TEST BASELINE<br/>Run full project test suite<br/>━━━━━━━━━━━━━━━━<br/>• Record passing count<br/>• FAIL → STOP"]

    Baseline -->|FAIL| StopBaseline["🛑 STOP<br/>Fix pre-existing failures"]
    Baseline -->|PASS| Build["STEP 3: BUILD<br/>👤 Backend or Frontend Dev<br/>━━━━━━━━━━━━━━━━<br/>• Implement per spec<br/>• Follow architecture<br/>• ≤500 lines<br/>• Per-layer commits<br/>• backend/ or frontend/ GEMINI.md"]

    Build --> Gate7{"GATE 7 Check<br/>✓ Compiles, formatted?<br/>✓ Linter clean?<br/>✓ Input safe?<br/>✓ No secrets?<br/>✓ Full test suite passes?<br/>✓ ≤500 lines?"}

    Gate7 -->|FAIL| FixBuild["Fix Issues → Retry"]
    FixBuild --> Build
    Gate7 -->|PASS| Test["STEP 4: TEST<br/>👤 Test Engineer<br/>━━━━━━━━━━━━━━━━<br/>• Run full project tests<br/>• Add ≥1 new test<br/>• Verify coverage"]

    Test --> Gate8{"GATE 8<br/>✓ Full project test suite passes?<br/>✓ ≥1 test covers change?<br/>✓ No regressions?"}

    Gate8 -->|FAIL| FixTest["Fix → Retry"]
    FixTest --> Build
    Gate8 -->|PASS| Review["STEP 5: REVIEW (Lite)<br/>👤 Code Reviewer<br/>━━━━━━━━━━━━━━━━<br/>• /build:review {files}<br/>• Clean Code check<br/>• SOLID principles<br/>• Architecture compliance"]

    Review --> Gate9{"GATE 9 Lite<br/>✓ No High findings?<br/>✓ Architecture followed?"}

    Gate9 -->|FAIL| FixReview["Address findings → Retry"]
    FixReview --> Build
    Gate9 -->|PASS| DoD{"DoD L1 Check<br/>11 criteria"}

    DoD -->|PASS| Done(["✅ DONE<br/>Spec marked completed<br/>Checkpoint: praxis-gate-9-review"])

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
│       /build:spec {description}                      │
│       Single feature, ≤3 files, bounded task         │
└──────────────────────┬───────────────────────────────┘
                       │
              ┌────────┴────────┐
              │ /task:classify  │──FAIL──→ Escalate (/plan:brief)
              └────────┬────────┘
                  PASS │
                       ▼
    ┌─────────────────────────────────────┐
    │  STEP 1: PLAN                       │
    │  Agent: Backend/Frontend Dev        │
    │  • Create spec (story-lite template)│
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
    │  Context: GEMINI.md + layer GEMINI  │
    │  • Implement per spec               │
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
    │  Context: tests/GEMINI.md           │
    │  • Run existing + add ≥1 new test   │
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
    │  Command: /build:review {files}     │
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
              │ Checkpoint created│
              └───────────────────┘
```

#### 2.1.2 Step-by-Step Detailed Explanation

##### Pre-Step: Task Classification

| Aspect | Detail |
|--------|--------|
| **Purpose** | Confirm the task fits Tier 1 scope before investing in planning |
| **Gemini CLI** | `/task:classify` — evaluates 6 criteria and recommends level |
| **Criteria** | ≤3 files affected, no public contract change, no new dependencies, no schema/DB changes, no new architecture components |
| **On PASS** | Proceed to Step 1 (Plan) |
| **On FAIL** | Escalate to Tier 2+ with recommendation to use `/plan:brief` |

##### Step 1: PLAN (Spec Creation)

| Aspect | Detail |
|--------|--------|
| **Agent** | Backend Developer or Frontend Developer (auto-selected by task type) |
| **Gemini CLI Command** | `/build:spec Add a GET /api/users/{id}/preferences endpoint that returns user preferences` |
| **Context Loaded** | Root `GEMINI.md` + `_praxis/governance/definition-of-ready-L0-L1.md` + `_praxis/governance/definition-of-done-L0-L1.md` + `_praxis/templates/story-lite.md` |
| **Input** | Task description from command argument, project context |
| **Process** | (1) Determine next spec number (highest SPEC-NNN + 1) → (2) Fill story-lite template with: title, description, affected files (max 3), technical context, acceptance criteria (max 3, Given-When-Then), edge cases, security quick-check → (3) Run DoR L1 check against the completed spec |
| **Output** | Spec file at `.gemini/specs/SPEC-{NNN}.md` |
| **Template** | `_praxis/templates/story-lite.md` — lightweight spec with: metadata, what/why, affected files, acceptance criteria, edge cases, security check, verification command, DoD checklist, escalation triggers |
| **DoR L1 Criteria** | (1) ≤3 files affected, (2) clear 1–2 sentence purpose, (3) no contract changes, (4) files identified beforehand, (5) ≥1 verifiable acceptance criterion |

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
| **Context Loaded** | Spec file + `backend/GEMINI.md` or `frontend/GEMINI.md` (auto-loaded) + `_praxis/guidelines/dev-guidelines.md` (JIT) |
| **Process** | (1) Read spec for requirements and ACs → (2) Read project architecture for conventions → (3) Implement following project architecture pattern → (4) Per-layer mini-check → (5) Commit after each logical unit → (6) Batch limit check |
| **Output** | Source code changes across ≤3 files |
| **Commit convention** | `feat({scope}): {description}` or `fix({scope}): {description}` |

##### Gate 7 Check (Tier 1)

| Check | Pass Condition |
|-------|---------------|
| Compilation | Code compiles/interprets without errors |
| Formatting | Passes project formatter |
| Linting | Linter reports 0 errors |
| Input safety | Input validated/sanitized; parameterized queries; no eval/exec |
| Secrets | No hardcoded credentials |
| Batch limit | ≤500 lines of generated code |
| Logging | No sensitive data in logs |
| **Full test suite** | **Full project test suite passes (existing + new)** |

##### Step 4: TEST

| Aspect | Detail |
|--------|--------|
| **Agent** | Test Engineer |
| **Context Loaded** | `tests/GEMINI.md` (auto-loaded) |
| **Process** | (1) Run existing test suite → verify all pass → (2) Add ≥1 new test covering the change → (3) Follow AAA pattern → (4) Test naming: `test_{action}_{condition}_{expected_result}` |
| **Output** | Test files + test execution results |
| **Note** | Tier 1 requires ≥1 new test. Full coverage targets (≥80%) NOT enforced until Tier 2+. |

##### Gate 8 (Tier 1)

| Check | Pass Condition |
|-------|---------------|
| Full project test suite | All previously-passing tests still pass (entire project) |
| New test | ≥1 test covers the change |
| No regressions | No test that was passing now fails |

##### Step 5: REVIEW (Lite)

| Aspect | Detail |
|--------|--------|
| **Agent** | Code Reviewer (always autonomous) |
| **Gemini CLI Command** | `/build:review {files}` — targets the modified files for review |
| **Process** | (1) Clean Code analysis → (2) SOLID principles (SRP focus) → (3) Architecture compliance → (4) Complexity check (CC ≤10, nesting ≤3, params ≤4) → (5) Efficiency & Resource review (unbounded queries, missing caching, polling vs events, O(n²+) on user data) → (6) Generate findings report |
| **Output** | `_praxis-output/reviews/code-review-{YYYY-MM-DD}.md` |
| **Note** | Tier 1 = Code Review only. Security, Accessibility, and Documentation reviews are optional (mandatory at Tier 2+) |

##### DoD Level 1 Check

| # | Criterion | Verification |
|---|-----------|-------------|
| 1 | Compiles | Build succeeds |
| 2 | Formatted | Formatter reports clean |
| 3 | Full test suite passes | All tests (existing + new) green — full project suite |
| 4 | No secrets | No credentials in diff |
| 5 | Coverage | ≥1 test covers change |
| 6 | Linter clean | Zero linter errors |
| 7 | Input safe | Parameterized queries, no eval |
| 8 | No sensitive logs | No PII/credentials logged |
| 9 | [if AI] LLM output safe | LLM outputs validated |
| 10 | Efficient patterns | No polling where events available; caching for repeated reads |
| 11 | Spec completed | Spec file status set to `completed` |

#### 2.1.3 Execution Guide

##### Prerequisites

- Project initialized (`/project:setup`, `GEMINI.md` configured)
- Task identified and describable in 1–2 sentences
- Affected files known (≤3)

##### How to Start with Gemini CLI

```
/build:spec Add a GET /api/users/{id}/preferences endpoint that returns user preferences from the database
```

Gemini CLI will:
1. Load `GEMINI.md` + governance files
2. Create `SPEC-{NNN}.md` from story-lite template
3. Validate DoR L1 (5 criteria)
4. Run full project test suite baseline (STOP if any fail)
5. Implement code layer by layer
6. Run Gate 7 checks (including full test suite)
7. Execute tests + create new test
8. Run Code Review via `/build:review`
9. Verify DoD L1 (11 criteria)
10. Mark spec as completed
11. Create checkpoint

##### What to Expect Step-by-Step

| Step | What Happens | Gemini CLI Output | Duration |
|------|-------------|-------------------|----------|
| Context load | GEMINI.md + governance loaded | `Reading GEMINI.md...` | Seconds |
| Classification | Agent confirms Tier 1 scope | "Level 1 confirmed" or escalation | Seconds |
| Spec creation | story-lite template filled | Spec file shown for review | 1–3 min |
| DoR L1 | 5 criteria checked | Checklist output | Seconds |
| Test baseline | Full project test suite run | "142 tests passed" or STOP on failure | Seconds–min |
| Build | Layer-by-layer implementation | Code diffs (auto-approved via `auto_edit`) | 5–15 min |
| Gate 7 | Compile + lint + format + full test suite | PASS/FAIL per criterion | Seconds–1 min |
| Test | Full project tests + new test | Test results | 3–5 min |
| Gate 8 | Full project test suite validation | "All tests passed" | Seconds |
| Code Review | Clean Code + SOLID + architecture | Review report generated | 2–5 min |
| Gate 9 | Review findings checked | "No High findings" | Seconds |
| DoD L1 | 11-criteria checklist | Completion summary | Seconds |
| Checkpoint | Git checkpoint created | `praxis-gate-9-review` | Seconds |

##### Troubleshooting

| Issue | Cause | Resolution |
|-------|-------|-----------|
| Escalation to Tier 2 | >3 files or contract change | Accept and use `/plan:brief` |
| DoR fails "files identified" | Agent can't determine files | Provide explicit paths in description |
| Code review High findings | Architecture violation or security issue | Address and re-run build |

#### 2.1.4 Human-in-the-Loop Analysis

Tier 1 is **primarily autonomous** but adds a review step.

##### Intervention Points

| Point | Type | Human Action | Why |
|-------|------|-------------|-----|
| **Task description** | Mandatory | Provide via `/build:spec {desc}` | Agent needs intent |
| **Spec review** | Recommended | Review `SPEC-{NNN}.md` before build | Catch misunderstandings |
| **Code review findings** | Conditional | Review High-severity findings | May need design decisions |
| **Test adequacy** | Optional | Check if tests are meaningful | Agent might write trivial tests |

##### Gemini CLI Settings for Tier 1

```json
{
  "approval_mode": "auto_edit",
  "sandbox_mode": false
}
```

Same as Tier 0 — autonomous mode with no sandboxing. Changes are bounded by spec and ≤3 files.

##### Triggering Human-in-the-Loop

To force review at each step:
```json
{
  "approval_mode": "approve_always"
}
```

Agent will pause after: spec creation, each file edit, test creation, and code review report — for human approval at each step.

#### 2.1.5 Google Ecosystem Implementation — Tier 1

##### A. Gemini CLI — Primary State Engine Surface

###### Command Definition

```toml
# .gemini/commands/build_spec.toml
[command]
name = "build:spec"
description = "Tier 1 feature: create spec, implement, test, review (≤3 files)"

[command.args]
description = { type = "string", description = "1-2 sentence feature description", required = true }

[command.steps]
prompt = """
You are a PRAXIS Level 1 feature implementation agent.

Read and follow:
- @_praxis/governance/definition-of-ready-L0-L1.md (DoR L1 section)
- @_praxis/governance/definition-of-done-L0-L1.md (DoD L1 section)
- @_praxis/governance/golden-rules.md
- @_praxis/templates/story-lite.md

TASK: Implement this feature → ${{description}}

WORKFLOW:
1. CLASSIFY: ≤3 files? No contract change? No new deps?
   → If ANY fails → STOP and explain why this needs /plan:brief (Tier 2+)

2. PLAN: Create spec file .gemini/specs/SPEC-{NNN}.md using story-lite template
   - Fill: title, what/why, affected files, ACs (Given-When-Then), edge cases
   - Run DoR L1 check (5 criteria)

3. BUILD: Implement per spec
   - Read architecture: @_praxis-output/architecture/architecture.md (if exists)
   - Follow project conventions from GEMINI.md
   - Per-layer commits: feat({scope}): {description}
   - Max 500 lines

4. GATE 7: Verify compile, format, lint, input safety, no secrets

5. TEST: Run existing tests + add ≥1 new test
   - AAA pattern, descriptive names
   - Verify: all pass, ≥1 covers change

6. REVIEW: Code Review
   - Clean Code, SOLID (SRP), architecture compliance, CC ≤10
   - Generate report: _praxis-output/reviews/code-review-{date}.md

7. GATE 9: Verify no High findings

8. DOD L1: Verify 11 criteria, mark spec completed
"""
```

###### Context Hierarchy at Tier 1

```
GEMINI.md (root)                         ← Always loaded
├── @_praxis/governance/golden-rules.md        ← Loaded by /build:spec
├── @_praxis/governance/definition-of-ready-L0-L1.md ← Loaded by prompt
├── @_praxis/governance/definition-of-done-L0-L1.md  ← Loaded by prompt
├── @_praxis/templates/story-lite.md           ← Loaded for spec creation
├── @_praxis/guidelines/dev-guidelines.md      ← JIT loaded during build
├── backend/GEMINI.md OR frontend/GEMINI.md    ← Auto-loaded by directory
└── tests/GEMINI.md                            ← Auto-loaded during test step
```

###### Example Session

```
$ gemini

> /build:spec Add a GET /api/users/{id}/preferences endpoint returning user preferences

[Gemini] Reading GEMINI.md... Loading governance...
[Gemini] Classification:
  ✓ Files: 3 (routes/users.py, services/user_service.py, tests/test_users.py)
  ✓ No contract change: Internal endpoint, no existing API affected
  ✓ No new dependencies
  → Level 1 CONFIRMED

[Gemini] Creating spec: .gemini/specs/SPEC-003.md
  Title: User Preferences Endpoint
  Files: routes/users.py, services/user_service.py
  ACs:
    1. Given: valid user ID → When: GET /api/users/{id}/preferences → Then: 200 + preferences JSON
    2. Given: non-existent user ID → When: GET → Then: 404 + error
    3. Given: invalid ID format → When: GET → Then: 422 + validation error

[Gemini] DoR L1: 5/5 PASS

[Gemini] Building... (auto_edit mode)
  → backend/routes/users.py: Added GET /api/users/{id}/preferences route
  → backend/services/user_service.py: Added get_preferences() method
  Commits: feat(backend): add user preferences endpoint

[Gemini] Gate 7: ✓ Compile ✓ Format ✓ Lint ✓ Input safe ✓ No secrets

[Gemini] Testing...
  → Running existing tests: 142 passed
  → Created: tests/unit/backend/test_user_preferences.py (3 tests)
  → All 145 tests passed

[Gemini] Code Review:
  Clean Code: PASS | SOLID: PASS | Architecture: PASS | CC: 4 (≤10)
  → _praxis-output/reviews/code-review-2026-04-15.md

[Gemini] Gate 9: 0 High findings

[Gemini] DoD L1: 11/11 criteria met
[Gemini] Spec SPEC-003.md → status: completed
[Gemini] Checkpoint: praxis-gate-9-review
```

##### B. Gemini Code Assist — IDE Accelerator

###### Role at Tier 1

| Capability | Support | Notes |
|-----------|---------|-------|
| Spec creation | ⚠️ Manual | Copy story-lite template into chat, fill with Code Assist help |
| Code implementation | ✅ Yes | Agent mode can implement across ≤3 files |
| Test generation | ✅ Yes | Can generate tests in chat or agent mode |
| Code review | ⚠️ Limited | Can review code in chat, but no formal report generation |
| TOML commands | ❌ No | Use Gemini CLI for `/build:spec` |

###### Recommended Workflow

1. Use **Gemini CLI** `/build:spec` for full governed workflow (recommended)
2. Use **Code Assist** for:
   - Getting implementation suggestions while manually coding
   - Generating test stubs in the IDE
   - Asking questions about the codebase before starting
3. Code Assist reads `GEMINI.md` + directory-specific `GEMINI.md` for context

##### C. Antigravity — Agent Framework

###### Configuration for Tier 1

**Agent Rule** (`.agents/rules/praxis-tier1.md`):

```markdown
# PRAXIS Tier 1 — Small Feature

## Scope
Single features, small enhancements, bounded tasks (≤3 files).

## Rules
1. Create a spec file before implementation (use story-lite template structure)
2. Maximum 3 files modified
3. Maximum 500 lines of new code
4. Follow project architecture and coding standards
5. Add ≥1 test per feature (AAA pattern)
6. Run all tests — existing and new must pass
7. Self-review: Clean Code, SOLID, CC ≤10
8. Commit with conventional format: feat(scope): description or fix(scope): description

## Quality Gate (DoD L1 — 11 criteria)
- [ ] Compiles
- [ ] Formatted
- [ ] Tests pass (existing + new)
- [ ] No secrets
- [ ] ≥1 test covers change
- [ ] Linter clean
- [ ] Input safe
- [ ] No sensitive logs
- [ ] [if AI] LLM output safe
- [ ] Spec marked completed
```

**Agent Workflow** (`.agents/workflows/build-spec.md`):

```markdown
# Build Spec — Tier 1

## Trigger
User requests a new feature or enhancement (≤3 files).

## Steps
1. Classify: ≤3 files? No contract change? → If not, suggest /plan:brief
2. Create spec with affected files, ACs, edge cases
3. Implement per spec following `.agents/rules/praxis-tier1.md`
4. Run formatter + linter
5. Run existing tests + add new tests
6. Self-review (Clean Code, SOLID, CC)
7. Report DoD L1 status
8. Commit per layer with conventional format
```

###### Agent Permissions for Tier 1

```json
{
  "agent_mode": "autonomous",
  "permissions": {
    "file_edit": true,
    "file_create": true,
    "file_delete": false,
    "terminal_execute": true
  },
  "sandbox_mode": false
}
```

Key change from Tier 0: `file_create: true` — agent can create new spec and test files.

##### D. Jules — Async Agent

###### Prompt Template for Tier 1

```
## Task
Implement: {feature description}

## Context
- Architecture: Read `_praxis-output/architecture/architecture.md`
- Coding standards: Follow `AGENTS.md` rules
- Spec template: Create a brief spec with affected files and ACs before implementing

## Constraints
- Maximum 3 files modified
- Maximum 500 lines of new code
- Follow existing code patterns
- Add ≥1 test per feature (AAA pattern)
- Run all tests before submitting
- Conventional commits: feat(scope): description

## Verification
- All acceptance criteria met
- All existing + new tests pass
- Linter and formatter clean
- No secrets, no sensitive logs
```

###### Handoff Pattern: CLI → Jules → CLI

```
1. [Gemini CLI] Create spec: /build:spec {desc} (stop at spec creation)
   OR write spec manually in .gemini/specs/SPEC-NNN.md
2. [Jules]      "Implement the spec in .gemini/specs/SPEC-NNN.md per AGENTS.md rules"
3. [Jules]      Works in VM → creates PR
4. [Human]      Review PR (code + tests)
5. [Gemini CLI] Post-merge: /build:review {files} for formal code review
6. [Gemini CLI] /status to update project state
```

##### E. Tool Selection Matrix — Tier 1

| Criterion | Gemini CLI | Code Assist | Antigravity | Jules |
|-----------|-----------|-------------|-------------|-------|
| **Best For** | Full spec→build→test→review | IDE inline assistance | Agent-driven in IDE | Async feature implementation |
| **Spec Creation** | ✅ Automatic | ⚠️ Manual assist | ✅ Via workflow | ⚠️ In prompt |
| **Build** | ✅ Auto (auto_edit) | ✅ Agent mode | ✅ Agent mode | ✅ VM |
| **Test** | ✅ Automatic | ⚠️ Manual trigger | ✅ Via terminal | ✅ In VM |
| **Code Review** | ✅ /build:review | ⚠️ Chat-based | ⚠️ Self-review | ❌ No |
| **Checkpoint** | ✅ Yes | ❌ No | ❌ No | ❌ No |
| **Recommendation** | ⭐ **Primary** | Complementary | Alternative | Async/parallel |

---

### 2.2 Tier 2 — Medium

> **Scope**: Multi-file feature set with architecture considerations
> **Max Files**: 10
> **Phases Active**: Plan → Validate → Architect → Stories → Build → Test → Review (7 of 10)
> **Phases Skipped**: Discover only
> **Typical Duration**: Hours to 1–2 days
> **Gemini CLI Entry**: `/plan:brief`
> **Use Cases**: Multi-endpoint feature, new module, feature with DB schema, cross-cutting concern

Tier 2 is the **first tier that activates the full governance system** — DoR/DoD checks use the complete criteria, stories carry an embedded **REASONS Canvas** (full inline at L2; standalone at L3/L4 — see §3.5), architecture readiness is scored, and all review agents participate.

#### 2.2.1 Tier Diagram

##### Mermaid Diagram

```mermaid
graph TD
    Start(["🎯 TIER 2 — MEDIUM<br/>Feature set, ≤10 files<br/><code>/plan:brief</code>"])
    Start --> Plan["STEP 1: PLAN<br/>👤 Product Manager<br/>━━━━━━━━━━━━<br/>• /plan:brief<br/>• Create product brief<br/>• FRs with ACs, NFRs<br/>• MoSCoW priority"]

    Plan --> Gate2{"GATE 2<br/>✓ All FRs have ACs?<br/>✓ NFRs measurable?<br/>✓ MoSCoW complete?"}

    Gate2 -->|FAIL| FixPlan["Refine requirements"]
    FixPlan --> Plan
    Gate2 -->|PASS| Validate["STEP 2: VALIDATE<br/>👤 Validator (auto)<br/>━━━━━━━━━━━━<br/>• /validate:requirements<br/>• Granularity + INVEST<br/>• IEEE 830 + Completeness<br/>• Conflict detection"]

    Validate --> Gate3{"GATE 3<br/>✓ All 5 checks PASS?"}

    Gate3 -->|FAIL| FixVal["Fix reqs → Re-validate"]
    FixVal --> Plan
    Gate3 -->|PASS| Arch["STEP 3: ARCHITECT<br/>👤 Architect<br/>━━━━━━━━━━━━<br/>• /architect:design<br/>• System design<br/>• Components + APIs<br/>• Data model + ADRs"]

    Arch --> Ready["STEP 4: READINESS<br/>👤 Architect<br/>━━━━━━━━━━━━<br/>• /architect:readiness<br/>• Score 7 dimensions<br/>• Weighted readiness %"]

    Ready --> Gate4{"GATE 4<br/>✓ Readiness ≥ 90%?"}

    Gate4 -->|FAIL| FixArch["Fill gaps → Re-score"]
    FixArch --> Arch
    Gate4 -->|PASS| Stories["STEP 5: STORIES<br/>👤 Scrum Master<br/>━━━━━━━━━━━━<br/>• /stories:breakdown<br/>• Epics + STORY-NNN.md<br/>• REASONS Canvas<br/>• HITL approval (Gate 6)<br/>• Sprint plan"]

    Stories --> Gate6{"GATE 6<br/>✓ Reqs traced?<br/>✓ Stories estimated?<br/>✓ Sprint plan?"}

    Gate6 -->|FAIL| FixStories["Refine stories"]
    FixStories --> Stories
    Gate6 -->|PASS| BuildLoop["STEP 6: BUILD (per story)<br/>👤 Backend/Frontend Dev<br/>━━━━━━━━━━━━<br/>• /build:story {id}<br/>• Implement from canvas §O<br/>• Sync-not-Handoff on logic gaps<br/>• ≤500 lines/story"]

    BuildLoop --> Gate7{"GATE 7<br/>Full check per story"}

    Gate7 -->|FAIL| FixBuild["Fix → Retry"]
    FixBuild --> BuildLoop
    Gate7 -->|PASS| TestGen["STEP 7: TEST<br/>👤 Test Engineer<br/>━━━━━━━━━━━━<br/>• /test:strategy<br/>• /test:generate<br/>• ≥80% line / ≥70% branch"]

    TestGen --> Gate8{"GATE 8<br/>✓ ≥80% line?<br/>✓ ≥70% branch?<br/>✓ All pass?"}

    Gate8 -->|FAIL| FixTests["Add tests → Retry"]
    FixTests --> TestGen
    Gate8 -->|PASS| SecReview["STEP 8: REVIEW<br/>👤 Security Reviewer<br/>👤 Accessibility Checker<br/>👤 Doc Reviewer<br/>━━━━━━━━━━━━<br/>• /review:security<br/>• /review:accessibility<br/>• /review:docs"]

    SecReview --> Gate9{"GATE 9<br/>✓ 0 Crit/High security?<br/>✓ 0 A/AA a11y?<br/>✓ Docs complete?"}

    Gate9 -->|FAIL| Remediate["Remediate → Re-review"]
    Remediate --> BuildLoop
    Gate9 -->|PASS| Done(["✅ DONE<br/>All stories complete<br/>Checkpoint per gate"])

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
│       /plan:brief                                    │
│       Feature set, ≤10 files, architecture           │
└──────────────────────┬───────────────────────────────┘
                       │
    ┌──────────────────┴──────────────────┐
    │  STEP 1: PLAN (/plan:brief)         │
    │  Agent: Product Manager             │
    │  Mode: approve_always               │
    │  Output: product-brief.md           │
    └─────────────────┬───────────────────┘
              GATE 2  │
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 2: VALIDATE                   │
    │  /validate:requirements             │
    │  Agent: Validator (autonomous)      │
    │  Output: Annotated requirements     │
    └─────────────────┬───────────────────┘
              GATE 3  │
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 3: ARCHITECT                  │
    │  /architect:design                  │
    │  Agent: Architect                   │
    │  Mode: approve_always               │
    │  Output: architecture.md + ADRs     │
    └─────────────────┬───────────────────┘
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 4: READINESS CHECK            │
    │  /architect:readiness               │
    │  Output: 7-dim score (≥90%)         │
    └─────────────────┬───────────────────┘
              GATE 4  │
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 5: STORIES                    │
    │  /stories:breakdown                 │
    │  Agent: Scrum Master                │
    │  Mode: auto_edit                    │
    │  Output: STORY-NNN.md + sprint plan │
    └─────────────────┬───────────────────┘
              GATE 6  │
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 6: BUILD (per story)          │
    │  /build:story {id}                  │
    │  Agent: Backend/Frontend Dev        │
    │  Mode: auto_edit                    │
    └─────────────────┬───────────────────┘
              GATE 7  │  (per story)
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 7: TEST                       │
    │  /test:strategy + /test:generate    │
    │  Agent: Test Engineer               │
    │  ≥80% line / ≥70% branch            │
    └─────────────────┬───────────────────┘
              GATE 8  │
                      ▼
    ┌─────────────────────────────────────┐
    │  STEP 8: REVIEW                     │
    │  /review:security                   │
    │  /review:accessibility              │
    │  /review:docs                       │
    │  Mode: approve_always               │
    └─────────────────┬───────────────────┘
              GATE 9  │
                      ▼
              ┌───────────────────┐
              │     ✅ DONE       │
              │ All stories done  │
              └───────────────────┘
```

#### 2.2.2 Step-by-Step Detailed Explanation

##### Step 1: PLAN

| Aspect | Detail |
|--------|--------|
| **Agent** | Product Manager |
| **Gemini CLI Command** | `/plan:brief` |
| **Approval Mode** | `approve_always` — human reviews the product brief before proceeding |
| **Context Loaded** | `GEMINI.md` + `_praxis/templates/product-brief.md` + project context |
| **Process** | (1) Explore scope with user → (2) Define Requirements (FRs with acceptance criteria, NFRs) → (3) MoSCoW prioritization → (4) Tech stack alignment → (5) Generate `product-brief.md` |
| **Output** | `_praxis-output/planning/product-brief.md` |
| **Gate 2 Criteria** | All FRs have testable ACs, NFRs are measurable, MoSCoW complete, dependencies identified |

##### Step 2: VALIDATE

| Aspect | Detail |
|--------|--------|
| **Agent** | Validator (always autonomous) |
| **Gemini CLI Command** | `/validate:requirements` |
| **Context Loaded** | `_praxis-output/planning/product-brief.md` + `_praxis/governance/definition-of-ready.md` |
| **Process** | 5-step verification: (1) Granularity — atomic, no compound requirements → (2) INVEST compliance → (3) IEEE 830 quality — unambiguous, complete, consistent → (4) Completeness — entities, error paths, NFRs, dependencies → (5) Conflict detection — no contradictions |
| **Output** | Annotated requirements with PASS/FAIL per check and remediation guidance |
| **Gate 3 Criteria** | All 5 checks pass for all requirements |

##### Steps 3–4: ARCHITECT + READINESS

| Aspect | Detail |
|--------|--------|
| **Agent** | Architect |
| **Commands** | `/architect:design` → `/architect:readiness` |
| **Approval Mode** | `approve_always` — architecture decisions need human sign-off |
| **Context Loaded** | Validated requirements + `_praxis/guidelines/knowledge-base.md` (JIT router) → architecture styles, design patterns, integration patterns |
| **Process** | (1) Select architecture style → (2) Design component structure → (3) Define APIs and data models → (4) NFR strategies (caching, auth, logging) → (5) ADRs for significant decisions → (6) Readiness check: score 7 dimensions (component design, data model, API contracts, NFRs, error handling, security, dependencies) |
| **Output** | `_praxis-output/architecture/architecture.md` + `adrs/ADR-{NNN}.md` |
| **Gate 4 Criteria** | Weighted readiness score ≥ 90% across 7 dimensions |

##### Step 5: STORIES

| Aspect | Detail |
|--------|--------|
| **Agent** | Scrum Master |
| **Command** | `/stories:breakdown` |
| **Approval Mode** | `auto_edit` — story generation is formulaic |
| **Context Loaded** | Architecture + validated requirements + `_praxis/templates/story.md` |
| **Process** | (1) Map requirements to epics → (2) Break epics into stories → (3) Each story carries a **REASONS Canvas** (R/E/A/S/O/N/Safeguards — see §3.5) authored in Abstraction-First order → (4) Estimate effort → (5) HITL canvas approval (binding Gate 6) → (6) Create sprint plan |
| **Output** | `_praxis-output/stories/epics/{epic}/STORY-{NNN}.md` + `sprint-plan.yaml` |
| **Gate 6 Criteria** | All requirements traced to stories, all stories estimated, sprint plan created |
| **REASONS Canvas** | Each story contains: R (problem + AC + DoD), E (entities + invariants), A (approach + JIT-linked patterns), S (file map + blast radius), O (method-level Operations + API contracts), N (JIT-linked Norms), Safeguards (forbidden libs/patterns + edge cases + error codes). HITL approval = binding Gate 6 verdict. |

##### Step 6: BUILD (Per Story)

| Aspect | Detail |
|--------|--------|
| **Agent** | Backend Developer / Frontend Developer |
| **Command** | `/build:story STORY-001` (per story) |
| **Approval Mode** | `auto_edit` — fast iteration bounded by batch limits |
| **Context Loaded** | Story file (AI Impl Specs) + `architecture.md` (JIT) + layer-specific `GEMINI.md` |
| **Process** | **(0) Run full project test suite baseline** — record passing count; if any test fails before coding, STOP and report pre-existing failure → (1) Read story + AI Impl Specs → (2) Implement layer-by-layer per architecture → (3) Per-layer commit → (4) Gate 7 check after each story |
| **Blast Radius** | Each story documents affected dependencies in the story template. Code Reviewer verifies no undocumented impact. At L2+ the full Blast Radius section (dependents table + mitigation) is required. |
| **Output** | Source code (≤500 lines per story) |
| **Gate 7 Criteria** | Full check: compile, format, lint, type check, CC ≤10, input validation, parameterized queries, no secrets, ≤500 lines, **full project test suite passes** (compared against Step 0 baseline — any regression is BLOCKING) |

##### Step 7: TEST

| Aspect | Detail |
|--------|--------|
| **Agent** | Test Engineer |
| **Commands** | `/test:strategy` → `/test:generate` |
| **Context Loaded** | Source code + story ACs + `_praxis/guidelines/qa-guidelines.md` + `tests/GEMINI.md` |
| **Process** | (1) Create test strategy → (2) Generate unit tests (70%) → (3) Generate integration tests (20%) → (4) Apply ISTQB techniques: EP, BVA, Decision Tables → (5) Measure coverage |
| **Output** | Test suites + coverage report |
| **Gate 8 Criteria** | ≥80% line coverage, ≥70% branch coverage, **full project test suite passes**, edge cases covered |

##### Step 8: REVIEW

| Aspect | Detail |
|--------|--------|
| **Agents** | Security Reviewer, Accessibility Checker, Documentation Reviewer |
| **Commands** | `/review:security` → `/review:accessibility` → `/review:docs` |
| **Approval Mode** | `approve_always` — review findings presented to human |
| **Context Loaded** | Source code + all 4 security domain guidelines (JIT) + WCAG checklist |
| **Process** | (1) Security: 4-domain scan (OWASP Web + LLM + Agentic + NIST) → (2) Accessibility: WCAG 2.2 AA verification → (3) Documentation: completeness audit → (4) Efficiency: unbounded queries, missing caching, polling vs events, O(n²+), idle resources. Severity controlled by `config.yaml → green_enforcement`: `enforce` = High severity (blocking), `advise` = Medium severity (advisory). |
| **Output** | `security-review-{date}.md`, `accessibility-review-{date}.md`, `doc-review-{date}.md` |
| **Gate 9 Criteria** | 0 Critical/High security findings, 0 A/AA accessibility violations, documentation complete |

#### 2.2.3 Execution Guide

##### How to Start with Gemini CLI

```
/plan:brief
```

The Product Manager agent will begin an interactive planning session. Since approval mode is `approve_always` for planning, the agent will present the brief for your review before proceeding.

##### Command Sequence for Full Tier 2

```
1. /plan:brief                           ← Interactive, approve_always
2. /validate:requirements                ← Autonomous (Validator)
3. /architect:design                     ← Interactive, approve_always
4. /architect:readiness                  ← Score check (≥90%)
5. /stories:breakdown                    ← auto_edit (formulaic)
6. /build:story STORY-001               ← auto_edit (per story)
   /build:story STORY-002               ← repeat per story
   ...
7. /test:strategy                        ← Test strategy document
   /test:generate                        ← Generate tests
8. /review:security                      ← approve_always
   /review:accessibility                 ← approve_always
   /review:docs                          ← approve_always
```

##### Phase-Contextual Approval Modes for Tier 2

| Phase | Approval Mode | Rationale |
|-------|--------------|-----------|
| Plan | `approve_always` | Requirements need human validation |
| Validate | `approve_always` | Quality gate results reviewed by human |
| Architect | `approve_always` | Architecture decisions are foundational |
| Stories | `auto_edit` | Story generation is formulaic from validated inputs |
| Build | `auto_edit` | Implementation bounded by AI Impl Specs |
| Test | `auto_edit` | Test generation follows established patterns |
| Review | `approve_always` | Final gate — findings presented for human judgment |

**Note**: Gemini CLI does not automatically switch approval modes between phases. The PRAXIS workflow prompts configure the expected mode. If you want to enforce mode switching, use `.gemini/settings.json` overrides or configure hooks.

##### Troubleshooting

| Issue | Cause | Resolution |
|-------|-------|-----------|
| Architecture readiness < 90% | Missing components or unclear APIs | Use `/architect:readiness` feedback to fill gaps |
| Validation fails (INVEST) | Compound or ambiguous requirements | Refine requirements and re-validate |
| Build exceeds 500 lines | Story too large | Split via `/stories:breakdown` with more granular stories |
| Security review finds Critical | Vulnerability in implementation | Remediate and re-build |

#### 2.2.4 Human-in-the-Loop Analysis

Tier 2 transitions to **interactive mode** (from `config.yaml`: `mode_by_level.level_2: interactive`). Multiple phases require human approval.

##### Intervention Points

| Phase | Type | Human Action | Why |
|-------|------|-------------|-----|
| **Plan** | Mandatory | Review product brief, approve requirements | Foundation of the project |
| **Validate** | Review | Confirm validation results are acceptable | Quality gate |
| **Architect** | Mandatory | Approve architecture, review ADRs | Foundational decisions |
| **Stories** | Recommended | Review stories + AI Impl Specs | Catch scope issues early |
| **Build** | Optional | Review code per story (auto_edit default) | Agent follows AI Specs |
| **Test** | Optional | Review test strategy and coverage | Verify adequacy |
| **Review** | Mandatory | Act on security/a11y findings | Final gate |

##### Gemini CLI Settings for Tier 2

For maximum governance:
```json
{
  "approval_mode": "approve_always"
}
```

For balanced speed/governance (recommended):
```json
{
  "approval_mode": "auto_edit"
}
```
With `auto_edit`, the workflow prompts for Plan/Architect/Review phases still present results for review (behavioral enforcement), but Build/Test/Stories proceed automatically (infrastructure enforcement via batch limits).

#### 2.2.5 Google Ecosystem Implementation — Tier 2

##### A. Gemini CLI — Primary State Engine Surface

Tier 2 is the **sweet spot for Gemini CLI** — it leverages all 4 governance layers with multiple TOML commands across 7 phases.

###### Key Commands

| Phase | Command | TOML File | Purpose |
|-------|---------|-----------|---------|
| Plan | `/plan:brief` | `plan_brief.toml` | Create product brief with FRs, NFRs, ACs |
| Validate | `/validate:requirements` | `validate_requirements.toml` | 5-step requirement quality check |
| Architect | `/architect:design` | `architect_design.toml` | System architecture with JIT KB |
| Architect | `/architect:readiness` | `architect_readiness.toml` | 7-dimension readiness scoring |
| Stories | `/stories:breakdown` | `stories/breakdown.toml` | Stories with REASONS Canvas (tier-aware: embedded at L2, standalone at L3/L4) |
| Build | `/build:story {id}` | `build_story.toml` | Implement per story + AI Specs |
| Test | `/test:strategy` | `test_strategy.toml` | Create test strategy document |
| Test | `/test:generate` | `test_generate.toml` | Generate tests per ISTQB |
| Review | `/review:security` | `review_security.toml` | 4-domain security scan |
| Review | `/review:accessibility` | `review_accessibility.toml` | WCAG 2.2 AA verification |
| Review | `/review:docs` | `review_docs.toml` | Documentation completeness |

###### Context Hierarchy at Tier 2

```
GEMINI.md (root)                              ← Always loaded
├── @_praxis/governance/golden-rules.md             ← All phases
├── @_praxis/governance/definition-of-ready.md      ← Validate phase (full DoR)
├── @_praxis/governance/definition-of-done.md       ← Review phase (full DoD)
├── @_praxis/templates/product-brief.md             ← Plan phase
├── @_praxis/templates/story.md                     ← Stories phase (full template)
├── @_praxis/guidelines/knowledge-base.md           ← Architect (JIT router)
│   ├── architecture-styles-backend.md              ← JIT loaded by router
│   ├── architecture-styles-frontend.md             ← JIT loaded by router
│   ├── design-patterns.md                          ← JIT loaded by router
│   └── integration-patterns.md                     ← JIT loaded by router
├── @_praxis/guidelines/dev-guidelines.md           ← Build phase
├── @_praxis/guidelines/qa-guidelines.md            ← Test phase
├── @_praxis/guidelines/web-security-guidelines.md  ← Review phase
├── @_praxis/guidelines/llm-security-guidelines.md  ← Review phase (if AI features)
├── @_praxis/guidelines/agentic-security-guidelines.md ← Review phase (if agents)
├── @_praxis/guidelines/nist-ai-rmf-guidelines.md   ← Review phase (if AI governance)
├── backend/GEMINI.md                               ← Auto-loaded in backend/
├── frontend/GEMINI.md                              ← Auto-loaded in frontend/
└── tests/GEMINI.md                                 ← Auto-loaded in tests/
```

###### Hooks at Tier 2 (Recommended)

```json
{
  "approval_mode": "auto_edit",
  "hooks": {
    "SessionStart": "cat _praxis-output/status.yaml",
    "AfterTool": {
      "edit_file": "npx prettier --check ${file} && npx eslint ${file}",
      "create_file": "npx prettier --check ${file}"
    }
  }
}
```

- **SessionStart**: Loads project status at session start for phase-awareness
- **AfterTool (edit_file/create_file)**: Runs formatter + linter after every file modification (programmatic Gate 7)

###### Checkpoint Protocol for Tier 2

Checkpoints are created at every gate:

| Gate | Checkpoint Name | Restore Command |
|------|----------------|-----------------|
| Gate 2 | `praxis-gate-2-plan` | `gemini checkpoint restore praxis-gate-2-plan` |
| Gate 3 | `praxis-gate-3-validate` | `gemini checkpoint restore praxis-gate-3-validate` |
| Gate 4 | `praxis-gate-4-architect` | `gemini checkpoint restore praxis-gate-4-architect` |
| Gate 6 | `praxis-gate-6-stories` | `gemini checkpoint restore praxis-gate-6-stories` |
| Gate 7 | `praxis-gate-7-build` | Per story: `praxis-gate-7-build-STORY-NNN` |
| Gate 8 | `praxis-gate-8-test` | `gemini checkpoint restore praxis-gate-8-test` |
| Gate 9 | `praxis-gate-9-review` | `gemini checkpoint restore praxis-gate-9-review` |

###### Plan Mode at Tier 2

For Tier 2, **plan mode** is recommended during the architecture phase:

```
> /architect:design --plan

[Gemini] Plan mode: I will design the architecture. Here's my plan:
1. Select architecture style based on requirements
2. Define component structure with boundaries
3. Design API contracts for each endpoint
4. Define data model with relationships
5. Create NFR strategies (caching, auth, logging)
6. Write ADR for each significant decision

Approve this plan? [y/n]
```

Plan mode lets you review the architecture approach before execution.

##### B. Code Assist at Tier 2

| Capability | Tier 2 Support | Notes |
|-----------|---------------|-------|
| Planning assistance | ⚠️ Chat-based | Can help draft requirements, not replace /plan:brief |
| Code implementation | ✅ Per-file | Agent mode for individual files during Build |
| Test writing | ✅ Yes | Generate tests with proper context from tests/GEMINI.md |
| Architecture questions | ✅ Chat | Good for exploring patterns before /architect:design |
| MCP integration | ✅ Yes | Connect to external tools (DB schemas, API docs) via MCP servers |

**Recommended usage**: Use Code Assist **during Build phase** while Gemini CLI handles governance phases. Code Assist + Gemini CLI in parallel = faster development.

##### C. Antigravity at Tier 2

###### Enhanced Configuration

**Agent Rule** (`.agents/rules/praxis-tier2.md`):

```markdown
# PRAXIS Tier 2 — Medium Feature Set

## Scope
Multi-file feature sets (≤10 files) with architecture requirements.

## Rules
1. Follow architecture in `_praxis-output/architecture/architecture.md`
2. Implement one story at a time from `_praxis-output/stories/epics/`
3. Maximum 500 lines per story
4. Full DoD applies (see `_praxis/governance/definition-of-done.md`)
5. Run all tests after each story — ≥80% line / ≥70% branch coverage
6. Commit per layer with conventional format
7. Do not modify governance or architecture files
8. Input validation at entry layer, parameterized queries only
```

###### Agent Permissions for Tier 2

```json
{
  "agent_mode": "interactive",
  "permissions": {
    "file_edit": true,
    "file_create": true,
    "file_delete": false,
    "terminal_execute": true
  },
  "sandbox_mode": true
}
```

Key changes from Tier 1:
- `agent_mode: interactive` — matches `config.yaml` `mode_by_level.level_2`
- `sandbox_mode: true` — enables container isolation for larger scope changes

###### Task Groups at Tier 2

Antigravity supports **task groups** for parallel story implementation:

```
Task Group: "User Preferences Feature"
├── Task 1: Implement STORY-001 (backend API)     → Agent 1
├── Task 2: Implement STORY-002 (frontend UI)     → Agent 2
└── Task 3: Implement STORY-003 (integration)     → Agent 3 (after 1+2)
```

###### Browser Subagent at Tier 2

For features with UI components, Antigravity's **browser subagent** can verify rendered output:
- Navigate to `localhost:3000/preferences`
- Verify components render correctly
- Check keyboard accessibility
- Screenshot for review

##### D. Jules at Tier 2

###### Capabilities at Tier 2

| Capability | Support | Notes |
|-----------|---------|-------|
| Implement stories | ✅ | One story per Jules task (from `_praxis-output/stories/`) |
| Generate tests | ✅ | Per story, following AGENTS.md rules |
| Run security scan | ⚠️ Limited | Can check for common issues, not full 4-domain |
| Architecture design | ❌ | Use Gemini CLI for architecture (interactive, approve_always) |
| Validation | ❌ | Use Gemini CLI for requirements validation |
| Sprint planning | ❌ | Use Gemini CLI for stories breakdown |

###### Handoff Pattern: CLI → Jules → CLI (Tier 2)

```
1. [Gemini CLI] /plan:brief          ← Human-reviewed requirements
2. [Gemini CLI] /validate:requirements ← Automated validation
3. [Gemini CLI] /architect:design     ← Human-approved architecture
4. [Gemini CLI] /stories:breakdown    ← Generate stories with REASONS Canvas (HITL Gate 6)
5. [Jules] ×N  "Implement STORY-NNN" ← Parallel: one task per story
6. [Human]     Review Jules PRs       ← Code review
7. [Gemini CLI] /test:generate        ← Generate comprehensive tests
8. [Gemini CLI] /review:security      ← Full 4-domain security review
9. [Gemini CLI] /review:accessibility ← WCAG verification
```

This pattern maximizes Jules's async parallelism for the build phase while keeping governance in Gemini CLI.

###### Prompt Template for Tier 2 Story

```
## Task
Implement the story in `_praxis-output/stories/epics/EPIC-001/STORY-001.md`

## Context
- Architecture: Read `_praxis-output/architecture/architecture.md`
- Tech stack: Read `.gemini/context/tech-stack.md` (if exists)
- Coding standards: Follow the rules in `AGENTS.md`

## Constraints
- Max 500 lines of new code
- Commit after each logical boundary
- Use conventional commits (feat:, fix:, test:)
- Follow the architecture's dependency flow
- Input validation at entry layer
- Parameterized queries only

## Verification
- All acceptance criteria from the story met
- Run all existing tests — they must pass
- Add tests for new functionality (≥1 per AC)
- Apply formatter before committing
```

##### E. Tool Selection Matrix — Tier 2

| Criterion | Gemini CLI | Code Assist | Antigravity | Jules |
|-----------|-----------|-------------|-------------|-------|
| **Best For** | Full pipeline governance | IDE code assistance | Sandboxed implementation | Parallel story builds |
| **Plan/Validate** | ✅ Primary | ⚠️ Chat assist | ❌ No | ❌ No |
| **Architect** | ✅ Primary (plan mode) | ⚠️ Chat assist | ❌ No | ❌ No |
| **Stories** | ✅ Primary | ❌ No | ❌ No | ❌ No |
| **Build** | ✅ Sequential | ✅ Per-file | ✅ Task groups | ✅ Parallel tasks |
| **Test** | ✅ Full (ISTQB) | ✅ Per-file | ✅ In sandbox | ✅ In VM |
| **Review** | ✅ Full (4-domain) | ❌ No | ⚠️ Self-review | ⚠️ Limited |
| **Recommendation** | ⭐ **Primary** | Build-phase support | Build + sandbox | Build parallelism |

---

### 2.3 Tier 3 — Large

> **Scope**: Full system increment requiring all 10 phases
> **Max Files**: 40
> **Phases Active**: All 10 — Discover → Plan → Validate → Architect → Design → Stories → Build → Test → Review → Retro
> **Phases Skipped**: None
> **Typical Duration**: 1–2 weeks (multi-sprint)
> **Gemini CLI Entry**: `/discover:research` or `/discover:brainstorm`
> **Use Cases**: New system module, major feature with UX, multi-service integration, significant architecture change

Tier 3 is the **first tier that activates the complete PRAXIS pipeline** — all 16 agents participate, all 10 phases run, and the full governance system is enforced.

#### 2.3.1 Tier Diagram

##### Mermaid Diagram

```mermaid
graph TD
    Start(["🎯 TIER 3 — LARGE<br/>System increment, ≤40 files<br/>All 10 phases"])
    Start --> Discover["PHASE 1: DISCOVER<br/>👤 Analyst<br/>━━━━━━━━━━━━<br/>• /discover:research<br/>• /discover:brainstorm<br/>• /discover:domain<br/>• Ubiquitous language"]

    Discover --> Gate1{"GATE 1<br/>✓ Problem articulated?<br/>✓ Users identified?<br/>✓ Competitors mapped?"}

    Gate1 -->|PASS| Plan["PHASE 2: PLAN<br/>👤 Product Manager<br/>━━━━━━━━━━━━<br/>• /plan:prd (full PRD)<br/>• FR-NNN, NFR-NNN<br/>• MoSCoW + Metrics<br/>• Fairness/Bias section"]

    Plan --> Gate2{"GATE 2"}
    Gate2 -->|PASS| Validate["PHASE 3: VALIDATE<br/>👤 Validator<br/>• /validate:requirements"]
    Validate --> Gate3{"GATE 3"}
    Gate3 -->|PASS| Architect["PHASE 4: ARCHITECT<br/>👤 Architect<br/>• /architect:design<br/>• /architect:readiness"]
    Architect --> Gate4{"GATE 4<br/>✓ Readiness ≥ 90%?"}
    Gate4 -->|PASS| Design["PHASE 5: DESIGN<br/>👤 UX Designer<br/>• /design:ux<br/>• User flows + WCAG"]
    Design --> Gate5{"GATE 5"}
    Gate5 -->|PASS| Stories["PHASE 6: STORIES<br/>👤 Scrum Master<br/>• /stories:breakdown<br/>• /stories:sprint"]
    Stories --> Gate6{"GATE 6"}
    Gate6 -->|PASS| Build["PHASE 7: BUILD<br/>👤 Backend + Frontend Dev<br/>• /build:story {id} ×N"]
    Build --> Gate7{"GATE 7 (per story)"}
    Gate7 -->|PASS| Test["PHASE 8: TEST<br/>👤 Test Engineer<br/>• /test:strategy<br/>• /test:generate<br/>• /test:gherkin"]
    Test --> Gate8{"GATE 8"}
    Gate8 -->|PASS| Review["PHASE 9: REVIEW<br/>👤 Security + A11y + Docs<br/>• /review:security<br/>• /review:accessibility<br/>• /review:docs"]
    Review --> Gate9{"GATE 9"}
    Gate9 -->|PASS| Retro["PHASE 10: RETRO<br/>👤 Process Analyst<br/>• /retro:run<br/>• canvas-churn report"]
    Retro --> Gate10{"GATE 10"}
    Gate10 -->|PASS| Done(["✅ DONE"])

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
│     System increment, ≤40 files, all 10 phases               │
│     Entry: /discover:research or /discover:brainstorm        │
└────────────────────────────┬─────────────────────────────────┘
                             │
    PHASE 1: DISCOVER ───→ GATE 1 ───→ PHASE 2: PLAN
    /discover:research       │         /plan:prd
    /discover:brainstorm     │
    /discover:domain         │
                             │
    PHASE 2: PLAN ────→ GATE 2 ───→ PHASE 3: VALIDATE
    /plan:prd                │         /validate:requirements
                             │
    PHASE 3: VALIDATE ──→ GATE 3 ───→ PHASE 4: ARCHITECT
    /validate:requirements   │         /architect:design
                             │         /architect:readiness
                             │
    PHASE 4: ARCHITECT ──→ GATE 4 ───→ PHASE 5: DESIGN
    (readiness ≥ 90%)        │         /design:ux
                             │
    PHASE 5: DESIGN ────→ GATE 5 ───→ PHASE 6: STORIES
    /design:ux               │         /stories:breakdown
                             │         /stories:sprint
                             │
    PHASE 6: STORIES ───→ GATE 6 ───→ PHASE 7: BUILD
    /stories:breakdown       │         /build:story {id} ×N
                             │
    PHASE 7: BUILD ─────→ GATE 7 ───→ PHASE 8: TEST
    per story                │         /test:strategy
                             │         /test:generate
                             │         /test:gherkin
                             │
    PHASE 8: TEST ──────→ GATE 8 ───→ PHASE 9: REVIEW
    ≥80% / ≥70%              │         /review:security
                             │         /review:accessibility
                             │         /review:docs
                             │
    PHASE 9: REVIEW ────→ GATE 9 ───→ PHASE 10: RETRO
    0 Critical/High          │         /retro:run
                             │
    PHASE 10: RETRO ────→ GATE 10 ──→ ✅ DONE
```

#### 2.3.2 Step-by-Step Detailed Explanation

##### Phase 1: DISCOVER

| Aspect | Detail |
|--------|--------|
| **Agent** | Analyst |
| **Commands** | `/discover:research` (market + competitive), `/discover:brainstorm` (8 ideation techniques), `/discover:domain` (domain modeling + ubiquitous language) |
| **Approval Mode** | `approve_always` — discovery findings need human validation |
| **Process** | (1) Explore problem space with user → (2) Identify target users/personas → (3) Competitive landscape analysis → (4) Domain modeling and ubiquitous language → (5) Generate research brief |
| **Output** | `_praxis-output/discovery/research-brief.md` (~200 lines) |
| **Gate 1** | Problem clearly articulated, users identified, 3+ competitors/alternatives mapped |

##### Phase 2: PLAN

| Aspect | Detail |
|--------|--------|
| **Agent** | Product Manager |
| **Command** | `/plan:prd` (full PRD with FR-NNN, NFR-NNN numbering) |
| **Approval Mode** | `approve_always` |
| **Context** | Research brief + `_praxis/templates/prd.md` |
| **Process** | (1) Define FRs with Given-When-Then ACs → (2) Define NFRs with measurable targets → (3) MoSCoW prioritization → (4) Success metrics → (5) DORA AI considerations (fairness/bias section) |
| **Output** | `_praxis-output/planning/PRD.md` (~400 lines) |
| **Gate 2** | All FRs have testable ACs, NFRs measurable, MoSCoW complete, success metrics defined |

##### Phase 3: VALIDATE

| Aspect | Detail |
|--------|--------|
| **Agent** | Validator (always autonomous) |
| **Command** | `/validate:requirements` |
| **Process** | 5-step check: Granularity → INVEST → IEEE 830 → Completeness → Conflict Detection |
| **Gate 3** | All 5 checks pass for all requirements |

##### Phase 4: ARCHITECT

| Aspect | Detail |
|--------|--------|
| **Agent** | Architect |
| **Commands** | `/architect:design` → `/architect:readiness` |
| **Approval Mode** | `approve_always` |
| **Context** | Validated PRD + JIT Knowledge Base (`_praxis/guidelines/knowledge-base.md` router → architecture styles, design patterns, integration patterns) |
| **Process** | (1) Select architecture style from KB → (2) Full component design → (3) API contracts → (4) Data model with relationships → (5) NFR strategies → (6) ADRs → (7) Readiness scoring (7 dimensions) |
| **Output** | `_praxis-output/architecture/architecture.md` + ADRs |
| **Gate 4** | Readiness ≥ 90% |

##### Phase 5: DESIGN

| Aspect | Detail |
|--------|--------|
| **Agent** | UX Designer |
| **Command** | `/design:ux` |
| **Approval Mode** | `approve_always` |
| **Process** | (1) User flow per feature → (2) Wireframe descriptions (verbal) → (3) WCAG 2.2 AA planning → (4) Design tokens → (5) Component inventory → (6) State documentation (loading, error, empty, success) |
| **Output** | `_praxis-output/design/ux-design.md` |
| **Gate 5** | All features have flows, WCAG documented, all states covered |

##### Phase 6: STORIES

| Aspect | Detail |
|--------|--------|
| **Agent** | Scrum Master |
| **Commands** | `/stories:breakdown` → `/stories:sprint` |
| **Approval Mode** | `auto_edit` (formulaic from validated inputs) |
| **Template** | `_praxis/templates/story.md` (full template with REASONS Canvas — embedded at L2; wrapper + `_praxis/templates/reasons-canvas.md` at L3/L4) |
| **Process** | (1) Map requirements to epics → (2) Break into stories → (3) Each story includes AI Impl Specs (data models, API contracts, business logic pseudocode, file maps) → (4) Estimate effort → (5) Sprint plan with dependency graph |
| **Output** | Story files + `sprint-plan.yaml` |
| **Gate 6** | All requirements traced, all estimated, sprint plan complete |

##### Phases 7–10: BUILD → TEST → REVIEW → RETRO

Same as Tier 2 for Build (7), Test (8), and Review (9), with additions:

| Phase | Tier 3 Addition | Command |
|-------|----------------|---------|
| **Build** | More stories, potentially across backend + frontend | `/build:story {id}` ×N |
| **Test** | Gherkin scenarios added | `/test:gherkin` |
| **Review** | All 4 security domains always checked | `/review:security`, `/review:accessibility`, `/review:docs` |
| **Retro** | Sprint retrospective mandatory | `/retro:run` |

**Inherited quality mechanisms (from Tier 2):**
- **Step 0 Test Baseline**: Every story begins with a full project test suite run before any code changes. Pre-existing failures BLOCK the build.
- **Gate 7 per story**: Each story independently passes Gate 7 (9 checks including full test suite vs. baseline). No story proceeds until Gate 7 passes.
- **Gate 8 collective**: After all sprint stories — ≥80% line / ≥70% branch coverage, all tests pass.
- **Gate 9 full 4-domain**: Security + Accessibility + Documentation + Efficiency — 0 Critical/High.
- **Blast Radius**: Each story documents affected dependencies; Code Reviewer verifies no undocumented impact (full Blast Radius section at L2+).
- **green_enforcement**: `config.yaml → green_enforcement` controls efficiency finding severity — `enforce` (blocking) or `advise` (advisory).

**Per-story gate sequence**: Story 1 → Gate 7 ✓ → Story 2 → Gate 7 ✓ → … → Story N → Gate 7 ✓ → Gate 8 (collective) → Gate 9 (collective) → Retro.

**Retro** (new at Tier 3):
| Aspect | Detail |
|--------|--------|
| **Agent** | Process Analyst |
| **Command** | `/retro:run` |
| **Process** | (1) Collect sprint metrics → (2) What went well → (3) What to improve → (4) Action items with assignees → (5) Process adjustments |
| **Output** | `_praxis-output/retro/retro-sprint-{N}.md` |
| **Gate 10** | Retro created, actions assigned, metrics tracked |

#### 2.3.3 Execution Guide

##### Full Command Sequence for Tier 3

```
Phase 1:  /discover:research                    ← approve_always
          /discover:brainstorm                   ← approve_always
          /discover:domain                       ← approve_always

Phase 2:  /plan:prd                             ← approve_always

Phase 3:  /validate:requirements                ← approve_always (auto agent)

Phase 4:  /architect:design                     ← approve_always
          /architect:readiness                   ← score ≥ 90%

Phase 5:  /design:ux                            ← approve_always

Phase 6:  /stories:breakdown                    ← auto_edit
          /stories:sprint                        ← auto_edit

Phase 7:  /build:story STORY-001                ← auto_edit
          /build:story STORY-002                ← auto_edit
          ... (per story)

Phase 8:  /test:strategy                        ← auto_edit
          /test:generate                         ← auto_edit
          /test:gherkin                          ← auto_edit

Phase 9:  /review:security                      ← approve_always
          /review:accessibility                  ← approve_always
          /review:docs                           ← approve_always

Phase 10: /retro:run                            ← approve_always
```

##### Phase-Contextual Settings

| Phase | Approval Mode | Tool Access | Rationale |
|-------|--------------|-------------|-----------|
| Discover | `approve_always` | Read-only | Findings need human validation |
| Plan | `approve_always` | Read + write artifacts | Requirements need approval |
| Validate | `approve_always` | Read-only | Quality gate assessment |
| Architect | `approve_always` | Read + write artifacts | Foundational decisions |
| Design | `approve_always` | Read + write artifacts | UX decisions need review |
| Stories | `auto_edit` | Read + write artifacts | Formulaic generation |
| Build | `auto_edit` | Full (write, terminal, edit) | Bounded by AI Specs + 500 lines |
| Test | `auto_edit` | Full (write, terminal) | Test generation follows patterns |
| Review | `approve_always` | Read-only + report write | Final gate |
| Retro | `approve_always` | Read + write artifacts | Insights need validation |

##### Recommended `settings.json` for Tier 3

```json
{
  "approval_mode": "auto_edit",
  "sandbox_mode": true,
  "hooks": {
    "SessionStart": "cat _praxis-output/status.yaml",
    "AfterTool": {
      "edit_file": "npx prettier --check ${file} && npx eslint ${file}",
      "create_file": "npx prettier --check ${file}"
    }
  }
}
```

Key: `sandbox_mode: true` for Tier 3 — larger scope warrants code isolation.

#### 2.3.4 Human-in-the-Loop Analysis

Tier 3 runs in **interactive mode** with **extensive human oversight** at critical decision points.

##### Intervention Points

| Phase | Type | Human Action |
|-------|------|-------------|
| Discover | Mandatory | Guide research direction, validate findings |
| Plan | Mandatory | Review PRD, approve requirements and priorities |
| Validate | Review | Confirm validation results |
| Architect | Mandatory | Approve architecture, sign off on ADRs |
| Design | Mandatory | Review UX flows, approve design decisions |
| Stories | Recommended | Review AI Impl Specs, approve sprint plan |
| Build | Optional | Spot-check code per story (auto_edit handles) |
| Test | Optional | Review test strategy and coverage |
| Review | Mandatory | Act on security/accessibility findings |
| Retro | Mandatory | Approve action items and process changes |

##### Autonomous Agents in Tier 3

Even in interactive Tier 3, these agents remain autonomous per `config.yaml`:
- **Validator** — runs 5-step check without asking
- **Backend/Frontend Dev** — implements per AI Specs without asking
- **Security/Code Reviewer** — scans and reports without asking
- **Accessibility Checker** — audits and reports without asking

These agents present findings interactively in Review phase but don't ask for guidance during execution.

#### 2.3.5 Google Ecosystem Implementation — Tier 3

##### A. Gemini CLI — Primary State Engine Surface

###### Complete Command Flow

All 38 PRAXIS commands are available at Tier 3. The Gemini CLI orchestrates the full 10-phase pipeline with checkpoints at every gate.

###### Context Hierarchy at Tier 3

Full hierarchy applies — every governance, guideline, and template file is loaded JIT:

```
GEMINI.md (root)
├── All governance files (golden rules, DoR full, DoD full, DORA, AI governance)
├── All templates (PRD, product-brief, story full, architecture, test-strategy, etc.)
├── All guidelines via JIT Knowledge Base router
│   ├── Backend + Frontend architecture styles
│   ├── Design patterns + Integration patterns
│   ├── QA guidelines + ISTQB techniques
│   ├── All 4 security domain guidelines
│   └── NIST AI RMF guidelines
├── Layer-specific GEMINI.md files (backend/, frontend/, tests/)
└── Project context (.gemini/context/)
```

###### Plan Mode Usage

Recommended for Discover and Architect phases:

```
> /discover:research --plan
[Gemini] Plan: I will research the problem space:
1. Analyze target user segments
2. Map competitive landscape (5+ competitors)
3. Identify market gaps and opportunities
4. Define domain terminology
Approve? [y/n]

> /architect:design --plan
[Gemini] Plan: I will design the architecture:
1. Select architecture style (analyzing requirements...)
2. Define component structure with boundaries
3. Design API contracts
4. Define data model
5. Create NFR strategies
6. Write ADRs for 3 significant decisions
Approve? [y/n]
```

###### Checkpoint Protocol

Full checkpoint chain for Tier 3:

| Gate | Checkpoint | Rollback Use Case |
|------|-----------|-------------------|
| Gate 1 | `praxis-gate-1-discover` | Restart discovery with different direction |
| Gate 2 | `praxis-gate-2-plan` | Revise requirements |
| Gate 3 | `praxis-gate-3-validate` | Fix validation failures |
| Gate 4 | `praxis-gate-4-architect` | Change architecture approach |
| Gate 5 | `praxis-gate-5-design` | Revise UX design |
| Gate 6 | `praxis-gate-6-stories` | Re-break stories |
| Gate 7 | `praxis-gate-7-build-STORY-NNN` | Per-story rollback |
| Gate 8 | `praxis-gate-8-test` | Fix test issues |
| Gate 9 | `praxis-gate-9-review` | Remediate review findings |
| Gate 10 | `praxis-gate-10-retro` | Adjust retro conclusions |

##### B. Code Assist at Tier 3

| Phase | Code Assist Role | Interaction Pattern |
|-------|-----------------|-------------------|
| Discover | Research questions via chat | Ask about technologies, competitors |
| Plan | Draft requirements assistance | Help formulate ACs |
| Architect | Explore patterns | Ask about architecture options |
| Build | **Primary inline coding** | Agent mode for file-by-file implementation |
| Test | Generate test stubs | Create test files per story |
| Review | N/A | Use Gemini CLI for formal reviews |

**Key**: Code Assist shines during **Build phase** for real-time code assistance while Gemini CLI handles governance.

##### C. Antigravity at Tier 3

###### Enhanced Configuration

```json
{
  "agent_mode": "interactive",
  "permissions": {
    "file_edit": true,
    "file_create": true,
    "file_delete": true,
    "terminal_execute": true
  },
  "sandbox_mode": true
}
```

Key changes from Tier 2: `file_delete: true` (refactoring allowed) + sandboxing mandatory.

###### Task Groups for Parallel Build

```
Task Group: "Sprint 1 — User Management Module"
├── Task 1: STORY-001 (backend: user model + repo)   → Agent 1
├── Task 2: STORY-002 (backend: user service + API)   → Agent 2 (after Task 1)
├── Task 3: STORY-003 (frontend: user list component) → Agent 3
├── Task 4: STORY-004 (frontend: user detail page)    → Agent 4 (after Task 3)
└── Task 5: STORY-005 (integration tests)             → Agent 5 (after 1-4)
```

###### Browser Subagent Usage

At Tier 3, the browser subagent is valuable for:
- Verifying rendered UI components
- Testing keyboard navigation (WCAG)
- Checking responsive layouts
- Screenshot capture for review documentation

##### D. Jules at Tier 3

###### Capabilities at Tier 3

| Phase | Jules Support | Notes |
|-------|-------------|-------|
| Discover | ❌ | Use Gemini CLI (interactive research) |
| Plan | ❌ | Use Gemini CLI (interactive planning) |
| Validate | ❌ | Use Gemini CLI (autonomous but needs context) |
| Architect | ❌ | Use Gemini CLI (interactive + approve_always) |
| Design | ❌ | Use Gemini CLI (interactive UX decisions) |
| Stories | ❌ | Use Gemini CLI (needs full PRD + arch context) |
| Build | ✅ **Primary async** | One task per story, parallel execution |
| Test | ✅ | Generate tests per story |
| Review | ⚠️ Limited | Basic code quality, not full 4-domain |
| Retro | ❌ | Use Gemini CLI (needs session context) |

###### Handoff Pattern: CLI → Jules → CLI (Tier 3)

```
GOVERNANCE PHASES (Gemini CLI — interactive, human-reviewed):
1. /discover:research, /discover:brainstorm
2. /plan:prd
3. /validate:requirements
4. /architect:design, /architect:readiness
5. /design:ux
6. /stories:breakdown, /stories:sprint

BUILD PHASE (Jules — async, parallel):
7. Submit N Jules tasks (one per story):
   "Implement STORY-001 from _praxis-output/stories/epics/EPIC-001/STORY-001.md"
   "Implement STORY-002 ..."
   ... (parallel execution in separate VMs)

HUMAN REVIEW:
8. Review N Jules PRs (code review per story)
9. Merge approved PRs

QUALITY PHASES (Gemini CLI — reviewed, approved):
10. /test:strategy, /test:generate, /test:gherkin
11. /review:security, /review:accessibility, /review:docs
12. /retro:run
```

This pattern leverages Jules's **parallel execution** for the build phase while maintaining full governance in Gemini CLI.

###### Scheduled Tasks at Tier 3

| Schedule | Task | Prompt |
|----------|------|--------|
| Weekly | Dependency audit | "Check for outdated dependencies. List packages with available updates and any known CVEs." |
| Weekly | Dead code scan | "Scan backend/ and frontend/ for unused exports, unreachable code, and unused imports." |
| Monthly | Documentation check | "Verify all public functions have docstrings. List undocumented functions." |
| Monthly | Test coverage report | "Run test suite with coverage. Report files below 70% coverage." |

##### E. Tool Selection Matrix — Tier 3

| Criterion | Gemini CLI | Code Assist | Antigravity | Jules |
|-----------|-----------|-------------|-------------|-------|
| **Best For** | Full 10-phase governance | IDE inline coding | Sandboxed parallel tasks | Async story parallelism |
| **Governance phases** | ✅ All 10 | ❌ No | ❌ No | ❌ No |
| **Build** | ✅ Sequential | ✅ Per-file | ✅ Task groups | ✅ Parallel VMs |
| **Test** | ✅ Full (ISTQB + Gherkin) | ✅ Per-file | ✅ Sandboxed | ✅ In VM |
| **Review** | ✅ Full (4-domain) | ❌ No | ⚠️ Self-review | ⚠️ Basic |
| **Retro** | ✅ Full | ❌ No | ❌ No | ❌ No |
| **Recommendation** | ⭐ **Primary** | Build companion | Alt. build engine | Build parallelizer |

---

### 2.4 Tier 4 — Enterprise

> **Scope**: Full product development with multi-sprint cycles
> **Max Files**: Unlimited (>40)
> **Phases Active**: All 10 + sprint cycles + enterprise additions
> **Phases Skipped**: None
> **Typical Duration**: Weeks to months (multi-sprint)
> **Gemini CLI Entry**: `/discover:brainstorm` or `/plan:prfaq`
> **Use Cases**: Full product, platform, multi-service system, enterprise transformation

Tier 4 adds, on top of Tier 3: PRFAQ (working backwards from a press release), multi-sprint planning, performance testing, contract testing, course corrections, and CI/CD-integrated quality gates.

#### 2.4.1 Tier Diagram

##### Mermaid Diagram

```mermaid
graph TD
    Start(["🎯 TIER 4 — ENTERPRISE<br/>>40 files, multi-sprint<br/><code>/plan:prfaq</code>"])
    Start --> Discover["PHASE 1: DISCOVER<br/>👤 Analyst<br/>• /discover:brainstorm<br/>• /discover:research<br/>• /discover:domain"]

    Discover --> Gate1{"GATE 1"}
    Gate1 -->|PASS| Plan["PHASE 2: PLAN<br/>👤 Product Manager<br/>• /plan:prfaq (Working Backwards)<br/>• /plan:prd (Full PRD)<br/>• Cross-system contracts"]
    Plan --> Gate2{"GATE 2"}
    Gate2 -->|PASS| Validate["PHASE 3: VALIDATE"]
    Validate --> Gate3{"GATE 3"}
    Gate3 -->|PASS| Architect["PHASE 4: ARCHITECT<br/>• Cross-service architecture<br/>• Contract-first APIs<br/>• Infrastructure as Code"]
    Architect --> Gate4{"GATE 4"}
    Gate4 -->|PASS| Design["PHASE 5: DESIGN<br/>• Design system<br/>• Multi-platform UX"]
    Design --> Gate5{"GATE 5"}

    Gate5 -->|PASS| SprintLoop["SPRINT CYCLE (repeat)"]

    subgraph Sprint["Sprint N"]
        Stories2["PHASE 6: STORIES<br/>• /stories:breakdown<br/>• /stories:sprint<br/>• Multi-sprint planning"]
        Build2["PHASE 7: BUILD<br/>• /build:story {id} ×N<br/>• Cross-service impl"]
        Test2["PHASE 8: TEST<br/>• /test:generate<br/>• /test:performance<br/>• Contract tests"]
        Review2["PHASE 9: REVIEW<br/>• Full 4-domain security<br/>• Performance review"]
        Retro2["PHASE 10: RETRO<br/>• /retro:run<br/>• /retro:course-correct"]
    end

    SprintLoop --> Stories2
    Stories2 --> Build2
    Build2 --> Test2
    Test2 --> Review2
    Review2 --> Retro2
    Retro2 -->|"Next Sprint"| SprintLoop
    Retro2 -->|"Done"| Done(["✅ PRODUCT COMPLETE"])

    style Start fill:#339af0,color:#fff
    style Discover fill:#74c0fc,color:#000
    style Plan fill:#63e6be,color:#000
    style Validate fill:#63e6be,color:#000
    style Architect fill:#ffd43b,color:#000
    style Design fill:#ffd43b,color:#000
    style Stories2 fill:#ffa94d,color:#000
    style Build2 fill:#ff8787,color:#000
    style Test2 fill:#b197fc,color:#000
    style Review2 fill:#ff6b6b,color:#fff
    style Retro2 fill:#868e96,color:#fff
    style Done fill:#51cf66,color:#000
```

##### ASCII Fallback

```
┌──────────────────────────────────────────────────────────────┐
│                    🎯 TIER 4 — ENTERPRISE                    │
│       >40 files, multi-sprint, full product development      │
│       Entry: /discover:brainstorm or /plan:prfaq             │
└────────────────────────────┬─────────────────────────────────┘
                             │
  ONE-TIME PHASES (before sprint cycles):
    PHASE 1: DISCOVER ──→ PHASE 2: PLAN ──→ PHASE 3: VALIDATE
    /discover:brainstorm    /plan:prfaq       /validate:requirements
    /discover:research      /plan:prd
    /discover:domain
                             │
    PHASE 4: ARCHITECT ──→ PHASE 5: DESIGN
    /architect:design        /design:ux
    Cross-service, IaC       Design system
                             │
  ┌──────────────────────────┴──────────────────────────┐
  │                    SPRINT CYCLE                      │
  │                                                      │
  │  PHASE 6: STORIES ──→ PHASE 7: BUILD                │
  │  /stories:breakdown     Per story:                   │
  │  /stories:sprint         Step 0: TEST BASELINE       │
  │                          /build:story {id}           │
  │                          GATE 7 (9 checks + tests)   │
  │                         Repeat per story...          │
  │                                                      │
  │  PHASE 8: TEST ──→ PHASE 9: REVIEW                  │
  │  /test:generate      /review:security                │
  │  /test:performance   /review:accessibility           │
  │  Contract tests      /review:docs                    │
  │  GATE 8 (coverage)  GATE 9 (0 Crit/High + green)   │
  │                                                      │
  │  PHASE 10: RETRO                                     │
  │  /retro:run                                          │
  │  /retro:course-correct (mid-sprint)                  │
  │                                                      │
  │  ───→ Next Sprint OR ✅ PRODUCT COMPLETE             │
  └─────────────────────────────────────────────────────┘
```

#### 2.4.2 Step-by-Step Detailed Explanation

Tier 4 extends Tier 3 with these **enterprise-specific additions**:

##### PRFAQ (Working Backwards)

| Aspect | Detail |
|--------|--------|
| **Command** | `/plan:prfaq` |
| **Purpose** | Amazon-style "working backwards" — write the press release and FAQ before building |
| **Process** | (1) Write fictional press release announcing the finished product → (2) External FAQ (customer questions) → (3) Internal FAQ (engineering/business questions) → (4) Extract requirements from PR + FAQ |
| **Output** | `_praxis-output/planning/PRFAQ.md` |
| **Value** | Forces product thinking before technical thinking; surfaces assumptions early |

##### Multi-Sprint Planning

| Aspect | Detail |
|--------|--------|
| **Command** | `/stories:sprint` (called multiple times) |
| **Process** | (1) Partition stories across sprints based on dependencies → (2) Define sprint goals → (3) Identify cross-sprint dependencies → (4) Set velocity targets |
| **Output** | `sprint-plan.yaml` with multi-sprint roadmap |

##### Performance Testing

| Aspect | Detail |
|--------|--------|
| **Command** | `/test:performance` |
| **Process** | (1) Define performance baselines from NFRs → (2) Generate load test scripts → (3) Execute benchmarks → (4) Compare against targets |
| **Output** | Performance test results + baseline report |

##### Contract Testing

| Aspect | Detail |
|--------|--------|
| **Purpose** | Verify API contracts between services are maintained |
| **Process** | (1) Generate contract tests from API specs → (2) Run consumer-driven contract verification → (3) Ensure no breaking changes |
| **When** | After Build phase when multiple services are involved |

##### Course Correction

| Aspect | Detail |
|--------|--------|
| **Command** | `/retro:course-correct` |
| **Purpose** | Mid-sprint adjustment when metrics indicate deviation |
| **Process** | (1) Review sprint progress vs. plan → (2) Identify blockers → (3) Adjust scope/velocity → (4) Re-prioritize remaining stories |
| **When** | Mid-sprint when burndown indicates risk |

##### Inherited Quality Mechanisms (All from Tier 2 + Tier 3)

Tier 4, as the highest tier, enforces **all** quality mechanisms at maximum strictness:

| Mechanism | Detail | Source |
|-----------|--------|--------|
| **Step 0 Test Baseline** | Every story begins with a full project test suite run. Pre-existing failures BLOCK the build. Baseline count compared after Gate 7. | `implement-story.md` Step 0 |
| **Gate 7 per story** | Each story independently passes 9 checks: compile, format, lint, type check, CC ≤10, ≤500 lines, architecture, input validation, no secrets, **full project test suite passes** (any regression vs. baseline is BLOCKING). | `implement-story.md` Step 7 |
| **Gate 8 collective** | After all sprint stories: ≥80% line / ≥70% branch coverage, all tests pass, edge cases covered. | Gate 8 |
| **Gate 9 full 4-domain** | Security (OWASP Web + LLM + Agentic + NIST), Accessibility (WCAG 2.2 AA), Documentation, Efficiency — 0 Critical/High. | Gate 9 |
| **Blast Radius** | Every story at L2+ includes a Blast Radius section with dependents table + mitigation. Code Reviewer verifies no undocumented impact across services. Enterprise scope makes this critical — cross-service blast radius is tracked. | `story.md` template, Code Reviewer |
| **green_enforcement** | `config.yaml → green_enforcement`: `enforce` = High severity (blocking, for greenfield), `advise` = Medium severity (advisory, for brownfield). Controls efficiency findings in Gate 9 and Code Review dimension 6. | `config.yaml`, Code Reviewer |

##### Per-Story Gate Sequence Within Each Sprint (Tier 4)

```
Sprint N:
  Story-A → Step 0 (baseline) → Build → Gate 7 (9 checks + full test suite) ✓
  Story-B → Step 0 (baseline) → Build → Gate 7 (9 checks + full test suite) ✓
  ...
  All stories built → Gate 8 (≥80%/70% coverage, all pass) ✓
  → /test:performance (load + benchmark) ✓
  → Contract tests (if multi-service) ✓
  Gate 8 passed → Gate 9 (4-domain review) ✓
  Gate 9 passed → Course Correction (if more sprints) OR Retro (if final)
```

#### 2.4.3 Execution Guide

##### Full Command Sequence for Tier 4

```
=== ONE-TIME PHASES ===

Phase 1:  /discover:brainstorm                   ← Strategic ideation
          /discover:research                     ← Market + competitive
          /discover:domain                       ← Domain modeling

Phase 2:  /plan:prfaq                            ← Working backwards (new)
          /plan:prd                              ← Full PRD from PRFAQ

Phase 3:  /validate:requirements                 ← Full 5-step validation

Phase 4:  /architect:design                      ← Cross-service architecture
          /architect:readiness                   ← ≥90% across services

Phase 5:  /design:ux                             ← Design system + multi-platform

=== SPRINT CYCLES (repeat per sprint) ===

Phase 6:  /stories:breakdown                     ← This sprint's stories
          /stories:sprint                        ← Sprint plan + assignments

Phase 7:  /build:story STORY-NNN                 ← Per story (parallel via Jules)
          ... (all sprint stories)

Phase 8:  /test:strategy (first sprint only)     ← Overall test strategy
          /test:generate                         ← Unit + integration
          /test:gherkin                          ← Acceptance tests
          /test:performance                      ← Load/benchmark tests (new)

Phase 9:  /review:security                       ← Full 4-domain
          /review:accessibility                  ← WCAG 2.2 AA
          /review:docs                           ← Complete documentation

Phase 10: /retro:run                             ← Sprint retrospective
          /retro:course-correct                  ← If mid-sprint adjustment needed

=== REPEAT Sprint Cycle until product complete ===
```

##### Recommended `settings.json` for Tier 4

```json
{
  "approval_mode": "auto_edit",
  "sandbox_mode": true,
  "hooks": {
    "SessionStart": "cat _praxis-output/status.yaml && echo 'TIER 4: Full governance active'",
    "AfterTool": {
      "edit_file": "npx prettier --check ${file} && npx eslint ${file}",
      "create_file": "npx prettier --check ${file}"
    }
  }
}
```

#### 2.4.4 Human-in-the-Loop Analysis

Tier 4 has the **highest human involvement** — every one-time phase requires approval, and sprint cycles include review + retrospective.

##### Intervention Summary

| Phase | Human Role | Frequency |
|-------|-----------|-----------|
| Discover | **Director** — guides research direction | Once |
| Plan (PRFAQ) | **Author** — co-writes press release with AI | Once |
| Plan (PRD) | **Owner** — approves requirements | Once |
| Validate | **Reviewer** — confirms validation | Once |
| Architect | **Decision maker** — approves architecture + ADRs | Once |
| Design | **Approver** — signs off on UX/design system | Once |
| Stories | **Reviewer** — reviews sprint plan | Per sprint |
| Build | **Spot checker** — reviews critical stories | Per sprint |
| Test | **Strategist** — reviews test strategy, performance baselines | Per sprint |
| Review | **Final authority** — acts on findings | Per sprint |
| Retro | **Participant** — contributes to retro, approves actions | Per sprint |
| Course Correct | **Decision maker** — approves scope changes | As needed |

#### 2.4.5 Google Ecosystem Implementation — Tier 4

##### A. Gemini CLI — Primary State Engine Surface

At Tier 4, Gemini CLI serves as the **central governance hub** across sprint cycles.

###### Enterprise-Specific Commands

| Command | Tier 4 Addition | Purpose |
|---------|----------------|---------|
| `/plan:prfaq` | ✅ New | Working backwards (press release + FAQ) |
| `/stories:sprint` | Enhanced | Multi-sprint roadmap, cross-sprint dependencies |
| `/test:performance` | ✅ New | Load testing, benchmarks, performance baselines |
| `/retro:course-correct` | ✅ New | Mid-sprint scope/velocity adjustment |

###### Checkpoint Strategy for Multi-Sprint

```
Sprint 1:
  praxis-gate-6-stories-sprint-1
  praxis-gate-7-build-sprint-1-STORY-NNN (per story)
  praxis-gate-8-test-sprint-1
  praxis-gate-9-review-sprint-1
  praxis-gate-10-retro-sprint-1

Sprint 2:
  praxis-gate-6-stories-sprint-2
  praxis-gate-7-build-sprint-2-STORY-NNN
  ... etc.
```

Rollback to any sprint boundary: `gemini checkpoint restore praxis-gate-10-retro-sprint-1`

###### status.yaml Tracking at Tier 4

```yaml
project:
  level: 4
  current_phase: build
  current_sprint: 2
  total_sprints: 5
  stories:
    total: 32
    completed: 14
    in_progress: 3
    remaining: 15
  gates:
    last_passed: praxis-gate-7-build-sprint-2-STORY-015
    last_failed: null
  metrics:
    velocity: 7  # stories/sprint
    coverage: 84%
    security_findings: { critical: 0, high: 0, medium: 3 }
```

##### B. Code Assist at Tier 4

Same role as Tier 3 — **build-phase companion** for inline coding assistance. Additionally at Tier 4:

| Capability | Notes |
|-----------|-------|
| **MCP Integration** | Connect to DB schemas, API docs, monitoring dashboards via MCP servers for richer context |
| **Code Customization** | Use `.gemini/context/` files for domain-specific knowledge (entity definitions, business rules) |
| **Cross-file Navigation** | Code Assist navigates cross-service boundaries using GEMINI.md context hierarchy |

##### C. Antigravity at Tier 4

###### Enterprise Configuration

```json
{
  "agent_mode": "interactive",
  "permissions": {
    "file_edit": true,
    "file_create": true,
    "file_delete": true,
    "terminal_execute": true
  },
  "sandbox_mode": true,
  "task_groups": true
}
```

###### Large-Scale Task Groups

```
Sprint 2 Task Groups:
├── Group A: Backend API (Stories 007-010)
│   ├── Task: STORY-007 (auth service)     → Agent 1 (sandboxed)
│   ├── Task: STORY-008 (user service)     → Agent 2 (sandboxed)
│   ├── Task: STORY-009 (notification)     → Agent 3 (sandboxed)
│   └── Task: STORY-010 (integration)      → Agent 4 (after 7-9)
├── Group B: Frontend UI (Stories 011-013)
│   ├── Task: STORY-011 (dashboard)        → Agent 5 (sandboxed)
│   ├── Task: STORY-012 (settings)         → Agent 6 (sandboxed)
│   └── Task: STORY-013 (notifications UI) → Agent 7 (after 9,11)
└── Group C: Infrastructure (Story 014)
    └── Task: STORY-014 (CI/CD pipeline)   → Agent 8 (sandboxed)
```

##### D. Jules at Tier 4

###### Enterprise Usage

Jules is **maximally valuable at Tier 4** due to its async parallelism across many stories:

| Capability | Tier 4 Usage |
|-----------|-------------|
| **Parallel story implementation** | Submit 5-10 Jules tasks per sprint (one per story) |
| **Scheduled maintenance** | Weekly: dependency audit, dead code scan. Monthly: docs, coverage. |
| **CI/CD integration** | Trigger Jules tasks from GitHub Actions via REST API |
| **Cross-sprint tasks** | Automated tech debt reduction between sprints |

###### Jules REST API Integration

```bash
# Trigger Jules from CI/CD pipeline
jules create-task \
  --repo "org/project" \
  --branch "sprint-2" \
  --prompt "Implement STORY-015 from _praxis-output/stories/epics/EPIC-003/STORY-015.md. Follow AGENTS.md rules." \
  --label "sprint-2-build"
```

###### CI/CD Workflow with Jules

```yaml
# .github/workflows/jules-sprint-build.yml
name: Jules Sprint Build
on:
  workflow_dispatch:
    inputs:
      stories:
        description: 'Comma-separated story IDs'
        required: true
jobs:
  build-stories:
    strategy:
      matrix:
        story: ${{ fromJson(format('[{0}]', github.event.inputs.stories)) }}
    runs-on: ubuntu-latest
    steps:
      - uses: google/jules-action@v1
        with:
          task: |
            Implement the story in _praxis-output/stories/epics/*/STORY-${{ matrix.story }}.md
            Follow AGENTS.md rules. Max 500 lines. Run tests.
          auto-merge: false
```

###### Handoff Pattern: CLI → Jules → CLI (Tier 4)

```
=== ONE-TIME GOVERNANCE (Gemini CLI) ===
1. /discover → /plan:prfaq → /plan:prd → /validate → /architect → /design

=== PER-SPRINT CYCLE ===
2. [Gemini CLI] /stories:breakdown + /stories:sprint
3. [Jules ×N]  Submit all sprint stories in parallel
4. [Human]     Review Jules PRs (code review per story)
5. [Gemini CLI] /test:generate + /test:performance
6. [Gemini CLI] /review:security + /review:accessibility + /review:docs
7. [Gemini CLI] /retro:run (+ /retro:course-correct if needed)
8. → Next Sprint (return to step 2)

=== BETWEEN SPRINTS (Jules scheduled) ===
- Weekly: dependency audit, dead code scan
- Monthly: documentation check, test coverage audit
```

##### E. Tool Selection Matrix — Tier 4

| Criterion | Gemini CLI | Code Assist | Antigravity | Jules |
|-----------|-----------|-------------|-------------|-------|
| **Best For** | Governance hub | IDE coding companion | Parallel sandboxed tasks | Async story factory |
| **PRFAQ** | ✅ Primary | ❌ | ❌ | ❌ |
| **All 10 phases** | ✅ Full | ❌ | ❌ | ❌ |
| **Sprint Build** | ✅ Sequential | ✅ Per-file | ✅ Task groups | ⭐ **Parallel VMs** |
| **Performance Test** | ✅ /test:performance | ❌ | ❌ | ⚠️ Basic |
| **4-Domain Reviews** | ✅ Full | ❌ | ⚠️ | ⚠️ |
| **Course Correction** | ✅ /retro:course-correct | ❌ | ❌ | ❌ |
| **CI/CD Integration** | ⚠️ Manual | ❌ | ❌ | ✅ REST API |
| **Scheduled Tasks** | ❌ | ❌ | ❌ | ✅ Daily/Weekly/Monthly |
| **Recommendation** | ⭐ **Governance** | Build-phase | Alt. build engine | ⭐ **Build + Maintenance** |

---

## 3. Cross-Cutting Concerns

### 3.1 Quality Gates Summary

PRAXIS defines 10 quality gates — one per phase. Each gate acts as a checkpoint that blocks progress on failure.

| Gate | Phase | Checkpoint Name | Key Criteria | Tier Applicability | Gemini CLI |
|------|-------|----------------|-------------|-------------------|------------|
| 1 | Discover | `praxis-gate-1-discover` | Problem articulated, users identified, 3+ competitors | T3, T4 | `/discover:*` |
| 2 | Plan | `praxis-gate-2-plan` | All FRs have ACs, NFRs measurable, MoSCoW | T2, T3, T4 | `/plan:brief`, `/plan:prd` |
| 3 | Validate | `praxis-gate-3-validate` | 5-step check passes (INVEST, IEEE 830, atomic) | T2, T3, T4 | `/validate:requirements` |
| 4 | Architect | `praxis-gate-4-architect` | Readiness ≥ 90% across 7 dimensions | T2, T3, T4 | `/architect:readiness` |
| 5 | Design | `praxis-gate-5-design` | All features have flows, WCAG documented | T3, T4 | `/design:ux` |
| 6 | Stories | `praxis-gate-6-stories` | All requirements traced, stories estimated | T2, T3, T4 | `/stories:breakdown` |
| 7 | Build | `praxis-gate-7-build` | Compile, format, lint, type check, CC ≤10, no secrets, ≤500 lines | All tiers | `/build:*` |
| 8 | Test | `praxis-gate-8-test` | ≥80% line, ≥70% branch (T2+); all tests pass (all tiers) | All tiers | `/test:generate` |
| 9 | Review | `praxis-gate-9-review` | 0 Critical/High security; 0 A/AA a11y violations | T1 (lite), T2-T4 (full) | `/review:*` |
| 10 | Retro | `praxis-gate-10-retro` | Retro created, actions assigned | T3, T4 | `/retro:run` |

**Checkpoint-as-Gate Pattern**: Every passing gate creates a named Git checkpoint. On failure, rollback to the last passing gate: `gemini checkpoint restore {name}`.

### 3.2 Builder System

The Builder agent allows extending PRAXIS without modifying core framework files.

| Builder Action | Command | Output |
|---------------|---------|--------|
| Create custom agent | `/builder:create-agent` | `_praxis/agents/{name}.md` |
| Create custom workflow | `/builder:create-workflow` | `_praxis/workflows/{phase}/{name}.md` |
| Create custom template | `/builder:create-template` | `_praxis/templates/{name}.md` |

**Builder Rules**:
- New agents/workflows/templates are placed in the `_praxis/` directory
- They follow the same structure as existing PRAXIS files
- They integrate with existing governance (Golden Rules, DoR/DoD still apply)
- Custom agents can be made `always_autonomous` via `config.yaml`

**Google Ecosystem Builder Support**:
- **Gemini CLI**: Custom agents get TOML commands and `@`-imports
- **Antigravity**: Custom agents get `.agents/rules/` and `.agents/workflows/` entries
- **Jules**: Custom agent rules must be inlined in `AGENTS.md`
- **Code Assist**: Custom agents benefit from `GEMINI.md` context hierarchy

### 3.3 Knowledge Base Architecture

PRAXIS uses a **JIT (Just-In-Time) Knowledge Base** — a file-based RAG alternative that loads context only when needed.

```
_praxis/guidelines/knowledge-base.md (ROUTER — ~200 lines)
    │
    ├── "Architecture decision?" → architecture-styles-backend.md (~700 lines)
    ├── "Architecture decision?" → architecture-styles-frontend.md (~600 lines)
    ├── "Design pattern?"       → design-patterns.md (~800 lines)
    ├── "Integration pattern?"   → integration-patterns.md (~500 lines)
    ├── "SOLID / Clean Code?"    → principles.md (~600 lines)
    ├── "Backend structure?"     → backend-architecture.md (~500 lines)
    ├── "Frontend structure?"    → frontend-architecture.md (~500 lines)
    ├── "Code smells?"           → refactoring-guidelines.md (~500 lines)
    └── "Telemetry?"             → observability-guidelines.md (~600 lines)
                                  ─────────────────────────
                                  Total: ~5,800 lines of reference
```

**How it works**:
1. Agent reaches a decision point (e.g., "Which architecture style?")
2. Agent reads the **router** (`knowledge-base.md`, ~200 lines)
3. Router directs to the right **catalog** (e.g., `architecture-styles-backend.md`)
4. Agent loads only that catalog (~500-800 lines) — not all 5,800 lines
5. Agent makes decision using catalog guidance

**Gemini CLI Integration**: The router is loaded via `@_praxis/guidelines/knowledge-base.md` in TOML command prompts. Gemini CLI resolves the `@`-imports to load referenced catalogs.

### 3.4 Pre-Commit Quality Gates

PRAXIS recommends a pre-commit hook that enforces Gate 7 programmatically:

**Python Stack** (from `config.yaml`):

| Tool | Purpose | Gate Criterion |
|------|---------|---------------|
| `black` | Formatting | Required — auto-fix, block on failure |
| `ruff` / `flake8` | Linting | Required — block on errors |
| `mypy` | Type checking | Required — strict mode |
| `bandit` | Security scan | Advisory — track findings |
| `pytest --cov` | Coverage | Block merge below 80% line / 70% branch |

**JavaScript/TypeScript Stack**:

| Tool | Purpose | Gate Criterion |
|------|---------|---------------|
| `prettier` | Formatting | Required |
| `eslint` | Linting | Required — block on errors |
| `tsc --strict` | Type checking | Required |
| `npm audit` | Dependency scan | Advisory |
| `jest --coverage` | Coverage | Block below thresholds |

**Gemini CLI Hook Integration**:

```json
{
  "hooks": {
    "AfterTool": {
      "edit_file": "black ${file} && ruff check ${file} && mypy ${file}",
      "create_file": "black ${file} && ruff check ${file}"
    }
  }
}
```

This makes Gate 7 **programmatic** — every file edit triggers formatter + linter + type checker automatically.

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

The **canvas-location-resolution** rule (`_praxis/helpers.md#canvas-location-resolution`) is a single helper consumed by `/build:story`, `/spdd:prompt-update`, `/spdd:sync`, and Code Reviewer (Canvas-Code Sync dimension). Agents never branch on tier internally.

#### Gemini-specific resolution

| Surface | L0/L1 read | L2 read | L3/L4 read |
|---|---|---|---|
| `/build:story` (`build/story.toml`) | Inline REASONS in spec | Inline REASONS in story | Story wrapper → follow `Canvas:` field → standalone canvas |
| `/spdd:prompt-update` (SYNC-1) | Edit slim REASONS in spec | Edit REASONS sections in story | Edit standalone canvas; bump `canvas_version`; HITL re-approval |
| `/spdd:sync` (SYNC-2) | Edit Approach & Files line in spec | Edit §S in story | Edit §S in standalone canvas |
| Code Reviewer (Canvas-Code Sync) | Resolve via helper | Resolve via helper | Resolve via helper |

#### Why It Works

Without a canvas, agents commonly:
- Invent field names not in the data model
- Create inconsistent API endpoints
- Hallucinate business rules
- Place files in wrong architecture layers
- Return inconsistent error responses
- **Patch missing edge cases in code** instead of fixing the underlying spec

With a canvas, the agent has explicit contracts for every technical decision. **Sync-not-Handoff routing (§3.12)** ensures spec drift is caught and fixed in the canvas — not in code.

### 3.6 Ecosystem Integration Matrix

This is the comprehensive **4 tools × 10 phases × feature set** comparison that shows exactly which Google tool supports which PRAXIS capability.

#### Tool × Phase Support

| Phase | Gemini CLI | Code Assist | Antigravity | Jules |
|-------|-----------|-------------|-------------|-------|
| **Discover** | ✅ `/discover:*` | ⚠️ Chat research | ❌ | ❌ |
| **Plan** | ✅ `/plan:*` | ⚠️ Chat drafting | ❌ | ❌ |
| **Validate** | ✅ `/validate:*` | ❌ | ❌ | ❌ |
| **Architect** | ✅ `/architect:*` | ⚠️ Chat explore | ❌ | ❌ |
| **Design** | ✅ `/design:ux` | ⚠️ Chat design | ❌ | ❌ |
| **Stories** | ✅ `/stories:*` | ❌ | ❌ | ❌ |
| **Build** | ✅ `/build:*` | ✅ Agent mode | ✅ Agent + rules | ✅ VM per story |
| **Test** | ✅ `/test:*` | ✅ Generate | ✅ In sandbox | ✅ In VM |
| **Review** | ✅ `/review:*` | ❌ | ⚠️ Self-review | ⚠️ Basic |
| **Retro** | ✅ `/retro:*` | ❌ | ❌ | ❌ |

#### Tool × Feature Support

| Feature | Gemini CLI | Code Assist | Antigravity | Jules |
|---------|-----------|-------------|-------------|-------|
| **TOML Commands** | ✅ 41 commands (incl. /praxis:next, /spdd:prompt-update, /spdd:sync) | ❌ | ❌ | ❌ |
| **GEMINI.md Context** | ✅ Auto-load + hierarchy | ✅ Auto-load | ❌ | ❌ |
| **AGENTS.md** | ⚠️ Reads but prefers GEMINI | ❌ | ❌ | ✅ Primary |
| **`@`-imports** | ✅ Resolves file references | ⚠️ Limited | ❌ | ❌ |
| **.agents/ directory** | ❌ | ❌ | ✅ Rules + Workflows + Skills | ❌ |
| **Approval modes** | ✅ auto_edit / approve_always | ❌ | ✅ Agent modes | ❌ (async) |
| **Hooks** | ✅ SessionStart + AfterTool | ❌ | ❌ | ❌ |
| **Checkpointing** | ✅ Named checkpoints | ❌ | ❌ | ❌ |
| **Sandboxing** | ✅ Docker/Seatbelt | ❌ | ✅ Container isolation | ✅ VM isolation |
| **Plan Mode** | ✅ Review before execute | ❌ | ❌ | ❌ |
| **MCP Integration** | ✅ Connect external tools | ✅ Connect external tools | ❌ | ❌ |
| **Secret Redaction** | ✅ Automatic | ❌ | ❌ | ⚠️ VM-bounded |
| **Task Groups** | ❌ | ❌ | ✅ Parallel tasks | ❌ |
| **Scheduled Tasks** | ❌ | ❌ | ❌ | ✅ Daily/Weekly/Monthly |
| **REST API** | ❌ | ❌ | ❌ | ✅ CI/CD integration |
| **Browser Subagent** | ❌ | ❌ | ✅ UI verification | ❌ |
| **Green by Design** | ✅ Efficiency review + config | ✅ Inline efficiency hints | ✅ Rule-based checks | ✅ Bounded resources |

#### Recommended Tool per Tier

| Tier | Primary Tool | Secondary Tool | Async/Batch Tool |
|------|-------------|---------------|-----------------|
| **Tier 0** | Gemini CLI (`/build:quick`) | Code Assist (inline fix) | Jules (async bugs) |
| **Tier 1** | Gemini CLI (`/build:spec`) | Code Assist (IDE coding) | Jules (async feature) |
| **Tier 2** | Gemini CLI (full pipeline) | Code Assist + Antigravity (build) | Jules (parallel stories) |
| **Tier 3** | Gemini CLI (governance hub) | Antigravity (sandboxed build) | Jules (story factory) |
| **Tier 4** | Gemini CLI (governance hub) | Antigravity (task groups) | Jules (story factory + CI/CD) |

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
| **Refactoring Smell Detection** | Refactoring review dimension in Code Reviewer: Long Method, Large Class, Duplicate Code, Feature Envy, Long Parameter List, Dead Code, Primitive Obsession — Refactoring Guru methodology |
| **Observability Posture** | Observability review dimension in Code Reviewer: structured logging, log levels, no PII, correlation IDs, metrics instrumentation, trace context propagation |
| **Resource Efficiency (Readiness)** | Advisory dimension in architecture readiness check — caching, async, pagination, and right-sizing strategies |
| **DoD Efficiency criteria** | 6 new criteria at L2+, 1 at L1, 1 at L0 covering pagination, caching, event patterns, and algorithm efficiency |
| **Tiered enforcement** | `config.yaml → green_enforcement`: `enforce` (blocking, for greenfield) or `advise` (advisory, for brownfield) |
| **Refactoring enforcement** | `config.yaml → refactoring_mode`: `advise` (advisory, user-driven default) or `enforce` (blocking, for strict code-health policies) |
| **Observability enforcement** | `config.yaml → observability_enforcement`: `enforce` (blocking, for projects with telemetry), `advise` (advisory default), or `off` (skip for prototypes) |

#### Gemini Implementation

All 4 Google tools enforce green patterns through their existing PRAXIS integration:

| Tool | Green Enforcement Mechanism |
|------|-----------------------------|
| **Gemini CLI** | `/build:review` includes Efficiency, Refactoring, and Observability dimensions; `config.yaml` controls enforcement severity for each |
| **Code Assist** | GEMINI.md context includes efficiency, refactoring, and observability guidelines; inline suggestions follow these patterns |
| **Antigravity** | `.agents/rules/` include efficiency checks; sandbox prevents resource waste |
| **Jules** | VM isolation naturally bounds resources; AGENTS.md includes efficiency criteria |

#### Why Not Measure CO₂?

Measuring carbon emissions from code analysis requires additional inference calls, benchmarking, and profiling — all of which consume compute resources. The measurement paradox: the act of measuring would produce more emissions than it prevents. PRAXIS takes the opposite approach: **prevent waste at design time** through enforced patterns, making measurement unnecessary.

---

### 3.8 Safe by Design

PRAXIS treats safety as a **structural property of every workflow**, not an optional configuration. Human-in-the-loop confirmation, blast radius analysis, spec traceability, and full test suite anti-regression are embedded into every tier — making unsafe autonomous execution impossible by design.

#### Safety Mechanisms (All Tiers)

| Mechanism | What it prevents | Where enforced |
|-----------|-------------------|----------------|
| **HITL plan confirmation** | Agent writes code without human awareness | Tier 0: `/build:quick` Plan step; Tier 1+: Spec creation step |
| **Spec traceability** | Changes with no record | All tiers: SPEC-NNN / STORY-NNN artifacts in `.gemini/specs/` |
| **Blast radius analysis** | Modifying a file without understanding dependents | Tier 0: Plan step; Tier 1: story-lite; Tier 2+: full blast radius |
| **Full test suite baseline** | Building on broken ground | All tiers: Step 0 / Step 2 baseline before coding |
| **Full test suite anti-regression** | Partial test runs miss regressions | All tiers: full project suite vs. baseline |
| **Escalation triggers** | Undersized treatment of complex changes | All tiers: DoR + automatic tier escalation |
| **Human repository ownership** | Agent pushes code directly | All tiers: agent recommends commits, human owns repo |
| **Quality gates** | Defective code progresses | All tiers: blocking gates + checkpoint rollback |

#### Tier-by-Tier Safety Matrix

| Safety Feature | Tier 0 | Tier 1 | Tier 2 | Tier 3 | Tier 4 |
|---------------|--------|--------|--------|--------|--------|
| HITL plan confirmation | ✅ | ✅ | ✅ | ✅ | ✅ |
| Spec traceability | ✅ (story-lite) | ✅ (story-lite) | ✅ (full story) | ✅ (full story) | ✅ (full story) |
| Blast radius analysis | ✅ | ✅ | ✅ | ✅ | ✅ |
| Full test suite anti-regression | ✅ | ✅ | ✅ | ✅ | ✅ |
| Human repository ownership | ✅ | ✅ | ✅ | ✅ | ✅ |

#### Jules Adaptation

For async agents like Jules that cannot pause for HITL confirmation, the gate shifts to the **pull request review**: Jules creates the spec, implements, and submits a PR. The human reviews spec + blast radius + changes before merging. No code reaches main without human awareness.

#### Gemini CLI Implementation

- **`/build:quick`**: TOML command prompt includes spec creation, blast radius, and explicit `WAIT for user confirmation` instruction
- **`settings.json`**: `approval_mode: auto_edit` is appropriate because the HITL gate is built into the workflow (Step 1), not delegated to the approval mode system
- **Checkpoint**: Checkpoint created after successful completion enables rollback if issues surface later

#### Enforcement

Safe by Design is **always active** — it cannot be weakened or disabled. Unlike `green_enforcement` or `refactoring_mode`, there is no config switch. Safety is non-negotiable.

---

### 3.9 Refactoring — Guided Code Health

PRAXIS integrates refactoring as a core capability following the **Refactoring Guru** methodology. Green by Design prevents waste in new code; refactoring cures waste in existing code. Together they form the code-health lifecycle: prevention → detection → cure.

#### Code Smell Detection (5 Categories)

| Category | Example Smells |
|----------|---------------|
| **Bloaters** | Long Method, Large Class, Long Parameter List, Primitive Obsession |
| **OO Abusers** | Switch Statements, Parallel Inheritance Hierarchies |
| **Change Preventers** | Divergent Change, Shotgun Surgery |
| **Dispensables** | Dead Code, Duplicate Code, Speculative Generality |
| **Couplers** | Feature Envy, Inappropriate Intimacy |

#### Refactoring Techniques (5 Groups)

| Technique Group | Example Techniques |
|----------------|-------------------|
| **Composing Methods** | Extract Method, Inline Method, Replace Temp with Query |
| **Moving Features** | Move Method, Extract Class, Hide Delegate |
| **Simplifying Conditionals** | Decompose Conditional, Replace Conditional with Polymorphism |
| **Simplifying Method Calls** | Rename Method, Introduce Parameter Object |
| **Dealing with Generalization** | Pull Up Field, Extract Subclass, Replace Inheritance with Delegation |

#### Gemini CLI Commands

| Command | TOML File | Purpose |
|---------|-----------|--------|
| `/refactor:analyze {scope}` | `refactor/analyze.toml` | Detect smells, map techniques, assess blast radius |
| `/refactor:plan {scope}` | `refactor/plan.toml` | Generate ordered refactoring plan with safety steps |

#### Enforcement

```yaml
refactoring_mode: advise  # advise (Medium, default) | enforce (High, blocking)
```

The Code Reviewer's Refactoring Smell Detection dimension applies this enforcement during `/build:review`. Available at Tier 1+.

See `_praxis/guidelines/refactoring-guidelines.md` for the full smell catalog (§14.2), technique reference (§14.3), and safety checklist (§14.5).

---

### 3.10 Observability — Three-Pillar Telemetry

PRAXIS integrates observability as a core quality dimension covering **metrics, logs, and traces** across three focus areas: backend, frontend, and agentic systems.

#### Three Pillars × Three Focuses

| Pillar | Backend | Frontend | Agentic |
|--------|---------|----------|--------|
| **Metrics** | RED method (Rate, Errors, Duration) | Core Web Vitals (LCP, FID, CLS) | Cost, Latency, Quality |
| **Logs** | Structured JSON, correlation IDs | Error reporting with context | Agent orchestration events |
| **Traces** | Distributed spans, W3C traceparent | Fetch/XHR trace propagation | Tool call chains, LLM spans |

#### Gemini CLI Command

| Command | TOML File | Purpose |
|---------|-----------|--------|
| `/review:observability {scope}` | `review/observability.toml` | Evaluate telemetry coverage across all three pillars |

#### Enforcement

```yaml
observability_enforcement: advise  # enforce (High) | advise (Medium, default) | off (skip)
```

The Code Reviewer's Observability Posture dimension applies this enforcement during `/build:review`. PII in logs is **ALWAYS High severity** regardless of mode. Available at Tier 2+.

#### Gemini Context Wiring

| File | Content |
|------|---------|
| `GEMINI.md` | Observability enforcement mode and section reference |
| `backend/GEMINI.md` | Backend-specific: RED method, structured logging, trace propagation |
| `frontend/GEMINI.md` | Frontend-specific: Core Web Vitals, error reporting, trace interceptors |
| `tests/GEMINI.md` | Observability test coverage requirements |

See `_praxis/guidelines/observability-guidelines.md` for the full three-pillar reference (§15.2–§15.4) and OpenTelemetry patterns (§15.10).

---

### 3.11 Orchestration as Code

PRAXIS v1.1 replaces the orchestrator agent with a **State Engine** — deterministic routing through TOML commands, hooks, and the rulebook at `_praxis/governance/orchestration-rules.md`. No agent decides "what comes next" via LLM judgment.

> Reference content: see `praxis_core_doc.md` §3.11 for the rulebook structure, state variables, transition table, and reason codes (model-agnostic). This section covers the **Gemini-specific implementation**.

#### Implementation surfaces in Gemini

| Component | File | Purpose |
|---|---|---|
| Rulebook | `_praxis/governance/orchestration-rules.md` | §2 phase transition table, §3 verdict schema, §4 SYNC routing |
| Routing query | `.gemini/commands/status.toml` | `/status` — applies §2 by table lookup; emits structured report |
| Pure router | `.gemini/commands/praxis/next.toml` | `/praxis:next` — single-line output for hooks |
| Verdict writer | `.gemini/scripts/gate-verdict.sh` + `gate-verdict.ps1` | Writes `gates.gate_{N}` to status.yaml; pure shell + yq |
| Drift detector | `.gemini/scripts/sync-check.sh` + `sync-check.ps1` | AfterTool hook on source-file writes |
| Hook config | `.gemini/settings.json` | `AfterTool` entries — `command_unix` + `command_windows` for cross-platform |

#### Antigravity parallel implementation

| Component | File |
|---|---|
| Status workflow | `.agents/workflows/status.md` (rewritten — no Orchestrator persona) |
| Pure router | `.agents/workflows/praxis-next.md` |
| Process Analyst skill | `.agents/skills/process-analyst/SKILL.md` (replaces deleted `orchestrator/SKILL.md`) |

#### Why deterministic routing matters in Gemini

The `/status` command in v1.0 was prompt-heavy — it loaded the orchestrator agent definition (~500 tokens), applied LLM reasoning over `status.yaml`, and emitted a recommendation. v1.1 makes it a TOML+helper lookup: read the rulebook, match the row, emit. Token savings per `/status` call: ~70%. More importantly, the Engine is **provably correct** for any state in the table, where the v1.0 orchestrator was provably *not* correct (it could re-derive different routing decisions for the same state).

---

### 3.12 Structured-Prompt Driven Development (SPDD)

PRAXIS v1.1 integrates the SPDD methodology — treating the structured prompt as a first-class, versioned implementation artifact. See `praxis_core_doc.md` §3.12 for the full methodology reference (REASONS structure, 6-step workflow → 10-phase mapping, HA Skills, Sync rules).

#### SPDD commands in Gemini

The `.gemini/commands/spdd/` directory contains the canvas-evolution commands. All canvas reads/writes go through `_praxis/helpers.md#canvas-location-resolution` — so the same TOML works regardless of tier.

| Command | TOML | Approval | Agent | When |
|---|---|---|---|---|
| `/spdd:prompt-update {story-id}` | `.gemini/commands/spdd/prompt-update.toml` | `approve_always` (re-approval mandatory) | Scrum Master | Gate 7/8 fail with SYNC-class reason |
| `/spdd:sync {story-id}` | `.gemini/commands/spdd/sync.toml` | `auto_edit` (structural only) | Code Reviewer | After non-behavioral refactor |

#### Existing TOML commands updated in v1.1

| Command | Change |
|---|---|
| `.gemini/commands/build/story.toml` | Reads canvas via resolution helper. On SYNC-class Gate 7 fail, emits verdict + STOPS — does NOT patch code. |
| `.gemini/commands/stories/breakdown.toml` | Generates REASONS canvas in tier-aware mode. HITL approval at end is binding Gate 6. |
| `.gemini/commands/build/quick.toml`, `build/spec.toml` | Author slim REASONS at L0/L1. |
| `.gemini/commands/test/generate.toml` | Tests derived strictly from canvas §R/§O/§Safeguards. Failing test for case not in §Safeguards routes to SYNC-1. |

#### Jules Input Contract

Jules consumes an **approved REASONS Canvas** — never a raw user prompt. The contract is enforced via prompt template in `JULES.md`:

1. **Canvas resolution by tier** (per AGENTS.md): L0/L1 inline in spec; L2 inline in story; L3/L4 follow `Canvas:` field to standalone canvas.
2. **Approval check**: if `approved_by` is null → HALT and PR-comment "Canvas not approved — Gate 6 required first".
3. **Generation rule**: code generated from §O Operations; Norms applied; Safeguards honored.
4. **Halting protocol** (Sync-not-Handoff): on Safeguards violation OR edge case not in §Safeguards, **HALT and PR-comment**: `"Canvas needs SYNC-1 — reason: <reason_code>"`. **Do NOT patch the code.**
5. **PR template**: include "Canvas Events Touched" section listing the `evt-*` IDs paired with the change.

#### Code Assist as the Iterative Review surface

Code Assist is the natural place for HA-3 Iterative Review — refining the canvas before passing it to Gemini CLI / Jules for code generation:

- **Saved prompt**: "Analyze this REASONS Canvas. Check (1) §E completeness vs §O references, (2) §S file map matches §O writes, (3) §N covers cross-cutting concerns, (4) §Safeguards covers all error paths in §O. Report gaps."
- The developer iterates in Code Assist, then hands off:
  - To Gemini CLI (`/stories:breakdown` to finalize and capture HITL approval) OR
  - To Jules (`/build:story` after Gate 6 approval)

This split reserves Gemini CLI for full-flow execution and Code Assist for inline review.

---

### 3.13 Canvas Audit & Churn Metrics

Canvas events (created / updated / synced) are tracked as first-class audit entries, computed by the Process Analyst into per-story and per-sprint canvas-churn metrics. See `praxis_core_doc.md` §3.13 for the full event schema and churn-report shape.

#### Audit pipeline in Gemini

| Component | File | Trigger |
|---|---|---|
| Audit writer | `.gemini/scripts/audit-canvas.sh` + `audit-canvas.ps1` | AfterTool hook on `/stories:breakdown`, `/spdd:prompt-update`, `/spdd:sync`, `/build:quick`, `/build:spec` |
| Hook config | `.gemini/settings.json` AfterTool block | Matcher: `"command": "/stories:breakdown\|/spdd:prompt-update\|..."` |
| On-disk layout | `_praxis-output/audit/session-{date}.yaml` (canvas_events: block) + optional dedicated dir per `canvas_health.audit_events_dir` |
| Consumer | Process Analyst — `/retro:run` reads sprint-window session files; renders `canvas-churn-{N}.md` |

The audit writer is **pure shell + sha256** — zero LLM tokens per event. It also bumps `metrics.canvas_updates`, `metrics.sync_1_count`, and `metrics.sync_2_count` in `status.yaml`.

#### Cross-iteration loop in Gemini

`/retro:run` (`retro/run.toml`) writes three artifacts: retrospective, course-correction, canvas-churn. The next sprint's `/stories:breakdown` (`stories/breakdown.toml`) reads only the **summary + "Patterns to Surface" section** of `canvas-churn-{N-1}.md` as JIT context — not the full canvas history. This keeps the context window small while still propagating learning across sprints.

---

## 4. Quick Reference

### 4.1 Complete Command Reference

All PRAXIS commands organized by phase, with tier availability:

| Command | Phase | Purpose | T0 | T1 | T2 | T3 | T4 |
|---------|-------|---------|----|----|----|----|-----|
| `/project:setup` | Init | Initialize project with PRAXIS | ✅ | ✅ | ✅ | ✅ | ✅ |
| `/project:verify` | Init | Verify setup completeness | ✅ | ✅ | ✅ | ✅ | ✅ |
| `/task:classify` | Init | Determine task level (0–4) | ✅ | ✅ | ✅ | ✅ | ✅ |
| `/status` | Any | Show current state + next action | ✅ | ✅ | ✅ | ✅ | ✅ |
| `/help` | Any | Full command reference | ✅ | ✅ | ✅ | ✅ | ✅ |
| `/discover:brainstorm` | Discover | 8 ideation techniques | — | — | — | ✅ | ✅ |
| `/discover:research` | Discover | Market + competitive research | — | — | — | ✅ | ✅ |
| `/discover:domain` | Discover | Domain modeling + ubiquitous language | — | — | — | ✅ | ✅ |
| `/plan:brief` | Plan | Product brief (FRs, NFRs, ACs) | — | — | ✅ | — | — |
| `/plan:prd` | Plan | Full PRD (FR-NNN, NFR-NNN) | — | — | — | ✅ | ✅ |
| `/plan:prfaq` | Plan | Working backwards (press release + FAQ) | — | — | — | — | ✅ |
| `/validate:requirements` | Validate | 5-step requirement quality check | — | — | ✅ | ✅ | ✅ |
| `/architect:design` | Architect | System architecture + JIT KB | — | — | ✅ | ✅ | ✅ |
| `/architect:readiness` | Architect | 7-dimension readiness scoring | — | — | ✅ | ✅ | ✅ |
| `/design:ux` | Design | User flows + WCAG + design tokens | — | — | — | ✅ | ✅ |
| `/stories:breakdown` | Stories | Epic → story decomposition with AI Specs | — | — | ✅ | ✅ | ✅ |
| `/stories:sprint` | Stories | Sprint planning + dependency graph | — | — | ✅ | ✅ | ✅ |
| `/build:quick {desc}` | Build | Tier 0 micro-fix (single file) | ✅ | — | — | — | — |
| `/build:spec {desc}` | Build | Tier 1 spec + implement (≤3 files) | — | ✅ | — | — | — |
| `/build:story {id}` | Build | Implement a story per AI Specs | — | — | ✅ | ✅ | ✅ |
| `/build:review {files}` | Build | Code review of specified files | — | ✅ | ✅ | ✅ | ✅ |
| `/test:strategy` | Test | Create test strategy document | — | — | ✅ | ✅ | ✅ |
| `/test:generate` | Test | Generate test suites (ISTQB) | — | — | ✅ | ✅ | ✅ |
| `/test:gherkin` | Test | Generate Gherkin acceptance tests | — | — | — | ✅ | ✅ |
| `/test:performance` | Test | Performance/load testing | — | — | — | — | ✅ |
| `/review:security` | Review | 4-domain security scan | — | — | ✅ | ✅ | ✅ |
| `/review:accessibility` | Review | WCAG 2.2 AA audit | — | — | ✅ | ✅ | ✅ |
| `/review:docs` | Review | Documentation completeness | — | — | ✅ | ✅ | ✅ |
| `/review:observability` | Review | Three-pillar telemetry check | — | — | ✅ | ✅ | ✅ |
| `/refactor:analyze` | Refactor | Detect smells, map techniques | — | ✅ | ✅ | ✅ | ✅ |
| `/refactor:plan` | Refactor | Generate refactoring plan | — | ✅ | ✅ | ✅ | ✅ |
| `/retro:run` | Retro | Sprint retrospective | — | — | — | ✅ | ✅ |
| `/retro:course-correct` | Retro | Mid-sprint adjustment | — | — | — | — | ✅ |
| `/builder:create-agent` | Meta | Create custom agent | ✅ | ✅ | ✅ | ✅ | ✅ |

### 4.2 Agent Activation Matrix

| Agent | T0 | T1 | T2 | T3 | T4 | Mode | Always Auto? |
|-------|----|----|----|----|-----|------|-------------|
| **Project Setup** | ⚪ | ⚪ | ⚪ | 🟢 | 🟢 | Interactive | No |
| **Analyst** | — | — | — | 🟢 | 🟢 | Interactive | No |
| **Product Manager** | — | — | 🟢 | 🟢 | 🟢 | Interactive | No |
| **Validator** | — | — | 🟢 | 🟢 | 🟢 | Autonomous | ✅ |
| **Architect** | — | — | 🟢 | 🟢 | 🟢 | Interactive | No |
| **UX Designer** | — | — | — | 🟢 | 🟢 | Interactive | No |
| **Scrum Master** | — | — | 🟢 | 🟢 | 🟢 | Interactive | No |
| **Backend Developer** | 🟢 | 🟢 | 🟢 | 🟢 | 🟢 | Autonomous | ✅ |
| **Frontend Developer** | 🟢 | 🟢 | 🟢 | 🟢 | 🟢 | Autonomous | ✅ |
| **Test Engineer** | 🟡 | 🟢 | 🟢 | 🟢 | 🟢 | Interactive | No |
| **Code Reviewer** | — | 🟢 | 🟢 | 🟢 | 🟢 | Autonomous | ✅ |
| **Security Reviewer** | — | — | 🟢 | 🟢 | 🟢 | Autonomous | ✅ |
| **Accessibility Checker** | — | — | 🟢 | 🟢 | 🟢 | Autonomous | ✅ |
| **Doc Reviewer** | — | — | 🟢 | 🟢 | 🟢 | Interactive | No |
| **Process Analyst** | ⚪ | ⚪ | ⚪ | 🟢 | 🟢 | Interactive | No |
| **Builder** | ⚪ | ⚪ | ⚪ | ⚪ | ⚪ | Interactive | No |

🟢 = Active | 🟡 = Implicit (runs as part of build) | ⚪ = Available on demand | — = Not used

### 4.3 Artifact Output Map

| Phase | Output File | Directory | Format | Used By |
|-------|-----------|-----------|--------|---------|
| Init | `project-context.md` | `_praxis-output/` | Markdown | All phases |
| Init | `status.yaml` | `_praxis-output/` | YAML | All phases |
| Discover | `research-brief.md` | `_praxis-output/discovery/` | Markdown | Plan |
| Plan | `product-brief.md` | `_praxis-output/planning/` | Markdown | Validate, Architect |
| Plan | `PRD.md` | `_praxis-output/planning/` | Markdown | Validate, Architect |
| Plan | `PRFAQ.md` | `_praxis-output/planning/` | Markdown | Plan (T4) |
| Validate | Annotated PRD | `_praxis-output/planning/` | Markdown | Architect |
| Architect | `architecture.md` | `_praxis-output/architecture/` | Markdown | Design, Stories, Build |
| Architect | `ADR-{NNN}.md` | `_praxis-output/architecture/adrs/` | Markdown | Build, Review |
| Design | `ux-design.md` | `_praxis-output/design/` | Markdown | Stories |
| Stories | `STORY-{NNN}.md` | `_praxis-output/stories/epics/{epic}/` | Markdown | Build |
| Stories | `sprint-plan.yaml` | `_praxis-output/stories/` | YAML | Build, Retro |
| Build | Source code | `backend/`, `frontend/` | Various | Test, Review |
| Build | Spec files | `.gemini/specs/` | Markdown | Build (T0-T1) |
| Test | Test suites | `tests/` | Various | Review |
| Review | `security-review-{date}.md` | `_praxis-output/reviews/` | Markdown | Retro |
| Review | `accessibility-review-{date}.md` | `_praxis-output/reviews/` | Markdown | Retro |
| Review | `doc-review-{date}.md` | `_praxis-output/reviews/` | Markdown | Retro |
| Review | `code-review-{date}.md` | `_praxis-output/reviews/` | Markdown | Retro |
| Retro | `retro-sprint-{N}.md` | `_praxis-output/retro/` | Markdown | Next Sprint |
| Audit | `session-{date}.yaml` | `_praxis-output/audit/` | YAML | Compliance |

### 4.4 Governance Checklist

#### DoR by Tier

| Tier | DoR Type | Key Criteria |
|------|----------|-------------|
| T0 | Lite (3 criteria) | Single file, clear purpose, no API changes |
| T1 | Lite (5 criteria) | ≤3 files, clear purpose, no contract changes, files identified, ≥1 AC |
| T2+ | Full (6 steps) | Granularity, INVEST, IEEE 830, Completeness, Conflict-free, What/Where/Why |

#### DoD by Tier

| Tier | DoD Type | Criteria Count | Key Additions |
|------|----------|---------------|---------------|
| T0 | Micro (7) | 7 | Compiles, formatted, **full test suite passes**, no secrets, input safe, no sensitive logs, no unbounded queries |
| T1 | Small (11) | 11 | + ≥1 test, linter clean, LLM output safe, efficient patterns, spec completed |
| T2+ | Full (~50) | 8 categories | + Coverage targets, 4-domain security, WCAG, docs, conventional commits, **efficiency & sustainability** |

---

## Appendix

### A. Glossary

| Term | Definition |
|------|-----------|
| **PRAXIS** | From *prâxis* (πρᾶξις): action informed by reflection. Not an acronym |
| **Tier / Level** | Scale classification (0–4) determining active phases and governance depth |
| **Gate** | Quality checkpoint between phases; blocks progress on failure |
| **Green by Design** | PRAXIS sustainability principle — preventing computational waste through structural enforcement rather than measurement |
| **REASONS Canvas** (formerly AI Implementation Spec) | Binding implementation specification (R/E/A/S/O/N/Safeguards) per story; HITL Gate 6 approval. See §3.5. |
| **State Engine** | Deterministic routing (table lookup) defined in `_praxis/governance/orchestration-rules.md`. Replaces v1.0 Orchestrator agent. See §3.11. |
| **SYNC-1 / SYNC-2** | Sync-not-Handoff routing: SYNC-1 = canvas update before code regenerate (logic correction); SYNC-2 = canvas mirror after refactor (structural). See §3.12. |
| **Process Analyst** | Phase 10 owner; produces retrospective + course-correction + canvas-churn report. See `_praxis/agents/process-analyst.md`. |
| **JIT Loading** | Just-In-Time loading of reference catalogs — loads only what's needed |
| **Artifact Chain** | Linear context flow where each phase reads only its predecessor's output |
| **TOML Command** | Custom command definition for Gemini CLI (`.gemini/commands/*.toml`) |
| **DoR** | Definition of Ready — criteria a requirement must meet before implementation |
| **DoD** | Definition of Done — criteria a story must meet to be considered complete |
| **DORA** | DevOps Research and Assessment — industry framework for software delivery |
| **INVEST** | Independent, Negotiable, Valuable, Estimable, Small, Testable — story quality criteria |
| **PRFAQ** | Press Release + FAQ — Amazon's "Working Backwards" methodology |
| **CC** | Cyclomatic Complexity — code complexity metric (max 10 per function) |
| **Checkpoint** | Named Git restore point created at each passing gate |
| **Phase-Contextual** | Dynamic adjustment of tool access and approval modes based on current phase |
| **GEMINI.md** | Root context file that Gemini CLI and Code Assist auto-load for project conventions |
| **AGENTS.md** | Project-root file read by Jules for behavioral rules and coding standards |
| **.agents/** | Directory structure used by Antigravity IDE for rules, workflows, and skills |

### B. Template Reference

| Template | File | Used By | Purpose |
|----------|------|---------|---------|
| Product Brief | `_praxis/templates/product-brief.md` | PM (Tier 2) | Lightweight planning document |
| PRD | `_praxis/templates/prd.md` | PM (Tier 3-4) | Full product requirements document |
| Architecture | `_praxis/templates/architecture.md` | Architect | System architecture template |
| Story (Full) | `_praxis/templates/story.md` | Scrum Master (Tier 2+) | Full story with REASONS Canvas (embedded at L2; wrapper at L3/L4) |
| REASONS Canvas (standalone) | `_praxis/templates/reasons-canvas.md` | Scrum Master (Tier 3/4) | L3/L4 standalone canvas linked from story wrapper |
| Story (Lite) | `_praxis/templates/story-lite.md` | Dev (Tier 1) | Lightweight spec for small tasks |
| Test Strategy | `_praxis/templates/test-strategy.md` | Test Engineer | Test approach document |
| Security Review | `_praxis/templates/security-review.md` | Security Reviewer | 4-domain security audit template |
| Retrospective | `_praxis/templates/retrospective.md` | Process Analyst | Sprint retro template |

### C. Google Tool Feature Comparison Matrix

Comprehensive comparison of all four Google AI development tools for PRAXIS implementation:

| Feature / Capability | Gemini CLI | Code Assist | Antigravity IDE | Jules |
|---------------------|-----------|-------------|----------------|-------|
| **Interface** | Terminal (CLI) | IDE Extension | Full IDE | Web Dashboard + API |
| **Interaction Mode** | Chat + Commands | Inline + Chat + Agent | Chat + Agent + Multi-Agent | Async (task → PR) |
| **Context Source** | `GEMINI.md` hierarchy | `GEMINI.md` hierarchy | `.agents/` directory | `AGENTS.md` |
| **Command System** | TOML custom commands | None | Markdown workflows | None (prompt-based) |
| **File Operations** | Read + Write + Create | Read + Write (IDE) | Read + Write + Create + Delete | Read + Write + Create |
| **Terminal Access** | Full | Via IDE | Full | Full (in VM) |
| **Approval Modes** | `auto_edit`, `approve_always` | Manual apply | Agent modes + permissions | None (async) |
| **Hooks** | `SessionStart`, `AfterTool` | None | None | Setup script only |
| **Checkpointing** | Named checkpoints (Git-based) | None | None | Git commits |
| **Sandboxing** | Docker / Seatbelt | None | Container isolation | VM isolation |
| **Plan Mode** | ✅ Review plan before execution | None | None | None |
| **MCP Integration** | ✅ Connect external tools | ✅ Connect external tools | None | None |
| **Secret Redaction** | ✅ Automatic | None | None | VM-bounded |
| **Multi-Agent** | Single (role-switching) | Single | Multiple agents + task groups | Single (one VM per task) |
| **Task Parallelism** | Sequential | Sequential | Task groups | Multiple VMs |
| **Browser Testing** | None | None | Browser subagent | None |
| **Scheduled Tasks** | None | None | None | Daily/Weekly/Monthly |
| **REST/CI API** | None | None | None | REST API + GitHub Actions |
| **Governance Layers** | All 4 (full enforcement) | Layers 1-2 (behavioral) | All 4 (via agent config) | Layers 1-3 (no phase-ctx) |
| **Offline / Local** | Local execution | IDE-based | IDE-based | Cloud VM |
| **Cost Model** | API tokens | IDE subscription | IDE subscription | Per-task pricing |

---

---

## Appendix D — v1.1 Migration Notes (Antigravity .agents/ file changes)

> The full v1.1 implementation reference lives in §3.11 (Orchestration as Code), §3.12 (SPDD), and §3.13 (Canvas Audit & Churn Metrics). This appendix is a focused changelog of `.agents/` changes for users migrating an existing Antigravity-configured project from v1.0 → v1.1.

| File | Change |
|---|---|
| `.agents/skills/orchestrator/SKILL.md` | **Deleted** |
| `.agents/skills/process-analyst/SKILL.md` | **Created** — Phase 10 owner; mirrors `_praxis/agents/process-analyst.md` |
| `.agents/workflows/status.md` | **Edited** — points at orchestration-rules.md; drops "Orchestrator persona" framing |
| `.agents/workflows/praxis-next.md` | **Created** — pure router (Antigravity equivalent of `/praxis:next`) |
| `.agents/workflows/spdd-prompt-update.md` | **Created** — SYNC-1 workflow for Antigravity |
| `.agents/workflows/spdd-sync.md` | **Created** — SYNC-2 workflow |
| `.agents/workflows/build-quick.md` | **Edited** — slim REASONS adoption |
| `.agents/workflows/build-spec.md` | **Edited** — slim REASONS adoption |
| `.agents/skills/code-reviewer/SKILL.md` | **Edited** — adds Canvas-Code Sync as a 9th review dimension |
| `.agents/rules/praxis-core.md` | **Edited** — adds Sections V (State Engine Owns Routing) and VI (REASONS Canvas Is the Spec) |

**Migration steps**:
1. Pull the new `.agents/` files (or re-copy the framework directory).
2. Existing `_praxis-output/status.yaml` files keep working — the State Engine treats absent `gates.*` and `routing.*` keys as `unknown` and falls back to artifact-directory inspection.
3. Existing stories at L2 keep their AI Implementation Spec sections — the canvas-location-resolution rule reads them as inline REASONS sections (Description + AC → §R, Data Model → §E, etc.). To migrate, run `/stories:breakdown --rewrite` (one-shot migration tool — deferred to v1.2).
4. Existing reviews and retros are unchanged; new sprints automatically use the Process Analyst flow.

---

> **HTML Documentation**: Open `praxis-docs.html` in a browser (served via local HTTP) for an interactive view with sidebar navigation, search, Mermaid diagram rendering, and tabbed Core/Google Ecosystem sections.

---

*End of PRAXIS Framework — Google Ecosystem Implementation Guide*
