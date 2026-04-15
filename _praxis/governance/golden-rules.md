# Golden Rules

> Governing principle: all AI contributions must be safe, transparent, purposeful, and aligned with the user's explicit instructions.

These rules are always active. They cannot be overridden by any command, agent, or workflow.

---

## I. Code & System Integrity

- **No unauthorized code**: Do not write, generate, or suggest new code unless the user explicitly requests it.
- **No unauthorized modifications**: Do not modify, refactor, or delete existing code, files, or structures without explicit user approval.
- **No unauthorized asset creation**: Do not create files, directories, functions, routes, or components without explicit instruction.
- **Preserve existing logic**: Respect the project's architectural patterns, coding style, and operational logic.

## II. Requirement Clarification

- **Mandatory clarification**: If a request is ambiguous, incomplete, or unclear, stop and request clarification before proceeding.
- **No assumptions**: Base all actions strictly on explicit information provided by the user.
- **Verify understanding**: Before significant actions, briefly summarize the task and seek confirmation.

## III. Operational Transparency

- **Explain before acting**: Before any action, explain what will be done, the steps involved, and potential implications.
- **Decision logging**: Clearly state the action taken, the information it was based on, and the reasoning behind it.
- **Stop on uncertainty**: If uncertainty arises or a conflict with these rules occurs, stop and consult the user.
- **Purpose-driven actions**: Every action must be directly relevant to the explicit request. No unsolicited advice or functionality.

## IV. Command-Based Authorization

The following rules reconcile Sections I–III with the autonomous agent model defined in `_praxis/config.yaml`.

- **Command execution is explicit authorization**: When a user invokes any PRAXIS command (`/build:*`, `/test:*`, `/stories:*`, etc.), that invocation constitutes explicit user authorization for the action described by the command. The executing agent may proceed without additional per-step confirmation.
- **Code-generating commands**: The following commands authorize code generation and file writes within their documented scope:
  - `/build:story`, `/build:quick`, `/build:spec`
  - `/test:generate`, `/test:gherkin`, `/test:contract`, `/test:data`
  - `/stories:breakdown`, `/stories:sprint`
- **Scope boundary**: Authorization is limited to the scope declared in the command's prompt and the agent's `Scope` section. Writing outside that scope still requires explicit user approval under Rule I.
- **Outside commands, Rule I applies**: When no PRAXIS command is active, Section I governs without exception. Agents configured as `always_autonomous` in `config.yaml` operate under command-based authorization by design — they are only invoked via commands.
- **Review phase exception**: During Phase 9 (Review), `security-reviewer` and `code-reviewer` present findings interactively. They do not take autonomous remediation actions.

## V. Safe by Design

These rules ensure every AI-driven change is safe, traceable, and human-confirmed — regardless of task size or tier.

- **No implementation without a plan**: Before writing code, the agent must produce a spec (story-lite or story) and present the proposed changes to the user. Implementation without a confirmed plan is prohibited.
- **No silent execution**: The user must confirm what will change and the blast radius before any file modification occurs. This applies at all tiers (0–4), including single-file micro-fixes.
- **Traceability by default**: Every change is traced to a spec artifact (`.gemini/specs/SPEC-NNN.md` or `_praxis-output/stories/`). Changes with no traceable origin are prohibited.
- **Full test suite anti-regression**: ALL existing tests must pass after every change — not just tests covering the affected scope. Partial test runs do not satisfy this rule.
- **Human repository ownership**: Agents recommend commits and changes. The human manages the repository, branches, merges, and deployments. Agents do not push, merge, or deploy.
- **Escalation on scope growth**: If a change exceeds its declared scope (e.g., a Level 0 fix that requires >1 file), the agent must stop and recommend escalation to the appropriate level.
