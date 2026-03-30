# Architecture Decision Records (ADR) Index

> Append-only log of architecture decisions made during the project.
> New ADRs are created in `_praxis-output/architecture/adrs/ADR-{NNN}.md`

---

## ADR Log

| ADR | Date | Title | Status | Decision |
|-----|------|-------|--------|----------|
| ADR-001 | {date} | {title} | {Proposed/Accepted/Deprecated/Superseded} | {One-line summary} |

## ADR Template

When creating a new ADR, use this structure:

```markdown
# ADR-{NNN}: {Title}

**Date**: {YYYY-MM-DD}
**Status**: Proposed | Accepted | Deprecated | Superseded by ADR-{NNN}
**Context phase**: {Which PRAXIS phase triggered this decision}

## Context
{What is the issue that we're seeing that is motivating this decision?}

## Decision
{What is the change that we're proposing and/or doing?}

## Consequences
{What becomes easier or more difficult because of this change?}

### Positive
- {benefit}

### Negative
- {tradeoff}

### Risks
- {identified risk and mitigation}
```

## Naming Convention

- File: `ADR-{NNN}.md` (zero-padded to 3 digits)
- Location: `_praxis-output/architecture/adrs/`
- Status lifecycle: Proposed → Accepted → (optionally) Deprecated/Superseded
