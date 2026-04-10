# Frontend Architecture Styles

> Comprehensive catalog of frontend architecture styles with consistent analysis.
> Referenced by: Architect agent (JIT via knowledge-base.md).
> For frontend implementation patterns, see frontend-architecture.md (§7.1-7.10).

---

## §10.1: MVC (Model-View-Controller)

**What It Is:** The original UI architecture pattern, separating an application into three interconnected components. Originated at Xerox PARC (1979) with Smalltalk. The Model holds data and business logic, the View renders the UI, and the Controller handles user input and mediates between Model and View.

**Components & Structure:**

```
         User Input
              │
              ▼
       ┌────────────┐
       │ Controller  │ ── updates ──▶ ┌────────┐
       └────────────┘                 │ Model   │
              ▲                       └────┬───┘
              │                            │ notifies
       ┌──────┴─────┐                     │
       │   View      │◀── reads ──────────┘
       └────────────┘
```

**How It Works:** User interacts with the View → Controller receives the input → Controller updates the Model → Model notifies the View → View re-renders with new data.

**Modern Relevance:** MVC remains relevant in server-side frameworks (Django, Rails, ASP.NET MVC, Spring MVC). In frontend SPA frameworks, it evolved into MVVM (§10.3) and component-based architectures (§7.1).

**Trade-offs:**
- (+) Clear separation of concerns — UI, logic, and data are independent
- (+) Well-understood — decades of literature and tooling support
- (+) Multiple Views can share the same Model
- (-) In large apps, Controllers become bloated ("Fat Controller" anti-pattern)
- (-) Bidirectional data flow between Model and View can create complex update chains
- (-) Less natural for highly interactive, component-based UIs

**Anti-patterns:**
- **Fat Controller:** Controller containing business logic that belongs in the Model
- **View-Model coupling:** View directly modifying Model state, bypassing Controller

---

## §10.2: MVP (Model-View-Presenter)

**What It Is:** Evolution of MVC where the Presenter replaces the Controller and takes full responsibility for presentation logic. The View is passive — it only renders what the Presenter tells it to render and forwards all user events to the Presenter.

**Key Difference from MVC:** In MVC, the View can read directly from the Model. In MVP, the View knows nothing about the Model — the Presenter mediates completely. This makes the View trivially testable (it's just a rendering surface).

**Components & Structure:**

```
┌──────────┐    user events     ┌───────────┐     updates     ┌────────┐
│   View    │──────────────────▶│ Presenter  │───────────────▶│  Model  │
│ (passive) │◀──────────────────│ (all logic)│◀───────────────│         │
└──────────┘    render data     └───────────┘     data         └────────┘
```

**Trade-offs:**
- (+) View is completely passive — easily replaced or mocked in tests
- (+) Presenter is testable without rendering a real UI
- (-) One Presenter per View creates a lot of Presenter classes
- (-) Complex Views require complex Presenters

**When to Use:** When you need maximum testability of presentation logic, or when the View is a thin wrapper (e.g., Android Activities before Jetpack Compose).

---

## §10.3: MVVM (Model-View-ViewModel)

**What It Is:** The UI pattern that powers modern reactive frameworks. The ViewModel exposes observable data and commands that the View binds to declaratively. When the ViewModel's data changes, the View updates automatically. Popularized by Microsoft (WPF, 2005), adopted massively by Angular, Vue, SwiftUI, and Jetpack Compose.

**Components & Structure:**

```
┌──────────┐    data binding     ┌─────────────┐    updates    ┌────────┐
│   View    │◀══════════════════▶│  ViewModel   │─────────────▶│  Model  │
│ (template)│    (2-way or 1-way)│  (reactive)  │◀─────────────│         │
└──────────┘                     └─────────────┘    data        └────────┘
```

**How It Works:** The ViewModel exposes reactive properties (observables, refs, signals). The View subscribes to these through data binding. When the user interacts, the binding updates the ViewModel. When the ViewModel changes, the View re-renders automatically.

**Modern Adoption:**
- **Vue.js:** `ref()`, `reactive()`, two-way `v-model` binding — pure MVVM
- **Angular:** `@Component` with template binding, two-way `[(ngModel)]` — MVVM inspired
- **React:** Not MVVM exactly, but custom hooks serve as ViewModels for components

**Trade-offs:**
- (+) Declarative binding eliminates manual DOM manipulation
- (+) ViewModel is testable without a real UI
- (+) Reactive updates are automatic — no manual state synchronization
- (-) Two-way binding can create hard-to-trace update cycles in complex forms
- (-) Framework-specific binding syntax creates a learning curve

**Anti-patterns:**
- **Fat ViewModel:** ViewModel doing API calls, routing, and complex logic — should delegate to services

---

## §10.4: Flux / Redux Architecture

**What It Is:** Unidirectional data flow architecture for managing application state. Developed by Facebook (2014) to solve the cascading update problem in MVC-like architectures. Redux (2015) is the most popular implementation.

**Components & Structure:**

```
┌────────┐    dispatch    ┌──────────┐    new state    ┌────────┐    render    ┌──────┐
│ Action  │──────────────▶│ Reducer   │───────────────▶│ Store   │────────────▶│ View  │
└────────┘                └──────────┘                 └────────┘             └──┬───┘
     ▲                                                                          │
     └──────────────────── user interaction ────────────────────────────────────┘
```

**How It Works:**
1. User interaction triggers an **Action** (plain object: `{ type: 'ADD_TODO', payload: 'Buy milk' }`)
2. The **Reducer** (pure function) takes current state + action and returns new state
3. The **Store** holds the single state tree and notifies all subscribers
4. The **View** re-renders with the new state

**The Three Principles:**
1. Single source of truth (one store)
2. State is read-only (only changed through actions)
3. Changes made with pure functions (reducers)

**Trade-offs:**
- (+) Predictable state changes — every mutation is traceable through actions
- (+) Time-travel debugging — replay actions to reproduce bugs
- (+) State is serializable — easy to persist, hydrate, and share
- (-) Significant boilerplate: actions, action types, reducers, selectors
- (-) Overkill for simple applications — adds complexity to trivial state
- (-) Global store encourages putting all state globally (see State Management Decision Tree §7.2)

**Modern Evolution:** Redux Toolkit (RTK) reduces boilerplate significantly. Zustand, Jotai, and Recoil offer lighter alternatives with similar unidirectional flow. See §7.2 for when to use which.

**Anti-patterns:**
- **Everything in the store:** putting form field values, UI toggle states, and hover states in Redux
- **Side effects in reducers:** API calls, localStorage writes in reducer functions — use middleware

---

## §10.5: Atomic Design

**What It Is:** A methodology for creating design systems organized into five hierarchical levels, inspired by chemistry. Introduced by Brad Frost (2013). It provides a mental model for building component libraries from small, reusable pieces.

**Components & Structure:**

```
┌─────────────────────────────────────────────┐
│  Pages        — specific instances           │
│  ┌─────────────────────────────────────────┐ │
│  │  Templates   — page-level layouts        │ │
│  │  ┌─────────────────────────────────────┐ │ │
│  │  │  Organisms  — complex components     │ │ │
│  │  │  ┌─────────────────────────────────┐ │ │ │
│  │  │  │  Molecules — small groups        │ │ │ │
│  │  │  │  ┌─────────────────────────────┐ │ │ │ │
│  │  │  │  │  Atoms   — basic elements    │ │ │ │ │
│  │  │  │  └─────────────────────────────┘ │ │ │ │
│  │  │  └─────────────────────────────────┘ │ │ │
│  │  └─────────────────────────────────────┘ │ │
│  └─────────────────────────────────────────┘ │
└─────────────────────────────────────────────┘
```

| Level | Description | Examples |
|-------|-------------|----------|
| **Atoms** | Basic HTML elements, unsplittable | Button, Input, Label, Icon, Avatar |
| **Molecules** | Simple groups of atoms functioning together | SearchBar (Input + Button), FormField (Label + Input + Error) |
| **Organisms** | Complex components composed of molecules and atoms | Header (Logo + Nav + SearchBar), ProductCard (Image + Title + Price + Button) |
| **Templates** | Page-level layouts defining content structure | DashboardLayout (Sidebar + Header + Content area) |
| **Pages** | Specific instances of templates with real data | HomeDashboard (DashboardLayout with user's actual data) |

**Trade-offs:**
- (+) Creates a shared vocabulary between design and development teams
- (+) Promotes reusability: atoms used across many molecules, molecules across organisms
- (+) Natural fit for Storybook and design system documentation
- (-) The chemistry metaphor can feel forced — what's an "organism" vs a "molecule" is often subjective
- (-) Some components don't fit neatly into one level
- (-) Can lead to over-decomposition — creating atoms for every tiny element

**How It Relates to §7.1:** The Component Architecture in §7.1 uses a pragmatic classification (Page/Feature/UI/Layout) that maps roughly to Atomic Design but with clearer implementation boundaries.

---

## §10.6: Micro-Frontends

**What It Is:** Extending microservices to the frontend — the web application is composed of independent, separately deployable frontend modules owned by different teams. Each micro-frontend can use a different framework, is developed autonomously, and is composed at build-time or run-time.

**Composition Strategies:**

| Strategy | How | Trade-offs |
|----------|-----|------------|
| **Build-time (npm)** | Each micro-frontend published as an npm package, composed during build | (+) Simple, familiar; (-) All must deploy together |
| **Run-time (Module Federation)** | Webpack Module Federation loads remotes dynamically at runtime | (+) Independent deployment; (-) Webpack-specific, shared dependency management |
| **Run-time (iframes)** | Each micro-frontend in its own iframe | (+) Complete isolation; (-) Poor UX (size, scrolling), limited inter-app communication |
| **Server-side (SSI/ESI)** | Server composes HTML fragments from different services | (+) SEO-friendly; (-) Limited interactivity, complex routing |

**Ideal Use Cases:**
- Large organizations with multiple teams owning different product areas
- Legacy modernization — replace parts of a monolith frontend incrementally
- E-commerce: product pages by one team, checkout by another, recommendations by a third

**When NOT to Use:**
- Small teams (1-3 developers) — overhead far exceeds benefits
- Applications requiring tight UX integration with shared state
- Projects where consistent UX is critical and hard to enforce across teams

**Trade-offs:**
- (+) Teams deploy independently — no coordination needed
- (+) Each team can choose the best framework for their needs
- (+) Failure isolation — basket crashing doesn't crash product pages
- (-) UX consistency is hard to maintain across teams (shared design system is essential)
- (-) Shared state and inter-app communication are complex
- (-) Initial page load may be slower (multiple bundles)
- (-) Duplicate dependencies unless carefully managed

**Anti-patterns:**
- **Nano-frontends:** splitting too fine-grained — a button is not a micro-frontend
- **Coupled micro-frontends:** frontends that share state or must deploy together — distributed monolith

---

## §10.7: Islands Architecture

**What It Is:** A web architecture where the page is mostly static HTML with isolated "islands" of interactivity that hydrate independently. The surrounding HTML renders on the server and is sent as-is; only the interactive components ship JavaScript.

**Components & Structure:**

```
┌────────────────────────────────────────────────┐
│  Static HTML (server-rendered, no JS)           │
│  ┌─────────┐              ┌─────────┐          │
│  │ Island A │              │ Island B │          │
│  │ (React)  │              │ (Svelte) │          │
│  │ hydrated │              │ hydrated │          │
│  └─────────┘              └─────────┘          │
│                                                  │
│  Static HTML content continues...                │
│  ┌─────────┐                                     │
│  │ Island C │                                     │
│  │ (Vue)    │                                     │
│  └─────────┘                                     │
└────────────────────────────────────────────────┘
```

**How It Works:** The server renders static HTML for the full page. Interactive components are marked as "islands." Only those islands ship JavaScript and hydrate independently. The rest of the page has zero JS overhead.

**Ideal Use Cases:**
- Content-heavy sites with pockets of interactivity (blogs, docs, marketing sites)
- Sites where performance (Core Web Vitals) is critical
- Projects using Astro (the framework that popularized this pattern)

**When NOT to Use:**
- Highly interactive applications (dashboards, editors, design tools) where most of the page is interactive
- SPAs with complex client-side routing and state

**Trade-offs:**
- (+) Minimal JavaScript shipped — excellent Core Web Vitals
- (+) Each island can use a different framework
- (+) SEO-friendly by default (server-rendered HTML)
- (-) Not suitable for highly interactive apps
- (-) Inter-island communication requires careful design
- (-) Limited framework support (Astro is the primary framework)

---

## §10.8: SSR vs CSR vs SSG

**What It Is:** Three rendering strategies that determine where and when HTML is generated. This is an architectural decision that affects performance, SEO, developer experience, and infrastructure.

| Strategy | Where HTML is Generated | When | JavaScript Required |
|----------|------------------------|------|---------------------|
| **SSR** (Server-Side Rendering) | Server | On each request | Yes (hydration) |
| **CSR** (Client-Side Rendering) | Browser | After JS loads | Yes (full app) |
| **SSG** (Static Site Generation) | Build server | At build time | Optional |

**CSR (Client-Side Rendering):**
- Browser downloads a minimal HTML shell, then JavaScript builds the entire UI
- (+) Rich interactivity, SPA-like experience, simple infrastructure (CDN)
- (-) Slow initial load (blank page until JS downloads), poor SEO without workarounds

**SSR (Server-Side Rendering):**
- Server renders full HTML per request, browser hydrates with JS for interactivity
- (+) Fast First Contentful Paint, good SEO, works with dynamic data
- (-) Server required for every request, TTFB depends on server performance

**SSG (Static Site Generation):**
- All pages pre-rendered at build time as static HTML files
- (+) Fastest possible load (CDN-served static files), excellent SEO, zero server cost
- (-) Rebuild required for content changes, not suitable for highly dynamic data

**Hybrid approaches:** Modern frameworks (Next.js, Nuxt, SvelteKit) support mixing strategies per route. Use SSG for marketing pages, SSR for user dashboards, and CSR for interactive widgets.

**Decision guidance:**

| Content Type | Recommended Strategy |
|-------------|---------------------|
| Marketing/landing pages | SSG |
| Blog/documentation | SSG (or SSG with ISR) |
| E-commerce product pages | SSR or SSG with ISR |
| User dashboards | SSR or CSR |
| Admin panels | CSR |
| Real-time collaborative tools | CSR |

---

## §10.9: Progressive Web Apps (PWA)

**What It Is:** Web applications that use Service Workers, Web App Manifests, and modern web APIs to deliver app-like experiences: offline support, push notifications, home screen installation, and background sync. PWA is not a framework — it's a set of capabilities applied to any web application.

**Key Technologies:**

| Technology | Purpose |
|-----------|---------|
| **Service Worker** | Background script for caching, offline support, push notifications |
| **Web App Manifest** | JSON file defining app name, icons, theme, display mode for installability |
| **Cache API** | Programmatic control of cached responses |
| **Background Sync** | Queue actions while offline, replay when online |
| **Push API** | Receive push notifications even when the app is closed |

**Caching Strategies:**

| Strategy | Description | Use For |
|----------|------------|---------|
| **Cache First** | Serve from cache, fallback to network | Static assets, fonts, images |
| **Network First** | Try network, fallback to cache | API data, user-specific content |
| **Stale While Revalidate** | Serve cache immediately, update cache in background | Content that changes occasionally |

**Ideal Use Cases:**
- Applications serving users with unreliable connectivity
- E-commerce that benefits from home screen installation (higher engagement)
- Content apps (news, social, productivity) where offline access adds value

**When NOT to Use:**
- Applications requiring access to native APIs not available in the browser (advanced Bluetooth, NFC, telephony)
- Applications where offline functionality is meaningless (real-time collaboration, live streaming)
- Internal enterprise tools where installation via app stores is preferred

**Trade-offs:**
- (+) Single codebase for web and installable app — no separate native builds
- (+) Instant loading after first visit (cached assets)
- (+) Offline support without native app complexity
- (-) Limited native API access compared to true native apps
- (-) iOS Safari has limited PWA support (no push notifications until recently, limited background sync)
- (-) Users may not understand what "install this app" means from a browser

---

## §10.10: Frontend Architecture Selection Decision Matrix

| Characteristic | Recommended Style | Reference |
|---------------|-------------------|-----------|
| Content-heavy site, minimal interactivity | Islands + SSG | §10.7, §10.8 |
| Marketing/blog + interactive sections | Islands or SSG + CSR islands | §10.7, §10.8 |
| Single-page application, rich interactivity | CSR + Component Architecture | §10.8, §7.1 |
| E-commerce with SEO requirements | SSR/SSG + Component Architecture | §10.8, §7.1 |
| Large organization, multiple frontend teams | Micro-Frontends | §10.6 |
| Design system needed, shared components | Atomic Design + Component Architecture | §10.5, §7.1 |
| Complex state, data-heavy dashboards | MVVM/Flux + Component Architecture | §10.3, §10.4, §7.1 |
| Offline-capable, installable | PWA on top of any above strategy | §10.9 |
| Mobile-first with web | PWA or React Native/Flutter (outside scope) | §10.9 |

**Default recommendation:** Component Architecture (§7.1) with SSR/CSR per route (§10.8) is the modern standard. Choose Atomic Design (§10.5) when building a design system. Add PWA capabilities (§10.9) when offline or installability matters.
