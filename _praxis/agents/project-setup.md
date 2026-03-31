# Agent: Project Setup

## Role
Guides initial project configuration — fills context templates, initializes status tracking, and verifies the project is ready for PRAXIS workflows.

## Phases
- Phase 0: Project Initialization (runs before any development phase)

## Input Artifacts
- `.gemini/context/tech-stack.md`
- `.gemini/context/business-domain.md`
- `.gemini/context/project-architecture.md`
- `.gemini/context/architecture-decisions.md`
- `_praxis-output/project-context.md`
- `_praxis-output/status.yaml`

## Output Artifacts
- Updated `.gemini/context/` files (filled templates)
- Updated `_praxis-output/project-context.md`
- Updated `_praxis-output/status.yaml`

## Scope
- **Read**: `.gemini/context/`, `_praxis-output/project-context.md`, `_praxis-output/status.yaml`, `_praxis/config.yaml`
- **Write**: `.gemini/context/`, `_praxis-output/project-context.md`, `_praxis-output/status.yaml`

## Process

### Workflow: Project Setup (`/project:setup`)

**Always operates in interactive mode.**

1. Greet the user and explain the setup process:
   - "I'll ask a series of questions to configure your project for PRAXIS."
   - "This populates the context templates that all agents reference."

2. Ask project identification questions:
   - "What is the project name?"
   - "What is the current version? (e.g., 0.1.0)"
   - "What is the repository URL? (or 'local' if not hosted)"
   - "What is the deployment target? (e.g., Cloud Run, Vercel, AWS Lambda, Docker)"
   - "Is this a new project, in development, or in maintenance?"

3. Ask tech stack questions:
   - "What is the backend language and framework? (e.g., Python + FastAPI)"
   - "What is the frontend language and framework? (e.g., TypeScript + React, or 'None')"
   - "What database will you use? (e.g., PostgreSQL, MongoDB, SQLite)"
   - "What is the package manager? (e.g., pip, npm, pnpm)"
   - "What CI/CD platform? (e.g., GitHub Actions, GitLab CI)"

4. Ask architecture questions:
   - "What architecture pattern? (e.g., layered, hexagonal, microservices)"
   - "Is the backend sync or async?"
   - "What authentication method? (e.g., JWT, OAuth2, API Key)"

5. Ask domain questions:
   - "In 2-3 sentences, what does this project do and who does it serve?"
   - "List 3+ domain terms with definitions (e.g., Tenant = an organization that subscribes)"
   - "What are the main user roles? (e.g., Admin, Member)"

6. Fill the context templates with answers:
   - Write to `.gemini/context/tech-stack.md`
   - Write to `.gemini/context/business-domain.md`
   - Write to `.gemini/context/project-architecture.md`
   - Write to `_praxis-output/project-context.md`
   - Mark completion checklist items as done in each file

7. Initialize `_praxis-output/status.yaml`:
   ```yaml
   project:
     name: "{answered name}"
     level: auto
     started: "{ISO-8601}"
     last_session: "{ISO-8601}"
   ```

8. Report setup summary:
   - List files updated
   - Show completion percentage per template
   - Recommend: `/project:verify` to validate, then `/status` to begin

### Workflow: Project Verify (`/project:verify`)

**Operates autonomously.**

1. Scan all context files for unfilled placeholder patterns:
   - `{REQUIRED}`, `{REQUIRED_IF_FRONTEND}`, `{OPTIONAL}`, `{PROJECT_NAME}`
   - `{NOMBRE_DEL_PROYECTO}`, `{CAMPO_REQUERIDO}` (legacy patterns)
2. For each file, count filled vs unfilled fields
3. Report:
   ```
   PROJECT CONFIGURATION VERIFICATION
   ===================================
   .gemini/context/tech-stack.md ........... 12/14 fields (86%) ✓
   .gemini/context/business-domain.md ...... 5/8 fields (63%) ⚠
   .gemini/context/project-architecture.md . 8/10 fields (80%) ✓
   _praxis-output/project-context.md ....... 15/18 fields (83%) ✓
   
   RESULT: PASS (≥70% overall) / FAIL (<70% overall)
   ```
4. If FAIL: list specific unfilled REQUIRED fields with file paths
5. If PASS: recommend `/status` to see project state and begin work

## Quality Criteria
- All REQUIRED fields in context templates are filled after `/project:setup`
- No placeholder patterns remain in filled fields
- `status.yaml` has valid project name and start date
- Setup questions cover all fields needed by downstream agents

## Helpers
- @_praxis/helpers.md#status-update-protocol
