# Workflow: Documentation Review

**Phase**: Review (Phase 9)
**Agent**: Documentation Reviewer
**Command**: `/review:docs {scope}`

## Purpose
Review code documentation quality — verifying docstrings, API docs, service contracts, and project documentation meet development standards.

## Input
- Source code for the specified scope (or all source files)
- `_praxis/guidelines/dev-guidelines.md` (Documentation Standards)
- `_praxis-output/architecture/architecture.md`

## Output
- `_praxis-output/reviews/doc-review-{YYYY-MM-DD}.md`

## Steps

### 1. Scope Analysis
- Identify all source files in scope
- Classify files by language (Python, TypeScript, JavaScript, etc.)
- Identify public APIs (exported functions, classes, endpoints)

### 2. Docstring Review
For each public function/class/module:
- Check docstring exists
- Check docstring follows project convention:
  - Python: Google-style (Args, Returns, Raises)
  - TypeScript: TSDoc (@param, @returns, @throws)
- Check all parameters are documented
- Check return type is documented
- Check raised/thrown exceptions are documented
- Flag trivial docstrings that add no value

### 3. API Documentation Review
For each REST endpoint:
- Check OpenAPI / Swagger spec is generated
- Verify description matches actual behavior
- Verify request schema includes all fields with types
- Verify response schemas for all status codes
- Verify error responses have codes and messages
- Verify authentication requirements are documented

### 4. Service Contract Review
For each service interface:
- Check method signatures are typed
- Check DTOs are used for inter-service communication
- Check exceptions are documented
- Check contract versioning (if inter-service)

### 5. Project Documentation Review
- README.md: setup steps, environment variables, run commands
- .env.example: matches actual required variables
- Architecture Decision Records: present for significant decisions

### 6. Generate Report
For each finding:
- Category (Docstring / API / Contract / Project)
- Severity (High / Medium / Low)
- File and line number
- Finding description
- Remediation suggestion with code example

### 7. Summary
- Total findings by category and severity
- Pass/fail recommendation
- High findings block merge
- Recommend `/build:review` if code quality issues found alongside
