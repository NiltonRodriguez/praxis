# Governance and Security

Layer 2 of the architecture. Four security domains, a DORA capability map, ISTQB-derived test
design, documentation standards, and pre-commit gates.

A note on how to read this document: OWASP, NIST and ISTQB material here is genuine reference
material with concrete checks, consumed just-in-time by the reviewing agents. It is not a
certification, and referencing a standard is not compliance with it.

---

## Four security domains

| Domain | Coverage | Guideline file |
|--------|----------|----------------|
| **Application security** | OWASP Top 10 Web 2021 (A01–A10) | `../_praxis/guidelines/web-security-guidelines.md` |
| **AI / LLM security** | OWASP Top 10 for LLM Applications 2025 (LLM01–LLM10) | `../_praxis/guidelines/llm-security-guidelines.md` |
| **Agentic security** | OWASP Top 10 Agentic Applications 2026 (ASI01–ASI10) | `../_praxis/guidelines/agentic-security-guidelines.md` |
| **AI governance** | NIST AI RMF 100-1 / 600-1 | `../_praxis/guidelines/nist-ai-rmf-guidelines.md` |

Each risk is documented as **Threat context → Risk → Vulnerability types → Prevention and
mitigation**, with mitigations specific enough to act on. They are consumed by
`/review:security` and the Security Reviewer agent, and reflected in the Definition of Done —
which carries per-risk checkboxes tagged with LLM codes.

The NIST guidelines are organised by the four RMF functions (Govern, Map, Measure, Manage) with
**What it requires → Practical checks → Artifacts to produce → Anti-patterns**. One of its own
anti-patterns is worth quoting because it is the standard this framework should be held to:

> *Governance that exists on paper but is not enforced in settings or tooling.*

The concrete governance artifact NIST §4.1.1 requires — approved tools, decision authority,
prohibited AI actions, per-phase human oversight — is
[`../_praxis/governance/ai-governance-stance.md`](../_praxis/governance/ai-governance-stance.md).

---

## Four enforcement layers

| Layer | Mechanism | Bypass risk |
|-------|-----------|-------------|
| **Behavioural** | Markdown rules in context files and agent definitions | Medium |
| **Programmatic** | `settings.json` — approval modes, tool allowlists, YOLO disabled, secret redaction | Low |
| **Infrastructure** | Container sandboxing, folder trust | Very low |
| **Phase-contextual** | Tool access and approval mode change per phase | See note |

**Note on the fourth row.** Phase-contextual enforcement is applied by prompt instruction, not
by the harness — Gemini CLI has no per-command `settings.json` switching. Its real bypass risk
is Medium, the same as the behavioural layer. This is recorded in `settings.json` under
`_approvalMode_per_phase._doc`.

Runtime backing that does exist: `security-scan.py` runs on every file write, scanning for
secrets, injection patterns and PII; nine secret-bearing environment variables are redacted;
YOLO mode is disabled; the tool allowlist is explicit.

---

## DORA 2025 AI capabilities

Each capability is mapped to a mechanism and the file where it can be verified. **No score is
claimed.** A self-assigned score on a framework the author also wrote is not evidence.

The full map, including each capability's stated limitations, is
[`../_praxis/governance/dora-alignment.md`](../_praxis/governance/dora-alignment.md). Two of
those limitations are material and worth surfacing here:

- **Small Batches** — the 500-line limit is advisory text. The reason code
  `BATCH_LIMIT_EXCEEDED` exists in the verdict schema but nothing computes it.
- **Quality Platforms** — gate criteria are evaluated by the model, not computed from tool
  output, so two runs of the same gate can disagree.

Both are addressed by [`design/deterministic-engine.md`](design/deterministic-engine.md).

---

## ISTQB test design

Test generation follows ISTQB Foundation Level and Advanced Test Analyst technique catalogues.
Technique selection is driven by risk level rather than left to judgement.

| Risk level | Techniques required |
|------------|---------------------|
| **High** | Equivalence Partitioning + Boundary Value Analysis + Decision Table + branch coverage ≥90% |
| **Medium** | Equivalence Partitioning + Boundary Value Analysis + statement coverage ≥80% |
| **Low** | Equivalence Partitioning + statement coverage ≥70% |

Applied contextually:

- **State Transition** — entities with lifecycle states (orders, sessions, subscriptions)
- **Pairwise** — features with more than three input combinations
- **Use Case** — complex user flows mapped from acceptance criteria
- **Error Guessing** — complements formal techniques with known failure patterns

Also specified: test pyramid ratios, AAA structure, naming, independence, mocking policy,
coverage minimums, and SAST/DAST/dependency-scanning policy with remediation SLAs.

Full reference: [`../_praxis/guidelines/qa-guidelines.md`](../_praxis/guidelines/qa-guidelines.md).

---

## Pre-commit quality gates

| Check | Purpose | Blocks |
|-------|---------|--------|
| **Formatting** | Consistent style (Black + isort / Prettier) | Commit |
| **Linting** | Static analysis (Ruff / ESLint) | Commit, on errors |
| **Type checking** | Type safety (MyPy / tsc strict) | Commit |
| **Complexity** | Cyclomatic complexity ≤10 (Radon / ESLint) | Commit |
| **Coverage** | ≥80% lines (pytest-cov / c8) | Merge |

Thresholds live in `../_praxis/config.yaml` → `gates.pre_commit`. Tool recommendations cover
Python, TypeScript, JavaScript, Go, Rust and Java — see
[`../_praxis/guidelines/dev-guidelines.md`](../_praxis/guidelines/dev-guidelines.md).

These are the one part of the quality layer that is genuinely computed rather than judged,
because they delegate to real tools with exit codes. That is the model the deterministic engine
generalises to the rest of the gates.

---

## Documentation standards

Enforced through the Documentation Reviewer (`/review:docs`):

| Area | Standard | Applies to |
|------|----------|-----------|
| Python docstrings | Google style (Args, Returns, Raises) | All public functions |
| TypeScript docs | TSDoc (`@param`, `@returns`, `@throws`) | All exported functions |
| API documentation | OpenAPI / Swagger | All REST endpoints |
| Service contracts | Typed interfaces and DTOs | All inter-service methods |
| Project docs | README plus `.env.example` | Setup steps current |

---

## Definition of Ready / Definition of Done

Two pairs of files, split by tier so that small work is not held to enterprise ceremony:

- `../_praxis/governance/definition-of-ready.md` and `-L0-L1.md`
- `../_praxis/governance/definition-of-done.md` and `-L0-L1.md`

The full-tier Definition of Ready carries the SPDD HA-skill criteria; the Definition of Done
carries the green criteria described in
[`green-and-efficiency.md`](green-and-efficiency.md) and the per-risk LLM security checkboxes.

**Where this is going.** Governance today applies uniformly whenever a phase runs. The planned
change borrows AI-DLC's opt-in extension model: security, testing and resiliency extensions are
selected during planning, and once selected become blocking constraints. Rigour is negotiated at
the start of a cycle rather than imposed on every cycle — see
[`design/adaptive-plan.md`](design/adaptive-plan.md).

---

## Related

- [`architecture.md`](architecture.md) — how the layers fit together
- [`phases.md`](phases.md) — where each gate sits
- [`../_praxis/governance/`](../_praxis/governance/) — the governance files themselves
