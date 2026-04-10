# Frontend Context

> This file is auto-loaded by Gemini when working inside the `frontend/` directory.
> It provides layer-specific rules for frontend development.

## Architecture

Follow the project's frontend architecture as defined in `_praxis-output/architecture/architecture.md`.

The architecture document defines the component structure, boundary rules, and rendering strategy for this project.

## Rules

- Components must be single-responsibility: either logic (container) or presentation
- No direct API calls from components — use Services via Hooks
- State follows a single source of truth — no parallel state stores
- CSS Modules or scoped styling — no global CSS leaks
- All interactive elements must be keyboard-accessible
- WCAG 2.2 AA compliance is the minimum accessibility target
- Forms must have proper labels, error states, and validation feedback

## Batch Limits

- Maximum **500 lines** of generated code per response
- If implementation exceeds the limit, split by layer and continue in the next turn

## Commit Convention

```
feat(frontend): short description
fix(frontend): short description
```

## Quality Gate (Gate 7 — Frontend)

Before completing any build task, verify all of these:
1. Code compiles without errors
2. Formatter passes
3. Type checker passes (strict mode)
4. Cyclomatic complexity ≤10 per function
5. ≤500 lines changed
6. Architecture pattern followed (no boundary violations)
7. Input validation at entry layer
8. No hardcoded secrets
9. Semantic HTML used (proper heading hierarchy, landmarks, form labels)
10. Loading and error states handled for all async operations
11. **Full project test suite passes** — run ALL project tests, not just frontend tests

> If any test fails after your change, it is a regression. Fix it before proceeding.
