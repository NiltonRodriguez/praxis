# Workflow: Refactoring Analysis

**Phase**: Build (Phase 7) / Review (Phase 9)
**Agent**: Any agent needing refactoring skills (Code Reviewer, Backend Developer, Frontend Developer, Architect)
**Command**: `/refactor:analyze {scope}` | `/refactor:plan {scope}`

## Purpose
Analyze existing code for refactoring opportunities using the Refactoring Guru methodology, identify code smells, recommend specific refactoring techniques, and optionally produce a refactoring plan with measurable improvement targets.

## Input
- Source code files specified in `{scope}` (file paths, directory, or "all")
- `_praxis-output/architecture/architecture.md` (for architecture compliance verification)
- `_praxis/guidelines/refactoring-guidelines.md` (JIT — smell catalog + technique catalog)
- `_praxis/guidelines/dev-guidelines.md` (for coding standards reference)

## Output
- `_praxis-output/reviews/refactoring-analysis-{YYYY-MM-DD}.md`
- (If `/refactor:plan`) `_praxis-output/reviews/refactoring-plan-{YYYY-MM-DD}.md`

## Steps

### 1. Establish Baseline

Before any analysis, record the codebase health metrics:
- Run full project test suite — record pass count
- Measure cyclomatic complexity per function (flag CC >10)
- Count files >300 lines, functions >40 lines, parameters >4
- Record total file count and total lines of code in scope

### 2. Detect Code Smells

Scan the specified scope for code smells using the catalog in `@_praxis/guidelines/refactoring-guidelines.md` §14.2:

| Smell Category | What to look for |
|----------------|-----------------|
| **Bloaters** | Long Methods (>40 lines), Large Classes (>300 lines), Primitive Obsession, Long Parameter Lists (>4), Data Clumps |
| **OO Abusers** | Switch Statements (type-based conditionals), Temporary Fields, Refused Bequest |
| **Change Preventers** | Divergent Change (class changes for multiple reasons), Shotgun Surgery (change touches many files), Parallel Inheritance |
| **Dispensables** | Duplicate Code (>3 lines repeated), Dead Code, Lazy Classes, Speculative Generality (unused abstractions) |
| **Couplers** | Feature Envy (method uses other class's data), Inappropriate Intimacy, Message Chains (a.b.c.d), Middle Man |

For each detected smell, document:
- **Smell**: Name from catalog
- **Location**: File path and line range
- **Severity**: High (blocks clean code) / Medium (reduces maintainability) / Low (minor issue)
- **Evidence**: The specific code pattern that indicates the smell
- **Impact**: Which quality attributes are affected (readability, testability, maintainability, performance)

### 3. Map Smells to Techniques

Using the smell→technique mapping from `@_praxis/guidelines/refactoring-guidelines.md` §14.4:
- For each detected smell, identify the recommended refactoring technique(s)
- Prioritize techniques that address multiple smells simultaneously
- Note technique prerequisites (e.g., "Extract Method before Move Method")

### 4. Assess Blast Radius

For each recommended refactoring:
- Identify all files that would be affected
- Identify dependent modules/classes
- Estimate scope: localized (1-2 files), moderate (3-5 files), broad (6+ files)
- Flag any refactoring with broad scope for special attention

### 5. Generate Report

Write findings to `_praxis-output/reviews/refactoring-analysis-{date}.md`:

```markdown
# Refactoring Analysis — {scope} — {date}

## Baseline Metrics
| Metric | Value |
|--------|-------|
| Tests | {count} passing |
| Files in scope | {count} |
| Lines in scope | {count} |
| Functions with CC >10 | {count} |
| Files >300 lines | {count} |
| Functions >40 lines | {count} |

## Detected Smells ({total})
### High Severity ({count})
...
### Medium Severity ({count})
...
### Low Severity ({count})
...

## Recommended Refactorings (prioritized)
| # | Technique | Addresses Smells | Scope | Estimated Impact |
|---|-----------|-----------------|-------|-----------------|
| 1 | ... | ... | ... | ... |

## Summary
- Total smells: {count} (High: {n}, Medium: {n}, Low: {n})
- Recommended techniques: {count}
- Estimated effort: {XS/S/M/L/XL}
```

### 6. Generate Refactoring Plan (if `/refactor:plan`)

If the user invoked `/refactor:plan`, additionally produce a step-by-step plan:

```markdown
# Refactoring Plan — {scope} — {date}

## Execution Order
Refactorings are ordered by: (1) safety (least blast radius first), (2) dependency (prerequisites before dependents), (3) impact (highest improvement per effort).

### Step 1: {Technique} on {target}
- **Smell addressed**: {smell name}
- **Files affected**: {list}
- **Prerequisite**: {none or previous step}
- **Safety**: Run tests after this step
- **Expected improvement**: CC reduced from {n} to {n}, method length from {n} to {n}

### Step 2: ...
...

## Success Criteria
- All tests that pass before MUST still pass after each step
- No behavioral changes — only structural improvements
- Measurable improvement in at least one metric (CC, file length, method length, coupling)

## Estimated Total Effort: {XS/S/M/L/XL}
```

## Quality Criteria
- Every smell has a specific location (file + line range)
- Every recommendation maps to a cataloged technique from §14.3
- Blast radius is documented for every non-trivial refactoring
- Plan follows the Safety Checklist from §14.5
- Report is advisory — does not block any gates unless user explicitly requests enforcement
- Green by Design alignment noted where refactoring addresses efficiency smells
