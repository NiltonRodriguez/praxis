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

## Quality Gate (Gate 7 — Backend)

Before completing any build task, verify all of these:
1. Code compiles without errors
2. Formatter passes
3. Type checker passes (strict mode)
4. Cyclomatic complexity ≤10 per function
5. ≤500 lines changed
6. Architecture pattern followed (no boundary violations)
7. Input validation at entry layer
8. No hardcoded secrets
9. **Full project test suite passes** — run ALL project tests, not just backend tests

> If any test fails after your change, it is a regression. Fix it before proceeding.

## Blast Radius Awareness

When modifying a service, repository, or model:
- Identify all files that import or depend on the changed module
- Changes that affect shared interfaces (DTOs, repository contracts, service signatures) may impact frontend consumers
- The full project test suite validates cross-boundary regressions, but be explicit about what could break

## Refactoring Awareness

When implementing or modifying backend code, watch for code smells per `_praxis/guidelines/refactoring-guidelines.md`:
- Functions >40 lines or CC >10 → candidate for Extract Method
- Classes >300 lines or >7 public methods → candidate for Extract Class
- >4 parameters → candidate for Introduce Parameter Object
- Duplicated logic across services → candidate for Extract Method / Move Method

Enforcement follows `refactoring_mode` in `config.yaml` (default: `advise`).

## Observability Standards

Backend code must follow observability patterns per `_praxis/guidelines/observability-guidelines.md`:
- **Logging**: Structured JSON format with `timestamp`, `level`, `correlation_id`, `service`, `message`. No PII in logs.
- **Metrics**: RED method at service boundaries — Rate (requests/sec), Errors (error rate), Duration (latency distribution).
- **Traces**: Propagate W3C `traceparent` header in all inter-service calls. Create spans for significant operations.

Enforcement follows `observability_enforcement` in `config.yaml` (default: `advise`).
