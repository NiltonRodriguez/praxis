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
| Review | `/review:security`, `/review:accessibility`, `/review:docs` |
| Retro | `/retro:run`, `/retro:course-correct` |
| Meta | `/status`, `/help`, `/builder:create-agent` |

## Batch Limits

- Max 500 lines of generated code per invocation
- Commit after each completed layer
- Flag changesets > 250 lines for splitting
- A single story covers ≤ 3 endpoints OR ≤ 5 UI components
