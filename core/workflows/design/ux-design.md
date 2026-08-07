# Workflow: UX Design

**Phase**: Design (Phase 5)
**Agent**: UX Designer
**Command**: `/design:ux`

## Purpose
Define user experience through user flows, layout descriptions, interaction patterns, state variations, and WCAG accessibility planning.

## Input
- `_praxis-output/planning/PRD.md`
- `_praxis-output/architecture/architecture.md`

## Output
- `_praxis-output/design/ux-design.md`

## Steps

### 1. Identify User-Facing Features
From the PRD, list all features that have a UI component.

### 2. For Each Feature, Define:

#### User Flow
- Numbered step-by-step interaction
- Decision points (if/then branches)
- Entry point (how user gets here)
- Exit points (where user goes next)

#### Page Layout (Verbal Wireframe)
- Key zones: header, main content, sidebar, footer
- Navigation elements and their position
- Primary CTA (call to action) and secondary actions
- Content hierarchy (what the user sees first)

#### Interaction Patterns
- Hover states
- Click/tap behavior
- Form validation (inline vs. on-submit)
- Confirmation dialogs for destructive actions
- Loading indicators during async operations

#### State Variations
- **Empty state**: No data yet — what does the user see?
- **Loading state**: Data is being fetched
- **Error state**: Something went wrong — user-friendly message
- **Populated state**: Normal display with data
- **Disabled state**: Feature unavailable — why and when

#### Responsive Behavior
- Desktop layout (≥1024px)
- Tablet layout (768-1023px)
- Mobile layout (<768px)
- Key differences per breakpoint

### 3. WCAG 2.2 AA Requirements
For each component or page:
- Recommended semantic HTML elements
- Required ARIA attributes
- Keyboard navigation flow (tab order)
- Color contrast requirements
- Focus management for dynamic content (modals, popups)

### 4. Design Tokens (if applicable)
- Color palette with contrast ratios documented
- Typography scale (headings, body, caption)
- Spacing system (4px/8px base)
- Breakpoints
- Border radius, shadow, elevation

### 5. Gate 5 Check
- All PRD features have user flows: YES/NO
- State variations defined for all views: YES/NO
- WCAG compliance documented: YES/NO
- Responsive behavior defined: YES/NO
