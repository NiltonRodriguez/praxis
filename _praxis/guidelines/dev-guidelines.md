# Development Guidelines

> Standards for all code generation and modification.
> Referenced by: Backend Developer, Frontend Developer, Code Reviewer agents.
> Deep-dive references: @_praxis/guidelines/principles.md (SOLID, DRY, KISS expanded) | @_praxis/guidelines/knowledge-base.md (pattern router)

---

## General Principles

### Clean Code
- Functions do one thing — max 20 lines preferred, 40 lines hard limit
- Meaningful names — variables, functions, and classes describe their purpose
- No magic numbers — use named constants
- No dead code — remove unused functions, imports, and variables
- DRY — extract shared logic into reusable functions (but avoid premature abstraction)

### SOLID
- **Single Responsibility**: Each class/module has one reason to change
- **Open/Closed**: Open for extension, closed for modification
- **Liskov Substitution**: Subtypes must be substitutable for their base types
- **Interface Segregation**: No client should depend on methods it doesn't use
- **Dependency Inversion**: Depend on abstractions, not concretions

> For full analysis with examples, anti-patterns, and trade-offs see @_praxis/guidelines/principles.md §8.1

## Backend Standards

### Architecture Compliance
- Follow the project's architecture as defined in `_praxis-output/architecture/architecture.md`
- Dependencies flow inward/downward per the chosen architecture style (e.g., layered: down; hexagonal/clean: inward)
- No architectural boundary violations (e.g., infrastructure calling domain directly, router calling repository)
- Each component file lives in its designated directory per the architecture

### Input Validation
- Validate all input at the entry layer (router/controller)
- Use schema validation (e.g., Pydantic, Zod, Joi, class-validator)
- Return structured error responses with appropriate HTTP status codes
- Never trust client input — sanitize before processing

### Data Access
- Use parameterized queries — **never** string concatenation for SQL/NoSQL
- Use the project's ORM/query builder for all database operations
- Handle connection pooling per project configuration
- All database operations go through the repository layer

### Error Handling
- Use structured error responses with consistent format
- Catch specific exceptions — never bare `except` or `catch`
- Log errors with context (operation, input, stack trace)
- Return appropriate HTTP status codes (400 for client errors, 500 for server errors)

### Security
- Never hardcode secrets, URLs, or configuration values
- Use environment variables for all configuration
- All endpoints require authentication unless explicitly public
- Apply rate limiting to public endpoints
- Validate file uploads (size, type, content)

## Frontend Standards

### Component Design
- Components are small and focused — one responsibility per component
- Presentational components receive data via props
- Container/page components compose presentational components
- Extract reusable logic into custom hooks

### State Management
- Use the project's state management solution consistently
- Single source of truth — no parallel state stores
- Minimize global state — prefer local state when scope allows
- Async operations use the project's data-fetching pattern

### Styling
- Follow the project's CSS methodology (CSS Modules, Tailwind, styled-components, etc.)
- Use design tokens for colors, spacing, typography, and breakpoints
- Mobile-first responsive design
- Ensure accessible color contrast ratios (4.5:1 for text)

### Accessibility (WCAG 2.2 AA)
- Semantic HTML elements (`<button>`, `<nav>`, `<main>`, not `<div onclick>`)
- ARIA attributes where semantic HTML is insufficient
- Keyboard navigation for all interactive elements
- Focus management for modals and dynamic content
- Alt text for all meaningful images

---

## Documentation Standards

### Code Documentation

Every public function, class, and module must have a docstring.

**Python — Google-style docstrings**:
```python
def create_user(name: str, email: str) -> User:
    """Create a new user account.

    Args:
        name: Full name of the user.
        email: Email address (must be unique).

    Returns:
        The created User entity.

    Raises:
        DuplicateEmailError: If the email is already registered.
        ValidationError: If name or email is empty.
    """
```

**TypeScript/JavaScript — TSDoc/JSDoc**:
```typescript
/**
 * Create a new user account.
 *
 * @param name - Full name of the user.
 * @param email - Email address (must be unique).
 * @returns The created User entity.
 * @throws {DuplicateEmailError} If the email is already registered.
 * @throws {ValidationError} If name or email is empty.
 */
```

### Docstring Requirements
- **All public functions/methods**: Args, Returns, Raises/Throws
- **All classes**: Purpose, usage example if complex
- **All modules/files**: Top-level docstring describing purpose
- **Private/internal**: Optional, but recommended for complex logic
- No trivial docstrings — `"""Get user."""` on `get_user()` adds nothing

### API Documentation
- All REST endpoints must produce valid OpenAPI / Swagger documentation
- Endpoint descriptions must match the actual behavior
- Request/response schemas must be complete and accurate
- Error responses must be documented with codes and messages
- Authentication requirements must be documented per endpoint
- Use schema validation decorators that auto-generate docs (e.g., Pydantic → FastAPI, Zod → tRPC)

### Service Contracts
- Service interfaces must be documented with method signatures, parameters, return types, and exceptions
- Inter-service contracts must use typed DTOs (Data Transfer Objects)
- Contract changes require version increment and consumer notification

### README & Setup Documentation
- `README.md` must contain: project description, setup steps, environment variables, run commands
- Update README when setup steps change
- Document required environment variables in `.env.example`

## Commit Convention

```
{type}({scope}): {description}
```

- **Types**: `feat`, `fix`, `docs`, `test`, `refactor`, `chore`
- **Scope**: Layer or component modified (e.g., `model`, `service`, `router`, `component`)
- Commit after each completed layer
- Keep commits focused — one logical change per commit

---

## Pre-Commit Quality Gates

Every commit must pass automated quality checks. Configure pre-commit hooks for your tech stack.

### Required Checks

| Check | Purpose | Python Stack | JavaScript/TypeScript Stack |
|-------|---------|--------------|---------------------------|
| **Formatting** | Consistent code style | Black + isort | Prettier + ESLint `--fix` |
| **Linting** | Static analysis | Ruff (or Flake8) | ESLint |
| **Type Checking** | Type safety | MyPy (strict mode) | `tsc --noEmit` |
| **Complexity** | Maintainability | Radon (CC ≤ 10) | ESLint complexity rules (max 10) |
| **Coverage** | Test adequacy | pytest-cov (≥80% lines) | c8 / istanbul (≥80% lines) |

### Gate Behavior

- **Formatting**: Auto-fix on save and pre-commit — never block on style alone
- **Linting**: Block commit on errors; warnings are advisory but tracked
- **Type Checking**: Block commit on type errors (strict mode for new projects)
- **Complexity**: Block commit if cyclomatic complexity > 10 per function
- **Coverage**: Block merge (not commit) if coverage drops below threshold

### Configuration Files

Agents should generate these configuration files when setting up a project:

**Python stack**:
- `pyproject.toml` — Black, isort, Ruff, MyPy, pytest-cov settings
- `.pre-commit-config.yaml` — Pre-commit hook definitions

**JavaScript/TypeScript stack**:
- `.eslintrc.json` / `eslint.config.js` — ESLint + complexity rules
- `.prettierrc` — Prettier formatting rules
- `tsconfig.json` — TypeScript strict mode settings
- `.husky/pre-commit` — Husky hook definitions
- `.lintstagedrc` — Lint-staged for incremental checks

### Recommended Tool Versions

> Tools are tech-stack agnostic — use the latest stable version appropriate for your project. The table below lists recommended tools per ecosystem. Specific versions should be pinned in the project's dependency files.

| Ecosystem | Formatter | Linter | Type Checker | Complexity | Coverage |
|-----------|-----------|--------|-------------|------------|----------|
| Python | Black + isort | Ruff | MyPy | Radon | pytest-cov |
| JavaScript | Prettier | ESLint | — | ESLint complexity | c8 / istanbul |
| TypeScript | Prettier | ESLint | tsc | ESLint complexity | c8 / istanbul |
| Go | gofmt | golangci-lint | (built-in) | gocyclo | go test -cover |
| Rust | rustfmt | clippy | (built-in) | — | cargo-tarpaulin |
| Java | google-java-format | Checkstyle / SpotBugs | — | PMD | JaCoCo |
