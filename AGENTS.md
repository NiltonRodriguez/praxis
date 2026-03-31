# AGENTS.md — {Project Name}

> Framework: PRAXIS v1.0 | Full config: GEMINI.md + .gemini/

## Methodology

PRAXIS (Production-Ready AI eXtensible Intelligence System).
Every feature follows: DISCOVER → PLAN → VALIDATE → ARCHITECT → DESIGN → STORIES → BUILD → TEST → REVIEW → RETRO.

## Rules

1. Read `_praxis-output/status.yaml` to understand current project state
2. Only implement stories from `_praxis-output/stories/epics/` or specs from `.gemini/specs/`
3. Follow architecture in `_praxis-output/architecture/architecture.md`
4. Follow coding standards in `.gemini/guidelines/dev-guidelines.md`
5. Follow golden rules in `.gemini/governance/golden-rules.md`
6. Max 500 lines per task. Commit after each logical layer.
7. Never modify `.gemini/`, `_praxis/`, or `_praxis-output/` governance files
8. Run tests after implementation. All tests must pass.
9. For new projects, run `/project:setup` before starting development
10. Use `/task:classify` to determine the right workflow for ambiguous tasks

## File Map

- `_praxis/agents/` — Agent definitions (15 agents)
- `_praxis/workflows/` — Workflow task definitions (by phase)
- `_praxis/templates/` — Document templates
- `_praxis-output/` — Generated artifacts (PRD, architecture, stories, reviews)
- `.gemini/governance/` — Golden rules, DORA alignment, DoR/DoD
- `.gemini/context/` — Project architecture, tech stack, domain knowledge
- `.gemini/guidelines/` — Development, QA, and documentation standards
- `.gemini/specs/` — Lightweight specifications (Level 0-1)
- `.gemini/commands/` — TOML command definitions (by phase)
