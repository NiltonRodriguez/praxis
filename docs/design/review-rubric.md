# Design — The 5R Review Rubric

**Status: designed, not built.** What a reviewer does on top of the deterministic floor, and only
what the floor cannot reach. Five pillars, mandatory verified evidence, an adversarial refutation
pass, and intensity that scales with criticality without ever dropping a gate.

The floor itself — test layers, toolchain profile, computed maintainability, gate states — is
[`guardrails.md`](guardrails.md). Read that first: this document assumes its three gate states and
its reason-code taxonomy.

---

## Why

Phase 9 was an unstructured pass with an ad-hoc list of dimensions that had grown to eleven, plus a
duplicate: `/review:observability` existed both as a 50-line command **and** as the eighth
dimension of `code-reviewer`. A list is not a criterion, and a list that duplicates itself is not
even a list.

Two things follow from that. Review needs a rubric with a coherent question per pillar rather than
an inventory. And it needs a stated boundary against the floor, or it will keep paying model tokens
to restate what a linter already reported.

> *"Gates are the FLOOR, not the review. Your value is in the CODE defects the tools do NOT
> detect. Do not repeat a gate result as a finding unless you add root cause read in the code."*

That is the deterministic-engine thesis restated as a review criterion — what a tool can compute, a
tool computes; the model is reserved for what requires reading. Adopting it aligns Phase 9 with the
rest of the architecture instead of leaving it as a diffuse "review this" pass.

---

## Output structure

Fixed, so that reviews are comparable across cycles and reviewers:

```
§1 Gates       — deterministic, from the engine: pass | fail | report | skipped_env
§2 Pillars     — verdict per pillar WITH file:line evidence
§3 Findings    — 🔴/🟡/🔵 with file:line, ref and actionable remediation
§4 Verification— what was attempted to refute, and what was discarded
§5 Size and notes
```

**§3 is allowed to be empty.** That has to be stated explicitly, because the failure mode of a
fixed structure is filling sections for their own sake. An empty §3 alongside a §2 that says what
was examined is a legitimate — and informative — result.

---

## The five pillars

4R (Risk · Readability · Reliability · Resilience) plus **Architecture as pillar ①**. The original
4R covers no dependency direction and no layer leakage, which is precisely where agent-generated
code fails most and where tools see least: both are properties of the whole graph rather than of
any one file, so a per-file linter is structurally unable to see them.

| # | Pillar | Evaluates | Owner |
|---|---|---|---|
| ① | **Architecture** | Module boundaries, dependency **direction**, inversion over abstractions and not over concrete types, no cycles, layers that do not leak, the change respects the existing contract. **Never skipped** | `code-reviewer` |
| ② | **Risk** | Secrets, sensitive data in logs, validation at trust boundaries, parameterised queries, authn/authz, errors that do not leak internals. OWASP classes. **High/critical vulnerable dependencies are 🔴** | `security-reviewer` |
| ③ | **Readability** | Intent-revealing names, single responsibility, comments that explain *why*, public API documented, no duplication, bounded complexity | `code-reviewer` |
| ④ | **Reliability** | Happy path + boundaries + error, **meaningful assertions and not just line coverage**, is the new behaviour actually asserted?, correctness: off-by-one, `None`/empty, races | `code-reviewer` |
| ⑤ | **Resilience** | Timeouts, pagination, resource release, domain errors mapped to the right code (4xx on invalid input, not 500), audit trails. Flag designs that *prevent* the required resilience, not those that merely defer it | `code-reviewer` |
| ✳ | **Consistency** | Cross-cutting. Any language, API, value or pattern applied **differently** within the change or against its surroundings, *even when each case is valid on its own* | `code-reviewer` |

Documentation stops being its own dimension and returns to ③, which is where 4R puts it and where
it belongs: an undocumented public API is a readability defect, not a separate category. The same
consolidation removes the `/review:observability` duplicate, which becomes `quality-reviewer`'s.

### Ownership across three reviewers

| Agent | Pillars | Gates |
|---|---|---|
| `code-reviewer` | ① Architecture · ③ Readability · ④ Reliability · ⑤ Resilience · ✳ Consistency · canvas-code sync | 7 and 9 |
| `security-reviewer` | ② Risk, in depth: OWASP/NIST domains + **mandatory dependency scanning** | 9 |
| `quality-reviewer` | Cross-cutting concerns outside 5R: efficiency/green · observability · accessibility | 9 |

Splitting the reviewer is what keeps the consolidation honest. Merging accessibility and
documentation into `code-reviewer` left it at eleven dimensions; adding maintainability would have
made twelve. **A reviewer with twelve dimensions is exactly the ambiguity the consolidation exists
to remove.** Three agents with one coherent question each is fewer moving parts than one agent with
a checklist, even though it is the same head count.

### Severity

- 🔴 **critical** — security vulnerability, high/critical vulnerable dependency, hard gate in
  `fail`, architectural boundary violation (wrong dependency direction), or no tests on a critical
  path.
- 🟡 **must fix** — pattern/SOLID violation or smell, complexity or duplication over limit, weak
  assertions, missing resilience control, low/medium vulnerable dependency, **measured** coverage
  below threshold.
- 🔵 **nit** — style and naming polish, benign documentation gaps, minor readability.

---

## Two things always run

**Dependency scanning and architecture reasoning are never skipped.** Not by tier, not by the
adaptive execution plan, not by any enforcement mode. This is the explicit exception to
"everything is opt-in", and it is narrow on purpose: two items, both cheap, both covering failure
modes that stay invisible until they are expensive to fix.

---

## Four anti-hallucination mechanisms

The part of the rubric with the most value, and the one PRAXIS covers not at all today.

1. **Mandatory evidence.** Every finding carries a real `file:line`, **verified by reading the
   file before citing it**. No confirmed location, no finding. Reason code
   `FINDING_WITHOUT_EVIDENCE`.
2. **Adversarial refutation pass.** Every 🔴/🟡 is attempted to be **refuted** by re-reading the
   code; anything unconfirmed is discarded and reported in §4. *"A finding without real evidence
   is worse than none; do not invent findings to fill space."*
3. **No adjective verdicts.** A clean pillar is not dispatched with "impeccable": state **what was
   reviewed** and why it is sound. Same principle the README now follows — describe the mechanism,
   never adjective the quality — applied to review output.
4. **Impartial judge: the reviewing model differs from the model that wrote the code.**
   Configurable in the adapter. This complements the three test layers: there we separated *who
   writes which test*, here we separate *who judges from who produced*.

Mechanisms 1 and 2 are worth more than the other two combined, because a review that fabricates is
worse than no review: it consumes the trust that a real finding would need.

### Review reason codes

| Code | Gate | Meaning |
|---|---|---|
| `FINDING_WITHOUT_EVIDENCE` | 9 | A finding without a `file:line` verified by reading |
| `CRITICAL_OR_HIGH_FINDINGS` | 9 | *(existing)* `blocking_findings > 0` |

---

## Intensity by criticality

A parameter of `/review`, not a new agent. This replaces the vaguer "criticality-based audit
sampling" that was deferred to post-MVP for lack of a concrete definition.

| Level | Scope |
|---|---|
| `low` | Gates only + spot verification |
| `medium` | Full 5R, focused on risk areas |
| `high` | Deep 5R + threat modelling |
| `max` | + security audit, architecture review, profiling |

**Proportionality with one limit: no gate is dropped at any level.** Intensity modulates the
model's work, never the deterministic floor. The chosen level is recorded in telemetry
(`praxis.review_intensity`), because a habitual `low` would quietly hollow out Phase 9 and no
single review would show it.

---

## On MITRE, and on Sonar

- **ATLAS — yes, and it is cheap.** It is ATT&CK for AI systems: concrete adversarial techniques
  with real cases. It complements what we have exactly — OWASP LLM and Agentic give the *risk
  categories*, ATLAS gives the *techniques*. It enters as a mapping column in
  `_praxis/guidelines/agentic-security-guidelines.md` and as threat-modelling input in Phase 4,
  **not** as a code-review dimension. New files: none. And it applies reflexively: PRAXIS builds
  agentic systems and is one.
- **ATT&CK — no.** It describes how an adversary operates across networks and hosts, not code
  defects. Wrong altitude for Phase 9, and a large knowledge surface for little review value.
- **D3FEND — no, for now.** Countermeasure vocabulary mapped to ATT&CK; without ATT&CK inside, it
  is orphaned.

**Sonar, when a project has it**, is one more deterministic gate: its Quality Gate goes in §1, and
a failing gate is never left blind — the failing conditions (metric · actual vs threshold) and the
BLOCKER/CRITICAL issues touching changed lines are raised to §3, each with `file:line` and the rule
as `ref`; the rest is summarised by count. Sonar issues are deterministic evidence and are treated
like any other gate — they are the floor, not bulk-copied into §3. Unconfigured: `skipped_env`.

---

## Decisions

### D-0011 · Review is structured by the 5R rubric; gates are the floor — accepted · 2026-08-06
**Context** — Phase 9 was an unstructured pass with an ad-hoc list of dimensions grown to eleven,
including a duplicate (`/review:observability` as both a command and a `code-reviewer` dimension).
A list is not a criterion.
**Decision** — adopt 4R plus Architecture as pillar ①, with Consistency cross-cutting, and the
fixed §1–§5 output. A gate result is not repeated as a finding unless root cause read in the code
is added. Ownership splits across `code-reviewer`, `security-reviewer` and `quality-reviewer`.
**Rejected** — keeping the dimension list and adding maintainability to it, reaching twelve
dimensions in one agent: exactly the ambiguity the surface consolidation exists to remove.
**Consequences** — review output becomes comparable across cycles and reviewers, and the model
stops paying to restate tools. Against it: a fixed structure encourages filling sections for their
own sake, which is why §3 must be explicitly allowed to be empty.

### D-0012 · Dependency scanning and architecture reasoning never skip — accepted · 2026-08-06
**Context** — everything else in the framework is opt-in or tier-dependent, and both of these fail
silently until they are expensive: a vulnerable transitive dependency and an inverted dependency
are invisible right up to the point where they are structural.
**Decision** — neither can be disabled by tier, execution plan or enforcement mode. They are the
explicit exception to opt-in.
**Rejected** — making them tier-dependent for consistency with the rest: consistency is not worth
the failure mode, and both are cheap at any tier.
**Consequences** — a known class of expensive defect cannot escape by configuration. Against it:
the framework now has an exception to its own general rule, which must be documented wherever
opt-in is described or it will read as an inconsistency.

### D-0013 · Findings require verified evidence and survive a refutation pass — accepted · 2026-08-06
**Context** — a model asked to review will produce findings whether or not any exist. A fabricated
finding is worse than none: it spends the trust a real finding needs.
**Decision** — every finding carries a `file:line` verified by reading the file; every 🔴/🟡 is
then attempted to be refuted, and whatever is not confirmed is discarded and reported in §4. Clean
pillars state what was reviewed instead of asserting quality. `FINDING_WITHOUT_EVIDENCE`.
**Rejected** — a confidence score per finding: it lets a low-confidence fabrication remain in the
report, moving the judgement to the reader instead of removing it.
**Consequences** — findings become auditable, and a clean review is a legible outcome rather than a
suspicious one. Against it: review costs more — the refutation pass re-reads code — and some real
findings will be discarded when the refutation is wrong.

### D-0014 · The reviewing model differs from the authoring model — accepted · 2026-08-06
**Context** — a model reviewing its own output shares its blind spots and its rationalisations.
**Decision** — the adapter configures a different model for review than for authoring.
**Rejected** — a different agent on the same model: role prompts do not remove a model's
systematic blind spots, only its stated intent.
**Consequences** — it complements the three test layers by separating judgement from production.
Against it: it requires two model configurations, so single-model environments lose the property
and must be able to say so rather than pretend otherwise.

### D-0015 · Review intensity scales with criticality; no gate is ever dropped — accepted · 2026-08-06
**Context** — uniform-depth review is either too expensive everywhere or too shallow on auth and
data paths. "Criticality-based audit sampling" was deferred for lack of a concrete definition.
**Decision** — `low`/`medium`/`high`/`max` as a `/review` parameter modulating only the model's
work. The deterministic floor is identical at all four, and the level is recorded in telemetry.
**Rejected** — sampling, i.e. reviewing a subset of changes: it makes coverage of the review itself
probabilistic, which is the wrong property for a quality gate.
**Consequences** — depth becomes a deliberate choice with a floor that cannot be traded away.
Against it: choosing the level is a judgement, and a habitual `low` would quietly hollow out
Phase 9 — visible only in aggregate, which is why it is recorded.

### D-0016 · MITRE ATLAS yes; ATT&CK and D3FEND no — accepted · 2026-08-06
**Context** — OWASP LLM and Agentic give risk categories but not adversarial techniques, and the
framework builds agentic systems.
**Decision** — map OWASP Agentic risks to ATLAS techniques inside
`agentic-security-guidelines.md`, and use ATLAS as Phase 4 threat-modelling input. No new file. No
ATT&CK, no D3FEND.
**Rejected** — adopting the MITRE family wholesale: ATT&CK describes network and host adversary
behaviour, which is the wrong altitude for code review, and D3FEND is countermeasure vocabulary
mapped to ATT&CK, so without it there is nothing to map to.
**Consequences** — threat modelling gains concrete techniques for a low cost, with no new surface.
Against it: ATLAS evolves, so the mapping column is maintenance the framework has taken on and must
date-stamp.

---

## Related

- [`guardrails.md`](guardrails.md) — the deterministic floor this sits on
- [`observability.md`](observability.md) — findings, intensity and judge model in telemetry
- [`harness-adapters.md`](harness-adapters.md) — where the judge model is configured
- [`../agents-and-commands.md`](../agents-and-commands.md) — the three reviewers
- [`../decisions.md`](../decisions.md) — global decision index
