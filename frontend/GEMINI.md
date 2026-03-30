# Frontend Context

> This file is auto-loaded by Gemini when working inside the `frontend/` directory.
> It provides layer-specific rules for frontend development.

## Architecture Layers

1. **Service** — API calls, data transformation
2. **Hook** — State management, side effects, business logic bridge
3. **Component** — Reusable UI elements, presentation logic
4. **Page** — Route-level composition, layout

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
