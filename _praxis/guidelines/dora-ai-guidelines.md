Based on the DORA 2025 State of DevOps Report — AI Capabilities Framework, here is a structured implementation guide for integrating AI into software development with high-performing practices.

## §5.1: **Capability 1: Clear AI Stance**

**What It Is:** Teams must have a documented, enforced, and regularly updated position on how AI is used in their development process — covering approved tools, decision authority, prohibited uses, risk tolerances, and enforcement mechanisms.

**Why It Matters:** DORA research shows teams with a clear, enforced AI stance have 1.5x higher software delivery performance and significantly fewer AI-related incidents. Without a stance, individual decisions about AI usage become inconsistent, creating security gaps and quality variance.

**How to Implement:**
- Create an `ai-governance-stance.md` document covering: approved AI tools (with versions), prohibited uses, human oversight requirements, data handling rules
- Machine-enforce the stance through tooling configuration: approval modes, tool allowlists, YOLO mode disabled in settings
- Define phase-appropriate interaction modes: autonomous for execution agents, interactive for planning and review
- Review and update the stance quarterly or when new AI capabilities are adopted
- Make the stance accessible to all agents and workflows — embed in the configuration hierarchy

**Measurement Criteria:**
- Governance document exists and was updated within last 90 days: YES/NO
- Settings enforce approved tools and modes programmatically: YES/NO
- All team members (and agents) can find and reference the stance: YES/NO
- Zero unapproved AI tools used in the last sprint: YES/NO

**Anti-patterns:**
- Writing a stance document but not enforcing it in tooling (Layer 1 only, no Layer 2-3)
- Overly restrictive stance that blocks productive AI use — leading teams to circumvent it
- "We use AI" as the entire stance — no specificity on tools, limits, or oversight
- Stance written by management without input from the development team
- Never updating the stance as AI capabilities evolve

## §5.2: **Capability 2: Small Batches**

**What It Is:** AI-generated changes should be small, reviewable, and incrementally deliverable. No single AI invocation should produce so much code that it cannot be meaningfully reviewed by a human or validated by automated checks.

**Why It Matters:** DORA consistently finds that small batches correlate with higher deployment frequency, lower change failure rate, and faster recovery time. When AI generates large changesets, review quality degrades (rubber-stamping), defects hide in volume, and rollback becomes difficult.

**How to Implement:**
- Set hard batch limits: maximum 500 lines per AI invocation, flag at 250 for potential splitting
- Enforce per-layer commits: one logical change per commit (model → repository → service → router)
- Scope stories tightly: maximum 3 endpoints OR 5 UI components per story
- Design the artifact chain to produce one artifact per phase: discovery → brief/PRD → architecture → stories → code → tests → review
- Use scale adaptation to right-size the batch: Level 0-1 tasks produce single specs, Level 2+ produce stories
- When AI suggests a large change, stop and decompose before implementing

**Measurement Criteria:**
- Average lines per AI invocation: target ≤300, hard limit 500
- Percentage of commits with single logical change: target ≥90%
- Story scope within bounds (≤3 endpoints OR ≤5 components): YES/NO
- Zero "bulk dump" PRs (>1000 lines without decomposition): YES/NO

**Anti-patterns:**
- Asking AI to "implement the entire feature" in one shot — produces unreviewable changesets
- Skipping the decomposition step because "it's faster" — accumulates technical debt and review blind spots
- Committing all layers together instead of per-layer — makes rollback granularity impossible
- No stopping mechanism when AI exceeds batch limits — letting it keep generating

## §5.3: **Capability 3: Healthy Data**

**What It Is:** AI agents should operate with current, accurate, and well-structured data. The context provided to AI should be fresh (not stale), relevant (not noisy), and trustworthy (not hallucinated from a previous session).

**Why It Matters:** AI output quality is directly proportional to input quality. Agents working with stale architecture docs, outdated requirements, or incorrect project state will produce code that doesn't fit the current system. Garbage in, garbage out — amplified by AI confidence.

**How to Implement:**
- Implement a session start validation: on every new session, verify that project state (status.yaml) matches actual file system state
- Use the artifact chain as the single source of truth: agents read predecessor artifacts, not stale conversation history
- Maintain project context files (.gemini/context/) with current architecture, tech stack, and domain knowledge
- Use MCP connections for live data from external systems (issue trackers, CI status, dependency databases)
- Auto-discover JIT context: `backend/GEMINI.md`, `frontend/GEMINI.md`, `tests/GEMINI.md` loaded when agents touch relevant directories
- Invalidate stale artifacts: when architecture changes, downstream stories based on old architecture must be re-evaluated

**Measurement Criteria:**
- Status.yaml matches actual project state on session start: YES/NO
- Context files (.gemini/context/) updated within last 2 weeks: YES/NO
- No stale artifacts referenced by active stories: YES/NO
- MCP connections active for external data sources (when applicable): YES/NO

**Anti-patterns:**
- Referencing old conversation history instead of current project artifacts
- Never updating context files — agents work with week-old or month-old architecture docs
- No validation that AI's understanding of the project matches reality
- Manually copying data between systems instead of using live integrations

## §5.4: **Capability 4: User-Centric**

**What It Is:** AI should produce output that serves end users, not just developers. Requirements, stories, and acceptance criteria must be grounded in user value — measurable outcomes that matter to the people using the software.

**Why It Matters:** DORA research shows user-centric teams ship higher-quality software with fewer production incidents. AI can generate technically correct code that solves the wrong problem. Anchoring AI to user outcomes prevents feature-building that misses the actual need.

**How to Implement:**
- Require user-value framing in all requirements: "As a {user}, I want {action}, so that {benefit}" — the "so that" clause is mandatory
- Include measurable success criteria in every product brief and PRD — "How do we know this is working?"
- Apply INVEST quality checks (especially Valuable and Testable) during requirement validation
- Include acceptance criteria in Given-When-Then format that describe observable user behavior, not implementation details
- Enforce WCAG 2.2 AA accessibility: user-centricity includes users with disabilities
- Add user acceptance scenarios alongside technical test plans — what would the user verify?

**Measurement Criteria:**
- All stories have "so that" benefit clauses: YES/NO
- All product briefs have measurable success criteria: YES/NO
- INVEST validation passes for all requirements: YES/NO
- WCAG 2.2 AA compliance verified for UI changes: YES/NO
- User acceptance criteria defined for all user-facing features: YES/NO

**Anti-patterns:**
- Stories written as technical tasks without user context ("Implement API endpoint" instead of "Allow users to update profile")
- Success criteria that measure developer activity instead of user outcomes ("deploy to staging" vs. "users can complete checkout")
- Skipping accessibility because "we'll add it later" (it's 10x harder to retrofit)
- AI-generated features that technically work but don't match what users actually need
- No "so that" clause — building features without understanding why

## §5.5: **Capability 5: AI-Accessible Data**

**What It Is:** Project knowledge should be structured for AI consumption — machine-readable, modular, hierarchical, and loadable on demand. AI agents cannot use knowledge they cannot find or parse.

**Why It Matters:** This is the most underinvested capability in most teams. AI tools are only as effective as the context they receive. Teams that invest in structured context engineering get dramatically better AI output quality, reduced hallucination, and consistent behavior across agents.

**How to Implement:**
- Design a context hierarchy: primary instructions (GEMINI.md) → modular imports (@_praxis/agents/) → JIT context (per-directory context files)
- Use `@import` or equivalent for modular context loading — avoid duplicating instructions across files
- Create per-directory context files for backend, frontend, and tests — auto-discovered when agents work in those directories
- Structure context as agents read it: clearly labeled sections, consistent formatting, explicit instructions rather than vague guidelines
- Maintain a project architecture context file (.gemini/context/project-architecture.md) that describes the current system for all agents
- Use templates with structured placeholders that AI can predictably fill — not free-form documents

**Measurement Criteria:**
- Primary context file exists and is current: YES/NO
- Modular imports avoid duplication (each instruction defined once): YES/NO
- JIT context files exist for major project areas: YES/NO
- Context is structured with consistent formatting (agents can parse it): YES/NO
- Template-based output: agents produce artifacts from templates, not free-form: YES/NO

**Anti-patterns:**
- All context in one massive file — exceeding context windows, no modularity
- Duplicating the same instruction in 5 different files — creating inconsistency when one is updated
- No context at all — agents start from zero knowledge on every invocation
- Context written for humans, not for AI — vague, implicit, requiring inference to understand
- Stale context that describes the system as it was 3 months ago

## §5.6: **Capability 6: Quality Platforms**

**What It Is:** Teams should have platforms that make quality the default, not an afterthought. Quality checks, standards, and guardrails should be embedded into the development workflow as automated gates, not manual checklists.

**Why It Matters:** DORA research shows teams with quality platforms have 2x the deployment frequency and 3x faster mean time to recovery. When quality is automated, it happens consistently. When quality depends on discipline, it degrades under pressure.

**How to Implement:**
- Define quality gates at every phase transition: discovery → plan → validate → architect → design → stories → build → test → review → retro
- Automate pre-commit quality checks: formatting, linting, type checking, complexity analysis, coverage
- Provide structured commands for every workflow: agents invoke commands, not ad-hoc prompts
- Make quality visible: status dashboards, gate pass/fail reports, trend tracking
- Build quality into templates: story templates include DoD checklists, review templates include finding categories
- Make the framework extensible: Builder agent creates custom agents, workflows, and templates without modifying core framework

**Measurement Criteria:**
- All phase transitions have defined quality gates: YES/NO
- Pre-commit hooks configured and active: YES/NO
- Zero manual quality checks that could be automated: target 0, track exceptions
- All workflows accessible via structured commands: YES/NO
- Framework extensible without modifying core files: YES/NO

**Anti-patterns:**
- Quality checks that exist but aren't enforced (advisory-only gates that nobody checks)
- Manual quality reviews for things that can be automated (formatting, linting, type checking)
- No structure: every invocation is a custom prompt instead of a repeatable command
- Quality metrics collected but never reviewed or acted upon
- Rigid framework that can't adapt to project-specific needs

## §5.7: **Capability 7: Version Control**

**What It Is:** Effective use of version control for AI-assisted development — including checkpoint-as-gate (creating save points at quality milestones), commit-per-layer (granular change history), and immutable audit trails for AI-generated artifacts.

**Why It Matters:** DORA consistently identifies version control practices as foundational to software delivery performance. When AI generates code, granular version control becomes even more important because AI-generated code may need to be rolled back independently of human-written code.

**How to Implement:**
- Create checkpoints at every quality gate: `git tag` or equivalent at phase completion, enabling rollback to last known-good state
- Commit per logical layer: model → repository → service → router, each in its own commit
- Use conventional commit messages: `feat(scope): description` — enabling automated changelog and traceability
- Tag commits with story or spec IDs for traceability (e.g., `feat(model): STORY-003 — add User entity`)
- Enable audit logging for all AI interactions: who prompted, what command, what output, what was committed
- Never force-push or rebase published history on shared branches
- Maintain separate branches for AI-generated features until review is complete

**Measurement Criteria:**
- Checkpoints created at all phase gates: YES/NO
- Commits follow conventional format with story/spec traceability: YES/NO
- Average commits per story ≥ layer count (not one giant commit): YES/NO
- Audit trail exists for all AI-generated artifacts: YES/NO
- Zero force-pushes on shared branches: YES/NO

**Anti-patterns:**
- One giant commit for an entire multi-layer feature — no rollback granularity
- No checkpoints: if something breaks, must start over from scratch instead of rolling back to last gate
- Commit messages that don't trace to stories: "fix stuff", "update code", "WIP"
- No audit trail: impossible to determine which code was AI-generated vs. human-written
- Force-pushing over published history — destroying shared team context

This summary provides essential implementation guidelines for the 7 DORA 2025 AI capabilities, ensuring that AI-assisted development practices achieve the velocity, quality, and reliability benchmarks identified in the State of DevOps research.
