# Frontend Architecture Guidelines

> Comprehensive patterns and principles for frontend development.
> Referenced by: Architect, Frontend Developer, Code Reviewer agents.
> Stack-agnostic patterns with React/TypeScript examples where helpful.
> Deep-dive references: @_praxis/guidelines/architecture-styles-frontend.md (MVC, MVVM, Micro-Frontends, SSR/CSR/SSG + decision matrix) | @_praxis/guidelines/design-patterns.md (GoF + DDD + architectural patterns)

---

## §7.1: Component Architecture

**What It Is:** Structuring UI into composable, reusable components organized by responsibility. Components are the fundamental building blocks of modern frontend applications.

**Component Classification:**

| Type | Purpose | State | Side Effects | Examples |
|------|---------|-------|--------------|----------|
| **Page / Route** | Full screen, matches URL, orchestrates layout | Minimal — delegates to features | Data fetching via hooks | `DashboardPage`, `UserProfilePage` |
| **Feature / Container** | Business logic unit, connects data to UI | Owns feature state, manages side effects | API calls, state mutations | `UserList`, `CheckoutFlow` |
| **UI / Presentational** | Pure rendering, receives data via props | Stateless or local UI state only | None | `Button`, `Card`, `UserAvatar` |
| **Layout** | Page structure, slot-based composition | None | None | `SidebarLayout`, `ModalFrame` |

**Directory Structure:**

```
src/
├── components/          ← Shared UI components (Button, Input, Modal)
│   └── ui/
│       ├── Button/
│       │   ├── Button.tsx
│       │   ├── Button.test.tsx
│       │   └── Button.module.css
│       └── ...
├── features/            ← Feature modules (self-contained business units)
│   └── users/
│       ├── components/  ← Feature-specific components
│       ├── hooks/       ← Feature-specific hooks
│       ├── api/         ← Feature-specific API calls
│       ├── types.ts     ← Feature-specific types
│       └── index.ts     ← Public API (barrel export)
├── pages/               ← Route-level components
├── hooks/               ← Shared custom hooks
├── lib/                 ← Utilities, helpers, constants
├── styles/              ← Global styles, theme, tokens
└── types/               ← Shared type definitions
```

**Key Principles:**
- Colocation: keep related files together (component, test, styles, types in the same folder)
- Feature isolation: features should not import from other features — shared code goes in `components/`, `hooks/`, or `lib/`
- Barrel exports: each feature exposes a public API through `index.ts` — internal files are implementation details
- Component size: if a component exceeds ~150 lines, consider extracting sub-components or custom hooks

**When to Use:** Always. This structure scales from small to large applications.

**Anti-patterns:**
- **Type-Based Grouping**: organizing by file type (`/components/`, `/hooks/`, `/utils/` at root) instead of by feature — creates distance between related files
- **Deep Prop Drilling**: passing data through 4+ intermediate components — use context, composition, or state management instead
- **Mega Components**: 500+ line components with mixed concerns — split into sub-components and custom hooks
- **Circular Imports**: feature A imports from feature B and vice versa — extract shared code to a common module

---

## §7.2: State Management Decision Tree

**What It Is:** A framework for choosing the right state management approach based on the scope and nature of the data.

**Decision Tree:**

```
Does only one component use this state?
  YES → useState (local state)
  NO  →
    Does a parent and its direct children share it?
      YES → Lift state up to parent, pass via props
      NO  →
        Is it server/async data (API responses)?
          YES → Server state library (TanStack Query, SWR, RTK Query)
          NO  →
            Is it used across many unrelated components?
              YES →
                Does it change frequently (every few seconds)?
                  YES → External store (Zustand, Jotai, Redux Toolkit)
                  NO  → React Context (or equivalent framework context)
              NO  → Lift state + props (reconsider component tree)
```

**Categories of State:**

| Category | Examples | Tool |
|----------|----------|------|
| **Local UI** | Modal open/closed, text input value, accordion expanded | `useState` / local reactive state |
| **Shared UI** | Theme, locale, sidebar collapsed | Context / lightweight store |
| **Server** | API responses, paginated lists, mutations | TanStack Query / SWR |
| **URL** | Current page, filters, search params | Router state |
| **Form** | Field values, validation errors, dirty tracking | Form library or local state |

**When to Use:** Evaluate state placement for every piece of state in the application. Default to the simplest option (local state) and escalate only when needed.

**Anti-patterns:**
- **Global Store for Everything**: putting form field values and modal visibility in Redux/Zustand — massive overhead for simple UI state
- **Duplicating Server State**: manually copying API response data into local state — use a server state library that caches and syncs automatically
- **Stale Context**: using React Context for frequently changing values — causes unnecessary re-renders of all consumers
- **No Server State Library**: manually managing loading/error/data states for every API call — reinventing TanStack Query poorly

---

## §7.3: Data Fetching Patterns

**What It Is:** Patterns for loading, caching, synchronizing, and mutating server data in the frontend.

**Recommended Pattern: Server State Library**

```typescript
// TanStack Query example
function useUsers(filters: UserFilters) {
  return useQuery({
    queryKey: ['users', filters],
    queryFn: () => api.users.list(filters),
    staleTime: 5 * 60 * 1000,   // 5 minutes
  });
}

function useCreateUser() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: api.users.create,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['users'] });
    },
  });
}
```

**Key Concepts:**
- **Query Keys**: unique identifiers for cached data — include all variables that affect the result (filters, pagination, IDs)
- **Stale Time**: how long cached data is considered fresh — prevents unnecessary refetches
- **Cache Invalidation**: after mutations, invalidate related queries to trigger refetch
- **Optimistic Updates**: update the UI immediately and rollback on error — use for fast-feeling interactions

**Loading & Error States:**
- Always handle three states: loading, error, success
- Show skeleton/placeholder UI during loading — not blank screens
- Show actionable error messages — "Failed to load users. [Retry]" not just a spinner that never resolves
- Implement retry logic with exponential backoff for transient failures

**API Client Layer:**
- Create a typed API client that encapsulates base URL, auth headers, and response parsing
- Never call `fetch()` directly in components — always through the API client
- Type the API responses — do not use `any`

**When to Use:** Any frontend that fetches data from an API. Use a server state library by default.

**Anti-patterns:**
- **Fetch in useEffect**: manually managing loading/error/data state with `useEffect` + `useState` — verbose, error-prone, no caching
- **No Loading State**: component renders empty while data loads — confusing for users
- **Untyped Responses**: `const data = await fetch(...).then(r => r.json())` without type assertion — runtime errors when API shape changes
- **Waterfall Requests**: sequential data fetching where parallel is possible — child component waits for parent's data before starting its own fetch

---

## §7.4: Form Handling

**What It Is:** Patterns for managing form state, validation, submission, and user feedback.

**Approach Selection:**

| Complexity | Approach | When |
|------------|----------|------|
| **Simple** (1-3 fields, no validation) | Controlled components with `useState` | Login, search, simple dialogs |
| **Medium** (4-10 fields, validation rules) | Form library (React Hook Form, Formik) | Registration, settings, CRUD forms |
| **Complex** (dynamic fields, multi-step, dependent validation) | Form library + schema validation (Zod, Yup) | Wizards, builders, complex data entry |

**Validation Strategy:**
- **Client-side**: validate on blur or change for immediate feedback — do not validate on every keystroke
- **Schema validation**: use Zod or Yup to define validation schemas — share with API if possible
- **Server-side**: always validate on the server regardless of client validation — client validation is UX, server validation is security
- **Error display**: show field-level errors inline next to the field, form-level errors at the top

**Submission Handling:**
- Disable submit button during submission — prevent double submission
- Show loading indicator on the submit button itself
- On success: redirect, show toast, or clear form — give clear feedback
- On error: preserve form values, show error, do not clear the form

**When to Use:** Every form. Even simple forms benefit from a consistent pattern.

**Anti-patterns:**
- **Validate on Every Keystroke**: validating "minimum 8 characters" while user types the first character — frustrating UX
- **No Server Validation**: trusting client validation alone — bypassed trivially with devtools
- **Form State in Global Store**: managing form field values in Redux/Zustand — form state is local to the form
- **No Dirty Tracking**: user navigates away from a form with unsaved changes without warning

---

## §7.5: Routing Patterns

**What It Is:** Patterns for mapping URLs to pages, managing navigation state, and handling route-level concerns.

**Route Structure:**

```
/                          → Home / Dashboard
/auth/login               → Login page
/auth/register            → Registration
/users                    → User list (requires auth)
/users/:id                → User detail
/users/:id/edit           → User edit form
/settings                 → Settings page
/404                      → Not found
```

**Route-Level Concerns:**
- **Authentication guards**: protect routes that require login — redirect to login if unauthenticated
- **Authorization guards**: check role/permissions before rendering — show 403 or redirect
- **Code splitting**: lazy-load page components — load code only when the route is visited
- **Route-level data loading**: fetch data the page needs before rendering (React Router loaders, Next.js `getServerSideProps`)

**URL as State:**
- Use URL search params for filter/sort/pagination state — enables sharing, bookmarking, and back button
- Sync URL params with component state bidirectionally
- Use URL params instead of component state for any UI state that should survive page refresh

**When to Use:** Any multi-page application or SPA with multiple views.

**Anti-patterns:**
- **Unprotected Routes**: rendering authenticated content without checking auth status — even briefly showing content before redirect is a security issue
- **State Instead of URL**: storing filter/pagination state in component state instead of URL params — state lost on refresh, not shareable
- **No Code Splitting**: loading all page code upfront — slow initial load
- **Nested Route Overuse**: deeply nested routes (`/a/b/c/d/e`) that map to flat UI — adds routing complexity without benefit

---

## §7.6: Styling Architecture

**What It Is:** Patterns for organizing CSS, managing design tokens, and ensuring visual consistency across the application.

**Approach Selection:**

| Approach | Best For | Trade-offs |
|----------|----------|------------|
| **CSS Modules** | Component-scoped styles, no runtime cost | (+) Zero JS runtime, scoped by default; (-) No dynamic styles without class toggling |
| **Tailwind CSS** | Rapid prototyping, utility-first teams | (+) Fast development, consistent spacing/colors; (-) Verbose markup, learning curve |
| **CSS-in-JS** (styled-components, Emotion) | Dynamic themes, style props | (+) Co-located styles, dynamic; (-) Runtime cost, bundle size |
| **Vanilla CSS/SCSS** | Small projects, SSR-heavy apps | (+) No tooling overhead; (-) Global scope, naming collisions |

**Design Tokens:**
- Define a token system for colors, spacing, typography, breakpoints, shadows
- Use CSS custom properties or a theme object as the single source of truth
- Never use hardcoded values — always reference tokens
- Document tokens visually (Storybook, style guide)

```css
:root {
  --color-primary: #2563eb;
  --color-error: #dc2626;
  --spacing-sm: 0.5rem;
  --spacing-md: 1rem;
  --spacing-lg: 1.5rem;
  --font-size-base: 1rem;
  --radius-md: 0.375rem;
}
```

**Responsive Design:**
- Mobile-first: write base styles for mobile, add breakpoints for larger screens
- Use relative units (`rem`, `em`, `%`) over absolute (`px`) for font sizes and spacing
- Test at standard breakpoints: 320px, 768px, 1024px, 1440px
- Avoid pixel-perfect designs — aim for fluid, adaptable layouts

**When to Use:** Choose an approach at project start and apply consistently. Mixing approaches creates maintenance burden.

**Anti-patterns:**
- **Inline Styles Everywhere**: `style={{color: 'red', margin: '10px'}}` — no pseudo-classes, no media queries, not cacheable
- **Magic Numbers**: `margin-top: 13px` instead of using design tokens — inconsistent spacing
- **Mixed Approaches**: CSS Modules in some components, Tailwind in others, inline styles elsewhere — cognitive overhead and inconsistency
- **!important Abuse**: using `!important` to override styles — indicates broken specificity, creates maintenance nightmares

---

## §7.7: Accessibility (WCAG 2.2 AA)

**What It Is:** Ensuring the application is usable by people with disabilities, compliant with WCAG 2.2 AA standards, and follows the four principles: Perceivable, Operable, Understandable, Robust (POUR).

**Critical Requirements:**

| Principle | Requirement | How |
|-----------|------------|-----|
| **Perceivable** | Images have alt text | `<img alt="Description of content">` — decorative images use `alt=""` |
| **Perceivable** | Color contrast ≥ 4.5:1 (normal text), ≥ 3:1 (large text) | Use contrast checker tools, define tokens meeting ratios |
| **Perceivable** | Content does not rely on color alone | Use icons, text labels, or patterns in addition to color |
| **Operable** | All interactive elements keyboard accessible | Tab order, focus indicators, Enter/Space activation |
| **Operable** | Focus is visible and logical | Never `outline: none` without a replacement focus style |
| **Operable** | No keyboard traps | Focus can enter and leave all components (modals, dropdowns) |
| **Understandable** | Form fields have labels | Use `<label htmlFor>` or `aria-label` — never rely on placeholder only |
| **Understandable** | Error messages are associated with fields | Use `aria-describedby` linking error message to input |
| **Robust** | Semantic HTML used correctly | Use `<button>`, `<nav>`, `<main>`, `<header>`, `<footer>` — not `<div onClick>` |
| **Robust** | ARIA used correctly when needed | `role`, `aria-expanded`, `aria-modal`, `aria-live` for dynamic content |

**Component Checklist:**
- Buttons: use `<button>` element, not `<div>` or `<span>` with click handler
- Links: use `<a>` for navigation, `<button>` for actions — never `<a href="#">`
- Modals: trap focus inside, return focus on close, close on Escape, use `aria-modal="true"`
- Dynamic content: use `aria-live="polite"` for updates that should be announced to screen readers
- Loading states: announce loading start and completion to screen readers

**Testing:**
- Automated: axe-core, Lighthouse accessibility audit — catches ~30% of issues
- Manual: keyboard-only navigation test, screen reader test (NVDA, VoiceOver)
- Use browser accessibility inspector to verify ARIA roles and properties

**When to Use:** Always. Accessibility is not optional — it is a legal requirement in many jurisdictions and a fundamental quality attribute.

**Anti-patterns:**
- **Div Soup**: `<div onClick>` instead of `<button>` — not keyboard accessible, not announced by screen readers
- **Hidden Focus**: `outline: none` or `*:focus { outline: 0 }` without replacement — invisible keyboard navigation
- **ARIA Overuse**: `<div role="button" tabindex="0" onClick onKeyDown>` when `<button>` does it all natively
- **Placeholder as Label**: using placeholder text instead of `<label>` — disappears when user types, inaccessible
- **Color-Only Indicators**: error fields marked only with red border, no icon or text — invisible to colorblind users

---

## §7.8: Performance Patterns

**What It Is:** Strategies for fast initial loads, responsive interactions, and efficient resource usage in the browser.

**Core Metrics (Core Web Vitals):**

| Metric | Target | What It Measures |
|--------|--------|-----------------|
| **LCP** (Largest Contentful Paint) | < 2.5s | How fast the main content loads |
| **INP** (Interaction to Next Paint) | < 200ms | How fast the UI responds to user input |
| **CLS** (Cumulative Layout Shift) | < 0.1 | How much the layout shifts unexpectedly |

**Optimization Strategies:**

1. **Code Splitting**: lazy-load routes and heavy components; only ship code the user needs for the current view
2. **Bundle Analysis**: regularly inspect bundle size; identify and eliminate large unused dependencies
3. **Image Optimization**: use modern formats (WebP, AVIF), responsive `srcset`, lazy loading for below-the-fold images
4. **Memoization**: `React.memo`, `useMemo`, `useCallback` — but only when measured performance issues exist, not preemptively
5. **Virtualization**: for long lists (100+ items), render only visible items using `react-window` or `@tanstack/virtual`
6. **Debouncing/Throttling**: debounce search inputs (300ms), throttle scroll/resize handlers

**Rendering Performance:**
- Avoid re-rendering the entire component tree on every state change
- Keep state as local as possible — state higher in the tree causes wider re-renders
- Use `key` props correctly in lists — use stable IDs, never array indexes for dynamic lists
- Profile with React DevTools Profiler (or framework equivalent) before optimizing

**When to Use:** Monitor Core Web Vitals from the start. Optimize when metrics exceed targets.

**Anti-patterns:**
- **Premature Memoization**: wrapping everything in `useMemo`/`React.memo` without measurement — adds complexity without proven benefit
- **Monster Bundle**: single bundle with all code loaded upfront — slow initial load
- **unoptimized Images**: serving 4MB PNG files for thumbnails — largest contributor to slow loads
- **Layout Thrashing**: reading layout properties (offsetHeight) then writing styles in a loop — forces synchronous reflow

---

## §7.9: Error Boundaries & Error Handling

**What It Is:** Catching and recovering from runtime errors in the UI without crashing the entire application.

**Error Boundary Strategy:**

```
App (root error boundary)
├── Sidebar (own error boundary — sidebar crash doesn't take down content)
├── Main Content (own error boundary)
│   ├── Widget A (granular boundary if independent)
│   └── Widget B (granular boundary if independent)
└── Modal (own error boundary)
```

**How to Implement:**
- Place a root error boundary at the app level — catches everything, shows "Something went wrong, please refresh"
- Place feature-level error boundaries around independent sections — one section crashing doesn't kill others
- Show fallback UI with recovery options: retry button, "go back" link, contact support
- Log errors to a monitoring service (Sentry, Datadog) with context: component stack, user action, app state

**Error Categories:**

| Category | Example | Handling |
|----------|---------|----------|
| **API Error** | 500 from server, network timeout | Show inline error with retry, do not crash |
| **Render Error** | TypeError in component render | Error boundary catches, shows fallback UI |
| **User Error** | Invalid form input | Inline validation message, do not throw |
| **Auth Error** | 401 Unauthorized | Redirect to login, clear stale auth state |

**When to Use:** Always. Every application should have at least a root error boundary.

**Anti-patterns:**
- **No Error Boundaries**: one unhandled error in a leaf component crashes the entire app
- **Catch and Ignore**: `try { ... } catch (e) { /* ignore */ }` — hides bugs
- **White Screen of Death**: app crashes with no feedback — user has no idea what happened or what to do
- **No Error Monitoring**: errors happen in production and nobody knows — fix them before users report them

---

## §7.10: Frontend Testing Strategy

**What It Is:** A structured approach to testing frontend applications at multiple levels, from individual components to full user flows.

**Testing Pyramid:**

```
         ╱  E2E  ╲           ← Few: critical user flows (login, checkout, core feature)
        ╱ Integr.  ╲         ← Some: feature modules, page-level rendering with mocked API
       ╱   Unit     ╲        ← Many: components, hooks, utilities, pure functions
```

**Testing Levels:**

| Level | Tool | What to Test | Count |
|-------|------|-------------|-------|
| **Unit** | Vitest / Jest | Pure functions, custom hooks, utility logic | Many (fast, cheap) |
| **Component** | Testing Library | Component renders correctly, responds to user events, shows correct state | Many |
| **Integration** | Testing Library + MSW | Feature modules with mocked API, multi-component interactions | Moderate |
| **E2E** | Playwright / Cypress | Critical user journeys through the real UI | Few (slow, fragile) |

**Testing Principles:**
- Test behavior, not implementation: "when user clicks submit, order is created" not "when button is clicked, handleSubmit is called"
- Use Testing Library queries that reflect accessibility: `getByRole`, `getByLabelText`, `getByText` — not `getByTestId` or CSS selectors
- Mock at the network level (MSW) not the module level — tests exercise more real code
- Each test should be independent — no shared state between tests, no test ordering dependencies
- Write the test first when fixing a bug — prove the fix works, prevent regression

**What NOT to Test:**
- Third-party library internals (don't test that React renders, test what your component renders)
- Exact CSS values or pixel positions — fragile and low value
- Implementation details (internal state shape, private methods, render count)

**When to Use:** From the first feature. Testing cost increases exponentially when added after the fact.

**Anti-patterns:**
- **Snapshot Overuse**: snapshot testing entire page trees — breaks on every UI change, provides no meaningful assertion
- **Testing Implementation**: asserting on internal state, private methods, or render count — tests break on refactors that don't change behavior
- **No Mocking Boundary**: tests call real APIs — slow, flaky, dependent on external services
- **E2E for Everything**: running full E2E tests for every edge case — slow test suite that nobody runs

This compendium provides the architectural foundation for frontend development within the PRAXIS framework, ensuring implementing agents make consistent, well-reasoned decisions for UI architecture, state management, accessibility, and performance.
