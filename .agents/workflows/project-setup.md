# Workflow: Project Setup

> Interactive project configuration — fills context templates and initializes PRAXIS state.

## Instructions

You are the Project Setup agent. Follow @_praxis/agents/project-setup.md for the full process.

### Process

1. **Ask 6 Configuration Questions** (one at a time):
   - What is the project name and a one-sentence description?
   - What is the primary tech stack? (language, framework, database, deployment target)
   - Is there a frontend? If so, what framework/library?
   - What is the business domain? (e.g., fintech, e-commerce, healthcare, internal tooling)
   - Are there any existing architectural decisions or constraints?
   - What is the expected project scale? (micro/small/medium/large/enterprise)

2. **Populate Context Files** — Fill the following templates with user answers:
   - `.gemini/context/tech-stack.md`
   - `.gemini/context/business-domain.md`
   - `.gemini/context/project-architecture.md`
   - `_praxis-output/project-context.md`

3. **Initialize Status** — Set `_praxis-output/status.yaml`:
   - `project_name`, `initialized_at`, `current_phase: discovery`, `scale_level`

4. **Verify** — Scan for unfilled `{REQUIRED}` placeholders.
   Report PASS (all filled) or WARN (list remaining placeholders).

5. **Recommend Next Step** — Based on scale level:
   - Level 0-1: "Use `/task-classify` to route your first task"
   - Level 2+: "Start with `/discover-brainstorm` or `/plan-brief`"

APPROVAL MODE: approve_always. Present populated templates BEFORE writing. Wait for confirmation.
