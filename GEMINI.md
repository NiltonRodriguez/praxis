# PRAXIS — {Project Name}

> Framework: PRAXIS v1.1 | AI-driven development with enterprise governance + State Engine + SPDD
> Toolchain: Google Gemini (CLI, Code Assist, Jules) + Antigravity IDE

## Project Summary

{Brief description: what the project does, primary tech stack, deployment target.}

## Methodology

This project uses PRAXIS for AI-driven development.
- 10 phases: Discover → Plan → Validate → Architect → Design → Stories → Build → Test → Review → Retro
- **State Engine owns routing** (no orchestrator agent). Routing is deterministic table lookup against `_praxis/governance/orchestration-rules.md` §2 — never LLM judgment. Type `/status` or `/praxis:next` to see the engine's verdict.
- **Stories produce REASONS Canvases** (R/E/A/S/O/N/Safeguards). At L0/L1 the canvas is slim and embedded in the spec; at L2 it's embedded in the story; at L3/L4 it's a standalone file linked from the story wrapper.
- **Sync-not-Handoff (SPDD)**: when Gate 7/8 fails because of a missing edge case, missing Operation, or Safeguard violation, the engine routes to `/spdd:prompt-update` (canvas update + re-approval + regenerate). Code is NOT patched in place.
- Type `/help` for full command reference.

## Golden Rules

@_praxis/governance/golden-rules.md

## Critical Rules

1. No implementation without validated requirements — check `_praxis-output/planning/`
2. Follow the architecture in `_praxis-output/architecture/architecture.md`
3. Dependency injection flows downward — wire at the entry layer
4. Never commit secrets — `.env` and API keys in `.gitignore`
5. Max 500 lines of generated code per invocation
6. Commit after each completed layer

## Standards

| Document | Path | Required By |
|----------|------|-------------|
| Dev Guidelines | `_praxis/guidelines/dev-guidelines.md` | Build phases |
| Backend Architecture | `_praxis/guidelines/backend-architecture.md` | Architect, Build, Review |
| Frontend Architecture | `_praxis/guidelines/frontend-architecture.md` | Architect, Build, Review |
| LLM Security | `_praxis/guidelines/llm-security-guidelines.md` | Review phase |
| Web Security | `_praxis/guidelines/web-security-guidelines.md` | Review phase |
| Agentic Security | `_praxis/guidelines/agentic-security-guidelines.md` | Review phase |
| NIST AI RMF | `_praxis/guidelines/nist-ai-rmf-guidelines.md` | Review phase |
| DORA AI | `_praxis/guidelines/dora-ai-guidelines.md` | Review phase |
| Knowledge Base (Router) | `_praxis/guidelines/knowledge-base.md` | Architect, Build, Review |
| Principles | `_praxis/guidelines/principles.md` | Build, Review (JIT via knowledge-base) |
| Backend Architecture Styles | `_praxis/guidelines/architecture-styles-backend.md` | Architect (JIT via knowledge-base) |
| Frontend Architecture Styles | `_praxis/guidelines/architecture-styles-frontend.md` | Architect (JIT via knowledge-base) |
| Design Patterns | `_praxis/guidelines/design-patterns.md` | Architect, Build, Review (JIT via knowledge-base) |
| Integration Patterns | `_praxis/guidelines/integration-patterns.md` | Architect (JIT via knowledge-base) |
| Agentic Architecture | `_praxis/guidelines/agentic-architecture.md` | Architect (JIT — AI/agent systems only) |
| Refactoring | `_praxis/guidelines/refactoring-guidelines.md` | Build, Review (JIT — smell detection) |
| Observability | `_praxis/guidelines/observability-guidelines.md` | Architect, Build, Review (JIT — telemetry) |
| QA Guidelines | `_praxis/guidelines/qa-guidelines.md` | Test phases |
| Definition of Done | `_praxis/governance/definition-of-done.md` | Review phase (Level 2+) |
| Definition of Ready | `_praxis/governance/definition-of-ready.md` | Validate phase (Level 2+) |
| DoR Level 0-1 | `_praxis/governance/definition-of-ready-L0-L1.md` | `/build:quick`, `/build:spec` |
| DoD Level 0-1 | `_praxis/governance/definition-of-done-L0-L1.md` | `/build:quick`, `/build:spec` |

## Command Quick Reference

| Phase | Commands |
|-------|---------|
| Project | `/project:setup`, `/project:verify`, `/task:classify` |
| Discover | `/discover:brainstorm`, `/discover:research`, `/discover:domain` |
| Plan | `/plan:brief`, `/plan:prd`, `/plan:prfaq` |
| Validate | `/validate:requirements` |
| Architect | `/architect:design`, `/architect:readiness` |
| Design | `/design:ux` |
| Stories | `/stories:breakdown`, `/stories:sprint` |
| Build | `/build:story {id}`, `/build:review {files}`, `/build:quick {desc}`, `/build:spec {desc}` |
| Test | `/test:strategy`, `/test:generate`, `/test:gherkin`, `/test:performance` |
| Review | `/review:security`, `/review:accessibility`, `/review:docs`, `/review:observability` |
| Refactor | `/refactor:analyze`, `/refactor:plan` |
| Retro | `/retro:run`, `/retro:course-correct` |
| **SPDD (canvas sync)** | `/spdd:prompt-update {story-id}` (SYNC-1), `/spdd:sync {story-id}` (SYNC-2) |
| Meta | `/status`, `/praxis:next`, `/help`, `/builder:create-agent` |

## Batch Limits

- Max 500 lines of generated code per invocation
- Commit after each completed layer
- Flag changesets > 250 lines for splitting
- A single story covers ≤ 3 endpoints OR ≤ 5 UI components

## Quality Gates — Build & Test Phases

### Gate 7 (Build)

Before code leaves the Build phase, the developer agent MUST verify:

**Backend (10 checks):** compiles, formatter, type checker, CC ≤10, ≤500 lines, architecture followed (no `CANVAS_DRIFT_REFACTOR`), input validation, no secrets, every §O Operation implemented, no §Safeguards violated, **full project test suite passes**.

**Frontend (12 checks):** all backend checks + semantic HTML + loading/error states handled.

> **"Full project test suite passes"** means every test in the project — not just tests for the changed scope. This is a **blocking** gate: if any test fails, the code does not proceed.
>
> **Gate 7 also blocks in-place patches when canvas drift is detected.** Failing tests for cases not in canvas §Safeguards emit `EDGE_CASE_MISSING_FROM_SAFEGUARDS`; the State Engine routes to `/spdd:prompt-update` (Rule SYNC-1). The developer never patches the code to handle a missing edge case.

### Gate 8 (Test)

After test generation, the Test Engineer agent verifies:
- Full project test suite passes (existing + new)
- Line coverage ≥80% (L2+), ≥70% (L0-L1)
- Branch coverage ≥70% (L2+)
- Acceptance criteria covered

### Baseline Requirement

Before any implementation begins, run the **full project test suite** to establish a green baseline. If any test fails before your change: **STOP** — do not proceed until the baseline is green.

## Green by Design

Efficiency is enforced as a quality dimension, not an afterthought. The `green_enforcement` setting in `_praxis/config.yaml` controls severity:

- `enforce` — efficiency findings are **High severity (blocking)** — for greenfield / early projects
- `advise` — efficiency findings are **Medium severity (advisory)** — for mature / brownfield projects

This affects both the Code Reviewer (Efficiency & Resource dimension) and the Architect Readiness Check (Resource Efficiency score).

## Refactoring

Code smell detection follows the Refactoring Guru methodology. The `refactoring_mode` setting in `_praxis/config.yaml` controls severity:

- `advise` — refactoring findings are **Medium severity (advisory)** — default, user-driven
- `enforce` — refactoring findings are **High severity (blocking)** — for strict code-health policies

Use `/refactor:analyze {scope}` to detect smells and `/refactor:plan {scope}` to generate a refactoring plan.

## Observability

Three-pillar telemetry (metrics, logs, traces) is evaluated across backend, frontend, and agentic systems. The `observability_enforcement` setting in `_praxis/config.yaml` controls severity:

- `enforce` — observability findings are **High severity (blocking)** — for projects with existing telemetry
- `advise` — observability findings are **Medium severity (advisory)** — default for brownfield projects
- `off` — skip observability checks entirely — for prototypes and spikes

Use `/review:observability {scope}` to evaluate telemetry coverage across all three pillars.

## Orchestration as Code

Routing is owned by the **State Engine**, defined in `_praxis/governance/orchestration-rules.md`. No agent decides what comes next — the engine matches `(current.phase, gate verdict, project.level)` to a single row in §2 Phase Transition Table and emits the next command. Reason codes (§3) are stable strings used by `gate-verdict.{sh,ps1}`. SYNC routing (§4) handles canvas/code synchronization automatically.

## Structured-Prompt Driven Development (SPDD)

Stories produce a **REASONS Canvas** (R/E/A/S/O/N/Safeguards) — the binding implementation specification. Tier-mode renders:
- **L0/L1**: slim canvas embedded in `.gemini/specs/SPEC-{NNN}.md` (story-lite.md template)
- **L2**: full canvas embedded in `STORY-{NNN}.md` (story.md template)
- **L3/L4**: standalone canvas at `_praxis-output/stories/epics/{epic}/canvases/STORY-{NNN}-canvas.md` (reasons-canvas.md template); the story file is a thin wrapper

The L3/L4 split honors the SPDD principle of "prompts as version-controlled artifacts that travel with code" — at scale, canvas updates produce isolated git diffs.

**Sync-not-Handoff** (Rule SYNC-1): Logic gaps route to `/spdd:prompt-update` (canvas update + re-approval + regenerate code). **In-place edge-case patches are forbidden.**

**Sync-back** (Rule SYNC-2): Refactors mirror to canvas §S only via `/spdd:sync` (no behavioral changes). Refactor PRs without paired canvas update fail Gate 7.

## Canvas Audit & Churn Metrics

Canvas events (created / updated / synced) are tracked as first-class audit entries in `_praxis-output/audit/session-{date}.yaml`. The Process Analyst (Phase 10 owner) computes per-story and per-sprint canvas-churn metrics — see `_praxis-output/retro/canvas-churn-{N}.md`. High-churn stories indicate abstraction debt; the report's "Patterns to Surface" section feeds the next sprint's `/stories:breakdown` as JIT context (closed-loop iterative review).

## Templates

| Template | Tier | Used by |
|---|---|---|
| `_praxis/templates/story-lite.md` | L0 / L1 | `/build:quick`, `/build:spec` (slim REASONS embedded) |
| `_praxis/templates/story.md` | L2 / L3 / L4 | `/stories:breakdown` (mode-aware: embedded at L2, wrapper at L3/L4) |
| `_praxis/templates/reasons-canvas.md` | L3 / L4 | `/stories:breakdown` (standalone canvas, linked from story wrapper) |
