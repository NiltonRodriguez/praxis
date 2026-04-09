# Backend Context

> This file is auto-loaded by Gemini when working inside the `backend/` directory.
> It provides layer-specific rules for backend development.

## Architecture

Follow the project's architecture as defined in `_praxis-output/architecture/architecture.md`.

The architecture document defines the component structure, boundary rules, and dependency direction for this project.

## Rules

- Never bypass architectural boundaries (e.g., entry point calling data access directly)
- Dependencies flow per the chosen architecture style (layered: downward, hexagonal/clean: inward)
- Business logic belongs in the service/use-case layer — not in entry points or data access
- Data access logic belongs in the repository/adapter layer — not in business logic
- All I/O follows the project concurrency model (see `_praxis-output/project-context.md`)
- Input validation happens at the entry layer (router/controller/adapter)
- Business validation happens at the service/use-case layer
- Error responses use a consistent format across all endpoints

## Batch Limits

- Maximum **500 lines** of generated code per response
- If implementation exceeds the limit, split by layer and continue in the next turn

## Commit Convention

```
feat(backend): short description
fix(backend): short description
```
