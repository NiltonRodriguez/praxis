# Definition of Done (DoD)

> A story or feature is "Done" when it meets ALL criteria below.
> Used by: Phase 9 (Review), `/review:security`, `/review:accessibility`

---

## Code Quality

- [ ] Code compiles without errors
- [ ] Formatter passes (Black+isort / Prettier — no style violations)
- [ ] Linter passes with zero errors (Ruff / ESLint)
- [ ] Type checker passes (MyPy / tsc — strict mode)
- [ ] Cyclomatic complexity ≤10 per function (Radon / ESLint)
- [ ] Architecture pattern followed — no boundary violations per architecture.md
- [ ] Input validation at entry layer (router/controller)
- [ ] Parameterized queries — no string concatenation for SQL/NoSQL
- [ ] No hardcoded secrets, URLs, or configuration values
- [ ] Error handling follows project conventions
- [ ] Code does not exceed batch limits (≤500 lines per story layer)

## Testing

- [ ] Unit tests written and passing
- [ ] Integration tests written and passing (where applicable)
- [ ] Test coverage ≥80% lines, ≥70% branches
- [ ] Edge cases and error paths covered
- [ ] Tests are independent — no shared mutable state
- [ ] Mock external dependencies — no real service calls in tests

## Security

- [ ] No Critical or High findings in security review
- [ ] OWASP Top 10 Web risks addressed
- [ ] No secrets in code or configuration files
- [ ] Authentication/authorization verified for all endpoints
- [ ] Input sanitization at all entry points
- [ ] *(If AI/LLM feature)* LLM outputs validated/sanitized before rendering or downstream use (LLM05)
- [ ] *(If AI/LLM feature)* System prompts not exposed in API responses, errors, or client code (LLM07)
- [ ] *(If AI/LLM feature)* Rate limiting and token budgets on LLM API calls (LLM10)
- [ ] *(If AI/LLM feature)* AI-generated content marked with confidence indicators or disclaimers (LLM09)

## Accessibility

- [ ] WCAG 2.2 AA compliance verified (for UI changes)
- [ ] Semantic HTML used
- [ ] ARIA attributes present where needed
- [ ] Keyboard navigation functional
- [ ] Color contrast ratios met (4.5:1 for text, 3:1 for UI)

## Documentation

- [ ] All public functions/classes have docstrings (Google-style / TSDoc)
- [ ] Docstrings include: Args, Returns, Raises/Throws
- [ ] API endpoints produce valid OpenAPI / Swagger documentation
- [ ] Request/response schemas are complete and accurate in API docs
- [ ] Error responses documented with codes and messages
- [ ] Service contracts documented with typed interfaces
- [ ] Architecture Decision Records created for significant decisions
- [ ] README updated if setup steps changed

## Version Control

- [ ] Commits follow conventional format: `{type}({scope}): {description}`
- [ ] Each logical layer committed separately
- [ ] No merge conflicts with target branch
- [ ] Checkpoint created at phase gate completion

## Efficiency & Sustainability

- [ ] No unbounded queries — all data access uses pagination or explicit limits
- [ ] Caching strategy defined for repeated reads (in-memory, CDN, or HTTP cache headers)
- [ ] No polling where event-driven alternatives exist (webhooks, SSE, pub/sub)
- [ ] No O(n²+) algorithms on user-scaled data without documented justification
- [ ] Async processing preferred where the caller does not need an immediate response
- [ ] No idle resource retention — connections, threads, and containers released when unused

## Refactoring

> Enforcement controlled by `refactoring_mode` in `config.yaml` (default: `advise`)

- [ ] No Long Methods (>40 lines or CC >10) without documented justification
- [ ] No Large Classes (>300 lines or >7 public methods) without documented justification
- [ ] No Duplicate Code (≥3 similar blocks) — extract shared logic
- [ ] No Dead Code — unused imports, functions, and variables removed

## Observability

> Enforcement controlled by `observability_enforcement` in `config.yaml` (default: `advise`)

- [ ] Structured logging (JSON format with `timestamp`, `level`, `correlation_id`)
- [ ] Log levels used correctly — ERROR for failures, WARN for degradation, INFO for state changes
- [ ] **No PII in log output** — no user emails, passwords, tokens, or personal data in logs (ALWAYS required)
- [ ] Correlation IDs propagated across distributed service calls
- [ ] *(If telemetry infrastructure exists)* Metrics instrumented at service boundaries (RED method)
- [ ] *(If telemetry infrastructure exists)* Trace context propagated via W3C traceparent

## Traceability

- [ ] Story links to source requirement (FR-NNN or NFR-NNN)
- [ ] All acceptance criteria verified
- [ ] `_praxis-output/status.yaml` updated
- [ ] Review report generated and findings resolved

## Canvas-Code Sync (SPDD)

> Enforcement: `_praxis/governance/orchestration-rules.md` §4 (Rules SYNC-1, SYNC-2).
> Code Reviewer's 9th dimension verifies these at Gate 7 and Gate 9.

- [ ] Every Operation in §O is implemented (no `OPERATIONS_NOT_IMPLEMENTED` reason from Gate 7).
- [ ] No Safeguard violations (`SAFEGUARD_VIOLATION`) — forbidden libraries/patterns absent; hard limits respected.
- [ ] No edge case in tests that lacks a corresponding Safeguards entry (`EDGE_CASE_MISSING_FROM_SAFEGUARDS`).
- [ ] **Logic corrections were applied via SYNC-1** (`/spdd:prompt-update` → canvas → regenerate). No in-place edge-case patches in source files since canvas approval.
- [ ] **Refactors were synced back via SYNC-2** (`/spdd:sync`). Canvas §S reflects the current file map; method renames mirrored. No `CANVAS_DRIFT_REFACTOR` reason from Gate 7.
- [ ] Sync history block in the canvas reflects all `canvas_events:` entries for this story (audit cross-reference).
