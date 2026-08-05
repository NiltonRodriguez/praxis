# PRAXIS Core Rules

> Activation: Always On
> These rules govern all AI behavior in this project.

## Methodology

This project uses PRAXIS — from *prâxis* (πρᾶξις), action informed by reflection. Not an acronym.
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

### V. State Engine Owns Routing

PRAXIS routing is owned by the **State Engine**, not by any agent persona. The deterministic rulebook is at `_praxis/governance/orchestration-rules.md`. No agent decides "what phase comes next" via LLM judgment.

- `/status` and `/praxis-next` apply the §2 transition table by table lookup, not by inference.
- Sync-not-Handoff (Rule SYNC-1) is binding: when Gate 7/8 fails with a SYNC-class reason, the agent does NOT patch source code — it routes back to `/spdd:prompt-update`.
- No new agent named `orchestrator`, `coordinator`, or `router` may be introduced. Custom routing extends `orchestration-rules.md`.

### VI. REASONS Canvas Is the Spec

For every story (L0+), the **REASONS Canvas** (R/E/A/S/O/N/Safeguards) is the binding implementation specification.

- The canvas is HITL-approved at Gate 6. Approval is binding — code generation runs autonomously within the canvas's bounds.
- Behavioral changes (logic, edge cases, Safeguards) require canvas updates via SYNC-1 (`/spdd:prompt-update`) and re-approval.
- Refactors require sync-back via SYNC-2 (`/spdd:sync`).
- Tests are derived strictly from §R AC, §O Operations, and §Safeguards edge cases — improvising tests for cases not in the canvas is forbidden.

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

- `_praxis/agents/` — Agent definitions (16 agents — no Orchestrator; Process Analyst owns Phase 10)
- `_praxis/workflows/` — Workflow definitions (by phase)
- `_praxis/templates/` — Document templates (story.md, story-lite.md, **reasons-canvas.md**)
- `_praxis-output/` — Generated artifacts (PRD, architecture, stories, canvases, reviews, retro)
- `_praxis/governance/` — Golden rules, DORA alignment, DoR/DoD, **orchestration-rules.md** (State Engine rulebook)
- `_praxis/guidelines/` — Standards, security (4 domains), architecture knowledge base
- `.gemini/context/` — Project architecture, tech stack, domain knowledge
- `.gemini/specs/` — Lightweight specifications (Level 0-1) with slim REASONS embedded
- `.gemini/scripts/` — Hook scripts: gate-verdict.{sh,ps1}, sync-check.{sh,ps1}, audit-canvas.{sh,ps1}
- `_praxis-output/audit/` — Session audit + canvas_events: blocks (SPDD telemetry)
- `_praxis-output/stories/epics/{epic}/canvases/` — L3/L4 standalone canvases (one per story)
- `_praxis-output/retro/canvas-churn-{N}.md` — Process Analyst's abstraction-quality reports
