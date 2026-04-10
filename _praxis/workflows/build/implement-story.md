# Workflow: Implement Story

**Phase**: Build (Phase 7)
**Agent**: Backend Developer / Frontend Developer
**Command**: `/build:story {story-id}`

## Purpose
Implement a specific story by generating production code layer by layer, following the project architecture and development guidelines.

## Input
- `_praxis-output/stories/epics/**/{story-id}.md`
- `_praxis-output/architecture/architecture.md`
- `_praxis-output/project-context.md`
- JIT context: `backend/GEMINI.md` or `frontend/GEMINI.md`

## Output
- Source code files in project directories

## Steps

### 0. Run Full Test Suite Baseline

Before making any changes, run the full project test suite:
- All tests must pass **before** coding begins
- If any tests fail before your change: STOP. Report pre-existing failures. Do NOT proceed — you cannot build on broken ground.
- Record baseline: `{total_tests} tests, {pass_count} passing`

### 1. Read Story
- Read the story file for requirements and acceptance criteria
- Identify if this is a backend story, frontend story, or full-stack story

### 2. Read Architecture
- Identify the components affected by this story
- Understand the project's architecture to follow (from `_praxis-output/architecture/architecture.md`)
- Note any patterns or conventions specific to the affected area

### 3. Select Agent
- Backend story → Backend Developer agent process
- Frontend story → Frontend Developer agent process
- Full-stack → Backend first, then Frontend

### 4. Implement Component by Component

Follow the project's architecture as defined in `_praxis-output/architecture/architecture.md`. Start from the innermost/core components and work outward.

**Common implementation orders by architecture style**:

**Layered** (default for simple projects):
```
Layer 1: Model/Entity        → Data structure
Layer 2: Repository/DAO      → Data access
Layer 3: Service             → Business logic
Layer 4: Router/Controller   → API endpoint + validation
```

**Hexagonal / Clean Architecture**:
```
Layer 1: Domain Model        → Entities, Value Objects, Aggregates
Layer 2: Ports (interfaces)  → Input/output contracts
Layer 3: Use Cases           → Application logic
Layer 4: Adapters            → REST controllers, DB repositories, external services
```

**Frontend** (adapt to project’s frontend architecture):
```
Layer 1: Service             → API communication
Layer 2: Hook                → State + side effects
Layer 3: Component           → UI elements
Layer 4: Page/Container      → Composition + routing
Layer 5: Styles              → CSS
```

### 5. Per-Layer Checklist
For each layer:
- [ ] Code follows dev guidelines
- [ ] Single responsibility maintained
- [ ] Input validation at entry layer (backend: router; frontend: form)
- [ ] Error handling with structured responses
- [ ] No hardcoded secrets or configuration
- [ ] Recommend commit: `feat({layer}): {story-id} — {description}`

### 6. Batch Limit Check
- Count generated lines
- If > 500 lines: STOP and inform the user
- If > 250 lines: FLAG for potential splitting
- Recommend completing the story in multiple invocations if needed

### 7. Gate 7 Mini-Check
- Code compiles/passes lint: YES/NO
- Formatter passes (no style violations): YES/NO
- Type checker passes (strict mode): YES/NO
- Cyclomatic complexity ≤10 per function: YES/NO
- ≤500 lines changed: YES/NO
- Architecture pattern followed: YES/NO
- Input validation at entry layer: YES/NO
- No hardcoded secrets: YES/NO
- **Full project test suite passes: YES/NO** ← BLOCKING

> **Full test suite**: Run ALL project tests (not just affected scope). Compare against Step 0 baseline. Every test that passed before must still pass. Any newly-failing test is a regression that must be fixed before proceeding.

### 8. Recommend Next Step
- `/test:generate {scope}` — to generate tests for the implementation
- `/build:review {files}` — to run code review
- `/build:story {next-story-id}` — if the current story is complete
