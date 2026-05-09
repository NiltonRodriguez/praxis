# PRAXIS — Jules Integration Guide

> Detailed guide for using PRAXIS with [Google Jules](https://jules.google/docs/)

## Overview

Jules is Google's asynchronous AI coding agent. It receives a task, works in an isolated VM, and submits results as a GitHub pull request or draft changelist. Jules reads `AGENTS.md` at the project root for behavioral instructions.

### What Jules Can Do
- Implement stories and specs from PRAXIS artifacts
- Fix bugs with bounded scope
- Generate tests from acceptance criteria
- Refactor code within defined boundaries
- Run automated maintenance tasks on a schedule

### What Jules Cannot Do
- Execute PRAXIS TOML commands (`/build:story`, `/test:generate`, etc.)
- Trigger hooks (SessionStart, AfterTool)
- Run interactive or long-running processes
- Access external services beyond the repository
- Follow `@{...}` file import references (must inline critical rules)

---

## How PRAXIS Governs Jules

| PRAXIS Layer | Jules Support | Mechanism |
|---|---|---|
| Layer 1: Methodology | Partial | `AGENTS.md` inline rules + methodology reference |
| Layer 2: Governance | Partial | `AGENTS.md` inline golden rules, DoD, coding standards |
| Layer 3: Infrastructure | Native | Jules VM isolation (sandboxed environment) |
| Layer 4: Phase-Contextual | Manual | User sets phase context in the task prompt |

> Jules gets Layer 1 behavioral governance via `AGENTS.md`. Layers 2-4 require the user to provide context in the task prompt. See prompt templates below.

---

## Prompt Templates by Phase

### Build Phase — Story Implementation (REASONS Canvas required)

> **Jules Input Contract**: Jules consumes an **approved REASONS Canvas**. Resolve the canvas via the tier rules in `AGENTS.md` (L0/L1 inline in spec; L2 inline in story; L3/L4 standalone — follow the `Canvas:` field in the story wrapper).

```
## Task
Implement story `{STORY-NNN}` from PRAXIS.

## Canvas resolution (per AGENTS.md)
- Open `_praxis-output/stories/epics/{EPIC}/{STORY-NNN}.md`.
- If frontmatter `canvas_mode: linked`, follow the `canvas_path` field to the standalone canvas at `_praxis-output/stories/epics/{EPIC}/canvases/{STORY-NNN}-canvas.md`.
- Otherwise, the canvas is embedded in the story file as REASONS sections.
- Verify the canvas is approved (`approved_by` non-null). If not approved, HALT and PR-comment "Canvas not approved — Gate 6 required first".

## Spec is the canvas
- §R: Requirements + AC + DoD
- §E: Entities (use these field names exactly)
- §A: Approach + JIT-linked patterns
- §S: File map (write only to these paths)
- §O: Method-level Operations (implement each)
- §N: Norms (apply each)
- §Safeguards: forbidden libraries, hard limits, edge cases with error codes

## Sync-not-Handoff (CRITICAL)
- If a §Safeguards rule is violated by the design, HALT. PR-comment: "Canvas needs SYNC-1 — reason: SAFEGUARD_VIOLATION at <line>".
- If you encounter a case not enumerated in §Safeguards (e.g., null input handling not specified), HALT. PR-comment: "Canvas needs SYNC-1 — reason: EDGE_CASE_MISSING_FROM_SAFEGUARDS at <scenario>".
- DO NOT patch code to handle missing edge cases. The canvas is the spec.

## Context
- Architecture: Read `_praxis-output/architecture/architecture.md`
- Tech stack: Read `.gemini/context/tech-stack.md`
- Coding standards: Follow the rules in `AGENTS.md`

## Constraints
- Max 500 lines of new code
- Commit after each logical boundary (per §S file map)
- Use conventional commits (feat:, fix:, test:)
- Input validation at entry layer (per §N)
- Parameterized queries only (per §N)

## Verification
- Run the **full project test suite** — ALL tests must pass, not just tests for changed files
- Add tests for new functionality (≥1 test per acceptance criterion)
- Apply formatter before committing
- Ensure linter reports zero new warnings
```

### Build Phase — Spec Implementation (Level 1)

```
## Task
Implement the spec in `.gemini/specs/{SPEC}.md`

## Context
- Read the spec file for acceptance criteria and file targets
- Follow the rules in `AGENTS.md`

## Constraints
- Max 3 files changed
- Max 500 lines of new code
- Follow existing code patterns in the target files
- Commit with conventional format

## Verification
- **Full project test suite passes** — ALL project tests, not just affected scope
- At least 1 new test covers the change
- Formatter and linter clean
- Efficient patterns used (no polling where events available; caching for repeated reads)
```

### Build Phase — Bug Fix (Level 0)

```
## Task
Fix: {describe the bug}

## Context
- Reproduce: {steps to reproduce or error message}
- Expected: {expected behavior}
- Actual: {actual behavior}

## Constraints
- Create a lightweight spec (story-lite) in `.gemini/specs/SPEC-{NNN}.md` documenting: what changes, why, affected dependencies (blast radius)
- Single file change only
- No public API changes
- No new dependencies
- Follow the rules in `AGENTS.md`

## Verification
- Bug is fixed (describe how to verify)
- **Full project test suite passes** — ALL project tests, not just affected scope
- Add a regression test for the fix
- No unbounded queries (all data access uses LIMIT or pagination)
- Spec file status set to `completed`
```

> **Safe by Design note for Jules**: Since Jules is async and cannot pause for interactive HITL confirmation, the human reviews the spec + blast radius + code changes in the pull request before merging. The PR serves as the HITL gate.

### Test Phase — Test Generation

```
## Task
Generate tests for: {module or feature}

## Context
- Source files: {list source files}
- Read existing tests in `tests/` for patterns and conventions
- Follow QA guidelines in `_praxis/guidelines/qa-guidelines.md`

## Test Design (ISTQB)
- Apply Equivalence Partitioning for all inputs
- Apply Boundary Value Analysis for numeric/string inputs
- Apply Decision Table for complex business rules
- Target: {80% | 90%} statement coverage

## Constraints
- Tests must be deterministic (no timing dependencies)
- Use existing test fixtures where available
- Test names describe the scenario: `test_{action}_{condition}_{expected_result}`
```

### Review Phase — Security Scan

```
## Task
Security review of: {scope — e.g., backend/services/}

## Checklist — Domain 1: OWASP Top 10 Web 2021
For each file in scope, check:
- [ ] A01: Access control on every endpoint
- [ ] A02: No plaintext secrets, proper hashing
- [ ] A03: Parameterized queries, no injection vectors
- [ ] A05: No default credentials, proper error handling
- [ ] A07: Session management, authentication checks
- [ ] A09: Logging for security events

## Checklist — Domain 2: OWASP Top 10 LLM:2025 (if AI/LLM features present)
- [ ] LLM01: No unvalidated user input in prompts (prompt injection)
- [ ] LLM02: No sensitive data in LLM prompts without redaction
- [ ] LLM05: No unvalidated agent output used in downstream actions
- [ ] LLM07: System prompts not exposed to users
- [ ] LLM09: Agent dependencies audited, no unvetted plugins
- [ ] LLM10: No unvalidated LLM output rendered in UI (XSS via LLM)

## Checklist — Domain 3: OWASP Agentic Top 10:2026 (if agent features present)
- [ ] ASI01: Agent actions bounded by least-privilege permissions
- [ ] ASI02: Tool access restricted to declared scope
- [ ] ASI03: Agent-to-agent trust boundaries enforced
- [ ] ASI06: Agent decisions logged for audit trail
- [ ] ASI09: Human approval required for destructive operations

## Checklist — Domain 4: NIST AI RMF (if AI governance required)
- [ ] Bias and fairness evaluation documented
- [ ] AI decision traceability maintained
- [ ] Model risk assessed and categorized

## Output
Create a security findings report with:
- Severity: CRITICAL | HIGH | MEDIUM | LOW
- Location: file:line
- Description: what's wrong
- Recommendation: how to fix
```

### Maintenance — Dependency Audit

```
## Task
Audit all project dependencies for security vulnerabilities and updates.

## Process
1. List all dependencies with current versions
2. Check for known CVEs (use pip audit / npm audit / cargo audit)
3. Identify outdated packages with available updates
4. Classify updates: patch (safe), minor (review), major (breaking)

## Output
Create a report at `_praxis-output/reviews/dependency-audit-{date}.md` with:
- Total dependencies
- Vulnerable packages (CVE details)
- Outdated packages (current → latest)
- Recommended update order (patches first, then minors)
```

---

## Jules Setup Script

Jules supports a setup script that runs before the task. Configure this in Jules Settings:

```bash
#!/bin/bash
# PRAXIS — Jules Setup Script

# Detect package manager and install dependencies
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
elif [ -f "pyproject.toml" ]; then
    pip install -e ".[dev]"
elif [ -f "package.json" ]; then
    npm ci
elif [ -f "Cargo.toml" ]; then
    cargo build
fi

# Run existing tests to verify baseline
if [ -f "pytest.ini" ] || [ -f "pyproject.toml" ]; then
    python -m pytest --tb=short -q 2>/dev/null || echo "Warning: Some tests failed before task"
elif [ -f "package.json" ]; then
    npm test 2>/dev/null || echo "Warning: Some tests failed before task"
fi
```

---

## Jules Scheduled Tasks

Jules supports daily, weekly, and monthly scheduled tasks. These are configured in your Jules dashboard.

### Recommended Schedules

| Frequency | Task | Prompt |
|-----------|------|--------|
| **Weekly** | Dependency audit | Use the "Dependency Audit" prompt template above |
| **Weekly** | Dead code scan | "Scan all source files for unused exports, unreachable code, and unused imports. Create a report at `_praxis-output/reviews/dead-code-{date}.md`." |
| **Monthly** | Documentation check | "Verify all public functions in `backend/` and `frontend/` have docstrings. List undocumented functions with file:line locations." |
| **Monthly** | Test coverage report | "Run the test suite with coverage. Report files below 70% line coverage. Suggest which untested functions to prioritize." |

---

## Jules REST API / CLI Integration

Jules provides a REST API and CLI (`@anthropic/jules` npm package) for CI/CD integration:

```bash
# Trigger a Jules task from CI
jules create-task \
  --repo "owner/repo" \
  --branch "main" \
  --prompt "$(cat .jules/prompts/security-audit.txt)" \
  --label "automated-maintenance"
```

### CI/CD Integration Pattern

```yaml
# .github/workflows/jules-weekly.yml
name: Jules Weekly Maintenance
on:
  schedule:
    - cron: '0 6 * * 1'  # Monday 6 AM UTC
jobs:
  maintenance:
    runs-on: ubuntu-latest
    steps:
      - uses: google/jules-action@v1
        with:
          task: "Run dependency audit and dead code scan per AGENTS.md rules"
          auto-merge: false  # Always review Jules output
```

---

## Jules + Gemini CLI Handoff Pattern

The recommended workflow uses Gemini CLI for planning/governance phases and Jules for async implementation:

```
1. Gemini CLI  → /discover:brainstorm, /plan:prd, /validate:requirements
                  (interactive, human-reviewed, approve_always)

2. Gemini CLI  → /stories:breakdown
                  (generates stories with REASONS Canvas — embedded at L2,
                   standalone at L3/L4; HITL Gate 6 approval is binding)

3. Jules       → Implement stories asynchronously
                  (one task per approved canvas, bounded by AGENTS.md rules
                   + Sync-not-Handoff: HALT on Safeguards violation, do NOT patch)

4. Human       → Review Jules PRs
                  (code review, approve/request changes)

5. Gemini CLI  → /review:security, /review:accessibility
                  (final quality gate)

6. Gemini CLI  → /retro:run
                  (capture learnings)
```

This pattern leverages Jules's strength (async, parallel story implementation) while keeping governance in Gemini CLI where it has full 4-layer enforcement.

---

## Limitations and Workarounds

| Limitation | Workaround |
|-----------|------------|
| No TOML command execution | Reference story/spec files directly in prompts |
| No `@{...}` file imports | Critical rules inlined in `AGENTS.md` |
| No hooks | Include verification steps in the prompt ("run tests before submitting") |
| No interactive mode | Provide all context upfront in the prompt |
| Single VM per task | Split large tasks into multiple Jules tasks (one per story) |
| No MCP connections | Include relevant data in the prompt or reference checked-in files |
| Can't modify governance files | Rule 7 in AGENTS.md prevents this; Jules VM is isolated anyway |
