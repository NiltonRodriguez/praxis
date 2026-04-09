# Workflow: Code Review

**Phase**: Build (Phase 7)
**Agent**: Code Reviewer
**Command**: `/build:review {files}`

## Purpose
Review code for Clean Code compliance, SOLID principles, architecture adherence, and complexity — producing actionable findings with suggestions.

## Input
- Source code files specified in `{files}` argument
- `_praxis-output/architecture/architecture.md`
- `_praxis/guidelines/dev-guidelines.md`

## Output
- `_praxis-output/reviews/code-review-{YYYY-MM-DD}.md`

## Steps

### 1. Read Files and Standards
- Read the files to review
- Read dev guidelines for coding standards
- Read architecture for pattern compliance

### 2. Clean Code Analysis
- Function length (flag >20 lines, error >40 lines)
- Naming quality (are names descriptive?)
- Magic numbers (use named constants)
- Dead code (unused imports, functions, variables)
- Comment quality (explains "why" not "what")
- DRY violations (duplicated logic)

### 3. SOLID Analysis
- SRP: Does each class/module have one reason to change?
- OCP: Can it be extended without modification?
- LSP: Are subtypes substitutable?
- ISP: Are interfaces lean?
- DIP: Are dependencies on abstractions?

### 4. Architecture Compliance
- Architectural boundaries respected per `_praxis-output/architecture/architecture.md`
- Dependencies flow per the project's architecture rules (no boundary violations)
- Files in correct directories per architecture
- Input validation at entry layer
- Parameterized queries (no string concatenation)

### 5. Complexity Check
- Cyclomatic complexity per function (flag >10)
- Parameter count (flag >4)
- Nesting depth (flag >3 levels)
- File length (flag >300 lines)

### 6. Generate Report
For each finding:
- **Category**: Clean Code / SOLID / Architecture / Complexity
- **Severity**: High (blocks merge) / Medium (should fix) / Low (consider)
- **File:Line**: Exact location
- **Finding**: Description
- **Suggestion**: How to fix (with code example when helpful)

### 7. Summary
- Total findings: High(N) Medium(N) Low(N)
- Recommendation: APPROVE / REQUEST CHANGES
- If REQUEST CHANGES: list the High-severity items that must be resolved
