# Workflow: Accessibility Review

**Phase**: Review (Phase 9)
**Agent**: Accessibility Checker
**Command**: `/review:accessibility {scope}`

## Purpose
Verify WCAG 2.2 AA compliance of UI implementations, checking semantic HTML, ARIA patterns, keyboard navigation, color contrast, and screen reader compatibility.

## Input
- Frontend source code (specified scope or all components)
- `_praxis-output/design/ux-design.md` (WCAG plan)

## Output
- `_praxis-output/reviews/accessibility-review-{YYYY-MM-DD}.md`

## Steps

### 1. Determine Scope
- If `{scope}` specified: review those components/pages
- If no scope: review all frontend components

### 2. Check Each Component

**Semantic HTML**:
- Interactive elements use `<button>`, `<a>`, not `<div onclick>`
- Page structure uses `<header>`, `<nav>`, `<main>`, `<footer>`
- Heading hierarchy is logical (no skipped levels)
- Lists use proper list elements
- Tables have headers and scope attributes
- Forms have associated labels

**ARIA**:
- ARIA roles only where semantic HTML is insufficient
- Dynamic content has `aria-live` regions
- Expandable elements have `aria-expanded`
- Error messages use `role="alert"`
- No redundant ARIA on semantic elements

**Keyboard**:
- All interactive elements reachable via Tab
- Tab order matches visual order
- Visible focus indicators (no `outline: none` without replacement)
- Escape closes modals/dropdowns
- Focus trapped in modals when open
- Arrow keys in composite widgets

**Color & Contrast**:
- Text: ≥4.5:1 contrast ratio
- Large text: ≥3:1 contrast ratio
- UI components: ≥3:1 contrast ratio
- No color-only information

**Media**:
- Images have descriptive alt text (or `alt=""` if decorative)
- No auto-playing media
- Video captions if applicable

**Dynamic Content**:
- Loading states announced
- Error messages associated with fields
- Route changes announce new content
- Toasts/notifications use aria-live

### 3. Produce Report
For each finding:
- **WCAG Criterion**: Reference number and name
- **Severity**: Critical (A violation) / High (AA violation) / Medium / Low
- **Component**: File and element
- **Issue**: What fails
- **Fix**: Code example showing remediation

### 4. Gate 9 Accessibility Check
- Level A violations: must be 0
- Level AA violations: must be 0
- Level AAA: documented but not required
