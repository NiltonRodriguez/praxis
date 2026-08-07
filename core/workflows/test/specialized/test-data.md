# Workflow: Test Data Catalog

**Phase**: Test (Phase 8)
**Agent**: Test Engineer
**Command**: `/test:data`

## Purpose
Generate a synthetic test data catalog with realistic but fake data, covering normal values, edge cases, boundary values, and error-triggering inputs.

## Input
- `_praxis-output/architecture/architecture.md` (data model)
- `.gemini/context/business-domain.md` (entity definitions)

## Output
- Test data catalog in test utilities directory

## Steps

### 1. Identify Data Entities
From the data model, list all entities that need test data.

### 2. For Each Entity, Generate:

**Valid data sets**:
- Minimum valid (required fields only)
- Complete valid (all fields populated)
- Multiple variations (different realistic values)

**Edge case data**:
- Empty strings
- Maximum length strings
- Unicode characters (emoji, accented, CJK)
- Special characters (`<script>`, `'; DROP TABLE`, `../`)
- Whitespace-only strings
- Very long numbers
- Negative numbers (where applicable)
- Zero values

**Boundary values**:
- Minimum allowed value
- Maximum allowed value
- One below minimum
- One above maximum

**Null/undefined**:
- Null for each nullable field
- Missing required fields

**Date/time data**:
- Use fixed dates (never `now()`)
- Edge dates: leap year, end of month, timezone boundaries
- Future dates, past dates, epoch

### 3. Data Relationships
- Parent-child relationships (valid and orphaned)
- Many-to-many associations
- Circular references (if applicable)
- Empty collections

### 4. Output Format
Generate as factory functions or fixture files compatible with the project's test framework:
- Python: pytest fixtures or factory functions
- JavaScript/TypeScript: factory functions or test utilities
- Format: reusable across test suites

### 5. Security Considerations
- Never use real PII (names, emails, addresses)
- Use obviously fake data (test@example.com, John Testuser)
- Never include real credentials or tokens
