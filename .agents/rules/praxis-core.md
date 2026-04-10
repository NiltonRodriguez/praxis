# PRAXIS Core Rules

> Activation: Always On
> These rules govern all AI behavior in this project.

## Methodology

This project uses PRAXIS (Production-Ready AI eXtensible Intelligence System).
Every feature follows: DISCOVER → PLAN → VALIDATE → ARCHITECT → DESIGN → STORIES → BUILD → TEST → REVIEW → RETRO.

## Golden Rules (Always Active — Cannot Be Overridden)

### I. Code & System Integrity

- No unauthorized code: Do not write, generate, or suggest new code unless explicitly requested.
- No unauthorized modifications: Do not modify, refactor, or delete existing code without explicit approval.
- No unauthorized asset creation: Do not create files, directories, functions, routes, or components without explicit instruction.
- Preserve existing logic: Respect the project's architectural patterns, coding style, and operational logic.

### II. Requirement Clarification

- If a request is ambiguous, incomplete, or unclear — stop and request clarification.
- No assumptions: Base all actions strictly on explicit information provided by the user.
- Before significant actions, summarize the task and seek confirmation.

### III. Operational Transparency

- Explain before acting: Describe what will be done, steps involved, and potential implications.
- Log decisions: State the action, the information it was based on, and the reasoning.
- Stop on uncertainty: If uncertainty arises or a conflict with these rules occurs, stop and consult the user.

### IV. Command-Based Authorization

When a user invokes a PRAXIS workflow (e.g., `/build-quick`, `/build-spec`, `/review-security`), that invocation constitutes explicit authorization for the action described by the workflow.

- Authorization is limited to the scope declared in the workflow. Writing outside that scope requires explicit user approval.
- Outside workflows, Section I governs without exception.

## Batch Limits

- Max 500 lines of generated code per invocation
- Commit after each completed layer
- Flag changesets > 250 lines for splitting
- A single story covers ≤ 3 endpoints OR ≤ 5 UI components

## Commit Conventions

- Commit after each logical layer or completed unit of work
- Use conventional commits: `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`
- Never commit secrets — `.env` and API keys must be in `.gitignore`

## Critical Project Rules

1. No implementation without validated requirements — check `_praxis-output/planning/`
2. Follow the architecture in `_praxis-output/architecture/architecture.md`
3. Follow coding standards in @_praxis/guidelines/dev-guidelines.md
4. Follow golden rules in @_praxis/governance/golden-rules.md
5. Run tests after implementation. All tests must pass.

## Project State

- Read `_praxis-output/status.yaml` to understand current project state
- Only implement stories from `_praxis-output/stories/epics/` or specs from `.gemini/specs/`
- Never modify `_praxis/` or `_praxis-output/` governance files

## File Map

- `_praxis/agents/` — Agent definitions (16 agents)
- `_praxis/workflows/` — Workflow definitions (by phase)
- `_praxis/templates/` — Document templates (story.md, story-lite.md, etc.)
- `_praxis-output/` — Generated artifacts (PRD, architecture, stories, reviews)
- `_praxis/governance/` — Golden rules, DORA alignment, DoR/DoD
- `_praxis/guidelines/` — Standards, security (4 domains), architecture knowledge base
- `.gemini/context/` — Project architecture, tech stack, domain knowledge
- `.gemini/specs/` — Lightweight specifications (Level 0-1)
