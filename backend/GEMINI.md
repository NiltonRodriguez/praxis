# Backend Context

> This file is auto-loaded by Gemini when working inside the `backend/` directory.
> It provides layer-specific rules for backend development.

## Architecture Layers

1. **Router / Controller** — HTTP entry, validation, dependency injection
2. **Service** — Business logic, orchestration, no I/O
3. **Repository** — Data access, queries, transactions
4. **Model / Schema** — Data structures, validation schemas

## Rules

- Never bypass layers: Router → Service → Repository → Model
- Dependency injection flows downward: Router injects Service, Service injects Repository
- Services must not import Router or HTTP-specific objects
- Repositories must not contain business logic
- All I/O follows the project concurrency model (see `_praxis-output/project-context.md`)
- Input validation happens at the Router layer
- Business validation happens at the Service layer
- Error responses use a consistent format across all endpoints

## Batch Limits

- Maximum **500 lines** of generated code per response
- If implementation exceeds the limit, split by layer and continue in the next turn

## Commit Convention

```
feat(backend): short description
fix(backend): short description
```
