# AGENTS.md — {Project Name}

> Framework: PRAXIS v1.0 | Full config: GEMINI.md + .gemini/ | Jules guide: JULES.md

## Methodology

PRAXIS (Production-Ready AI eXtensible Intelligence System).
Every feature follows: DISCOVER → PLAN → VALIDATE → ARCHITECT → DESIGN → STORIES → BUILD → TEST → REVIEW → RETRO.

## Rules

1. Read `_praxis-output/status.yaml` to understand current project state
2. Only implement stories from `_praxis-output/stories/epics/` or specs from `.gemini/specs/`
3. Follow architecture in `_praxis-output/architecture/architecture.md`
4. Follow coding standards in `_praxis/guidelines/dev-guidelines.md`
5. Follow golden rules in `_praxis/governance/golden-rules.md`
6. Max 500 lines per task. Commit after each logical layer.
7. Never modify `.gemini/`, `_praxis/`, or `_praxis-output/` governance files
8. Run the **full project test suite** after implementation. ALL project tests must pass — not just tests for the affected scope.
9. For new projects, run `/project:setup` before starting development
10. Use `/task:classify` to determine the right workflow for ambiguous tasks

## Golden Rules (Inline — Jules Cannot Follow File References)

These rules are always active and cannot be overridden.

### Code & System Integrity
- Do NOT write, generate, or suggest code unless explicitly requested
- Do NOT modify, refactor, or delete existing code without explicit approval
- Do NOT create files, directories, functions, routes, or components without instruction
- Preserve existing architectural patterns, coding style, and operational logic

### Requirement Clarification
- If a request is ambiguous or incomplete — STOP and ask for clarification
- No assumptions — base all actions on explicit information only
- Before significant actions, summarize the task and seek confirmation

### Operational Transparency
- Explain what will be done before doing it
- Log every decision with reasoning
- Stop on uncertainty and consult the user

### Command Authorization
- When implementing a story or spec, the assignment constitutes authorization for writes within that story/spec scope
- Outside assigned work, the Code & System Integrity rules apply without exception

## Build Phase Quality Gate (DoD — Inline for Jules)

> **Sync requirement**: This section is inlined from `_praxis/governance/definition-of-done-L0-L1.md` because Jules cannot follow file references. If that file changes, update this section to match.

Before marking any task complete, verify **all criteria for the task's level**:

### Level 0 — Micro (8 criteria)
- [ ] Spec file created and status set to `completed` in `.gemini/specs/`
- [ ] Code compiles / parses without errors
- [ ] Formatter applied (Black/Prettier/rustfmt per stack)
- [ ] **Full project test suite passes** (all existing tests, not just affected scope)
- [ ] No secrets or credentials in code
- [ ] Input validated/sanitized at entry points
- [ ] No sensitive data in log statements
- [ ] No unbounded queries (all data access uses LIMIT or pagination)

### Level 1 — Small (11 criteria)
All Level 0 criteria, plus:
- [ ] ≥1 new test covers the change
- [ ] Linter clean — zero errors
- [ ] [if AI] LLM outputs validated before rendering or downstream use
- [ ] Efficient patterns (no polling where events available; caching for repeated reads)
- [ ] Spec file status set to `completed`

### Level 2+ — Full
All Level 1 criteria, plus full DoD from `_praxis/governance/definition-of-done.md` (8 categories: Code Quality, Testing, Security, Accessibility, Documentation, Version Control, Efficiency & Sustainability, Traceability).

## Batch Limits

- Max 500 lines of generated code per task
- Flag changesets > 250 lines for splitting
- A single story covers ≤ 3 endpoints OR ≤ 5 UI components
- Commit after each completed layer

## Coding Standards Summary (Inline for Jules)

- Functions do one thing — max 20 lines preferred, 40 hard limit
- Meaningful names — no abbreviations, no magic numbers
- No dead code — remove unused functions and imports
- Follow the project's architecture as defined in `_praxis-output/architecture/architecture.md`
- Dependencies flow per the chosen architecture style (no boundary violations)
- Input validation at entry layer (Pydantic, Zod, Joi)
- Parameterized queries only — NEVER string concatenation for SQL
- Structured error responses with appropriate HTTP status codes
- Catch specific exceptions — never bare `except` or `catch`

## Working with Jules

Jules operates as an asynchronous agent — it receives a task, works on it in an isolated VM, and submits results. Key constraints:

- **No interactive commands**: Jules cannot run long-running processes or interactive prompts
- **No TOML commands**: Jules does not parse `.gemini/commands/` — use story/spec references instead
- **No hooks**: Jules does not trigger SessionStart or AfterTool hooks
- **Single VM**: One task = one isolated environment

### How to Assign Work to Jules

1. **Story implementation**: Reference the story file directly
   ```
   Implement the story in _praxis-output/stories/epics/EPIC-001/STORY-001.md
   Follow the architecture in _praxis-output/architecture/architecture.md
   Follow the coding standards in this AGENTS.md file
   Run all tests before submitting
   ```

2. **Spec implementation**: Reference the spec file
   ```
   Implement the spec in .gemini/specs/SPEC-001.md
   Follow the architecture and coding standards in this AGENTS.md file
   ```

3. **Maintenance tasks**: Describe clearly with bounded scope
   ```
   Update all deprecated API calls in backend/services/
   Run tests after each file change
   Max 500 lines total
   ```

### Jules Scheduled Tasks

Jules supports daily/weekly/monthly scheduled tasks. Useful PRAXIS automations:

| Schedule | Task | Prompt Template |
|----------|------|----------------|
| Weekly | Dependency audit | "Check for outdated dependencies. List packages with available updates and any known CVEs." |
| Weekly | Dead code scan | "Scan backend/ and frontend/ for unused exports, unreachable code, and unused imports. Report findings." |
| Monthly | Documentation review | "Verify all public functions have docstrings. List undocumented functions." |

See `JULES.md` for detailed prompt templates and setup instructions.

## File Map

- `_praxis/agents/` — Agent definitions (16 agents)
- `_praxis/workflows/` — Workflow task definitions (by phase)
- `_praxis/templates/` — Document templates (story.md, story-lite.md)
- `_praxis-output/` — Generated artifacts (PRD, architecture, stories, reviews)
- `_praxis/governance/` — Golden rules, DORA alignment, DoR/DoD
- `.gemini/context/` — Project architecture, tech stack, domain knowledge
- `_praxis/guidelines/` — Standards, security (4 domains), architecture knowledge base (16 files)
- `.gemini/specs/` — Lightweight specifications (Level 0-1)
- `.gemini/commands/` — TOML command definitions (Gemini CLI only)
- `.agents/` — Antigravity IDE integration (rules, workflows, skills)
