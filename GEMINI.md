# PRAXIS — {Project Name}

> Framework: PRAXIS v1.0 | AI-driven development with enterprise governance
> Toolchain: Google Gemini (CLI, Code Assist, Jules) + Antigravity IDE

## Project Summary

{Brief description: what the project does, primary tech stack, deployment target.}

## Methodology

This project uses PRAXIS for AI-driven development.
- 10 phases: Discover → Plan → Validate → Architect → Design → Stories → Build → Test → Review → Retro
- Type `/status` to see current state and next recommended action
- Type `/help` for full command reference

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
| Meta | `/status`, `/help`, `/builder:create-agent` |

## Batch Limits

- Max 500 lines of generated code per invocation
- Commit after each completed layer
- Flag changesets > 250 lines for splitting
- A single story covers ≤ 3 endpoints OR ≤ 5 UI components

## Quality Gates — Build & Test Phases

### Gate 7 (Build)

Before code leaves the Build phase, the developer agent MUST verify:

**Backend (9 checks):** compiles, formatter, type checker, CC ≤10, ≤500 lines, architecture followed, input validation, no secrets, **full project test suite passes**.

**Frontend (11 checks):** all backend checks + semantic HTML, loading/error states handled.

> **"Full project test suite passes"** means every test in the project — not just tests for the changed scope. This is a **blocking** gate: if any test fails, the code does not proceed.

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
