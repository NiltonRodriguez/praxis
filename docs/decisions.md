# Decisions

Why PRAXIS is the way it is. **Read this first** if you are trying to understand a design choice
rather than a mechanism — the design documents explain *what*; this explains *why*, and what was
rejected.

The framework requires ADRs of the projects it builds (`definition-of-done.md`) and had none of its
own. Decisions lived implicitly in prose, which meant that six months later nobody could tell a
decision from an accident.

---

## How this register works

**Decisions live next to the design they belong to**, in a `## Decisions` section at the end of
each document. This file holds the five that precede every design document and have nowhere else
to sit, plus the index of all of them.

A separate `adr/` directory was considered and rejected: it is structure for a scale that does not
exist, and a decision reads better beside the design it governs. One new file, not forty-five.

### The format

```markdown
### D-NNNN · {title} — accepted | proposed | partially-superseded | superseded · YYYY-MM-DD
**Context** — what forces the situation, with verifiable evidence.
**Decision** — what was decided, in the imperative.
**Rejected** — what else was considered and why not. *Mandatory.*
**Consequences** — what improves **and** what gets worse. *Both mandatory.*
**Superseded in part** — which clause died. *Only for `partially-superseded`.*
```

`Rejected` is mandatory because it is the only thing that stops a decision being re-litigated every
time someone finds it inconvenient. A decision with no rejected alternative did not record a
decision, it recorded a fact.

`Consequences` requires the negative side for the same reason the README declares limitations: **a
register that lists only benefits is advertising.**

### Immutability

Entries are **appended, never edited or deleted, and never inserted** out of order. A revised
decision is marked `superseded by D-NNNN` and stays. Numbering is global and continuous across
documents, so a cross-reference does not depend on remembering which file a decision lives in.

**A decision that settled two questions can lose one and keep the other.** Marking the whole entry
`superseded` then discards a clause still in force, and leaving it `accepted` publishes one that is
false — so the register would push whoever finds the drift towards the cheaper of two wrong
answers. `partially-superseded` is the third: the entry stays, names its successor, and **names the
clause it lost**. That last part is the condition, not a courtesy. "Partially" on its own is a
hedge, and a hedge is what a reader cannot act on.

`tools/check-docs.py` — later `engine doctor` — enforces this: no duplicate numbers, no gaps, four
non-empty fields per entry, a revised entry naming a successor that exists **and, when the revision
is partial, the clause it lost**, and the index below matching what is on disk with no missing
entries and no ghosts. The total entry count never decreases. That invariant gives the property of
an ADR directory without the directory.

What no check can do is make anyone mark a decision revised in the first place. That judgement is
the gate audit's, and it stays there.

---

## The five that precede everything

### D-0001 · Keep the name PRAXIS and drop the backronym — accepted · 2026-08-06
**Context** — PRAXIS was a backronym built on *Production-Ready AI eXecution*, and
production-readiness was never demonstrated. The name carried a claim the framework could not
support, which is the same defect as the self-assigned scores, embedded in the title.
**Decision** — keep the name, drop the expansion. πρᾶξις is *action informed by reflection, and
reflection informed by action* — which is what the Plan · Do · Check · Learn loop actually is, so
the name stops being a claim and starts being a description.
**Rejected** — renaming to METIS, CAIRN or ALLOY. A rename costs the repository, the history and
every external link, to solve a problem that deleting six words solves. METIS is reserved for a
different project — a code factory — where it fits better.
**Consequences** — the strongest thing the name asserts is now true, and no migration was needed.
Against it: readers who met the backronym will keep expanding it, so the definition has to lead the
README rather than sit in a footnote.

### D-0002 · No self-assigned scores anywhere in the repository — accepted · 2026-08-06
**Context** — the framework graded itself: DORA 9/10, *Safe by Design*, *Production-Ready*,
efficiency percentages. None was measured. The same figures were duplicated across four files, so
they reinforced each other and read like consensus.
**Decision** — every self-assigned figure is removed. A capability is described by its mechanism —
which file, which check, which gate — and never by an adjective or a score. Numbers return only
when something measures them.
**Rejected** — keeping the scores with a disclaimer. A disclaimer beside a number does not survive
being quoted; the number travels and the caveat does not.
**Consequences** — everything the repository claims can be checked by opening a file, which is the
condition for the rest of the documentation being believable. Against it: the framework now reads
as less impressive than comparable projects that still grade themselves.

### D-0003 · The README is a two-state table, not a pitch — accepted · 2026-08-06
**Context** — the README was 825 lines describing a framework in which the state engine had never
run. A reader could not tell what worked from what was designed, and the gap between the two was
the actual finding.
**Decision** — a status table with explicit states: *works* · *partially wired* · *designed, not
built*. Every `works` row names a verifiable file; every `designed, not built` row links a design
document. 200 lines, checked.
**Rejected** — documenting only what currently works and putting the rest in a roadmap: it hides
the design work, which is most of the value, and a roadmap is read as intention while a status
table is read as a commitment.
**Consequences** — the README is falsifiable line by line, and `doctor` can verify it stays that
way as the framework changes. Against it: a public page that says *designed, not built* thirteen
times is an unusual thing to show people, and it will cost some readers.

### D-0004 · `config.yaml` is the single source for tier skips — accepted · 2026-08-06
**Context** — `phase_skip_rules` and the phase transition table both described which phases a tier
skips, and they disagreed at L1 and L2. The contradiction survived because both were prose and
nothing compared them.
**Decision** — `config.yaml` → `phase_skip_rules` is the source, derived from the gate
applicability matrix. The transition table becomes prose *about* it, and `doctor` verifies the two
agree.
**Rejected** — making the transition table the source: it is the more readable of the two and the
less machine-checkable, and readability is the wrong criterion for a source of truth.
**Consequences** — a class of defect that survived undetected becomes impossible to introduce
without failing a check. Against it: the readable artifact is now the derived one, so it can drift
until `doctor` runs — which is an argument for `doctor` running in CI, not for changing the source.

### D-0005 · MAJOR only on a consumer-visible break — accepted · 2026-08-06
**Context** — the refoundation felt large, and the instinct was to release it as `2.0.0`. But
nothing consumer-facing broke: the commands, the agents, the workflows and the config keys were
unchanged. What changed was documentation and internal defects.
**Decision** — SemVer applies to the public API — commands, agents, workflows, config keys — and
not to documentation. The refoundation shipped as `v1.2.0`.
**Rejected** — bumping to `2.0.0` because the change felt significant. Claiming a major for a
documentation cleanup is a small version of the same overclaiming the refoundation existed to
remove.
**Consequences** — the version number carries information: a major means a consumer has migration
work. Against it: the framework's most substantial revision to date is labelled a minor, which
undersells it — accepted, because underselling is the direction this project has chosen to err in.

---

## Index

All decisions, in number order. The **five above** have no design document of their own; the rest
live beside the design they govern. The check below verifies the **set** against disk — no missing
entries, no ghosts — and not the sequence, so the ordering is a reading convenience and says so
rather than implying a guarantee it does not have.

| # | Decision | Where |
|---|---|---|
| D-0001 | Keep the name PRAXIS and drop the backronym | `decisions.md` |
| D-0002 | No self-assigned scores anywhere in the repository | `decisions.md` |
| D-0003 | The README is a two-state table, not a pitch | `decisions.md` |
| D-0004 | `config.yaml` is the single source for tier skips | `decisions.md` |
| D-0005 | MAJOR only on a consumer-visible break | `decisions.md` |
| [D-0006](design/guardrails.md) | Three test layers, with compiled and immutable acceptance | `design/guardrails.md` |
| [D-0007](design/guardrails.md) | Guardrails are an opt-in toolchain profile, not a fixed toolset | `design/guardrails.md` |
| [D-0008](design/guardrails.md) | Three gate states | `design/guardrails.md` |
| [D-0009](design/guardrails.md) | Maintainability is a computed gate | `design/guardrails.md` |
| [D-0010](design/guardrails.md) | Write scoping is enforced by the harness | `design/guardrails.md` |
| [D-0011](design/review-rubric.md) | Review is structured by the 5R rubric; gates are the floor | `design/review-rubric.md` |
| [D-0012](design/review-rubric.md) | Dependency scanning and architecture reasoning never skip | `design/review-rubric.md` |
| [D-0013](design/review-rubric.md) | Findings require verified evidence and survive a refutation pass | `design/review-rubric.md` |
| [D-0014](design/review-rubric.md) | The reviewing model differs from the authoring model | `design/review-rubric.md` |
| [D-0015](design/review-rubric.md) | Review intensity scales with criticality; no gate is ever dropped | `design/review-rubric.md` |
| [D-0016](design/review-rubric.md) | MITRE ATLAS yes; ATT&CK and D3FEND no | `design/review-rubric.md` |
| [D-0017](design/observability.md) | Telemetry is OTLP JSON Lines, and the PDCL ledger is a projection of it | `design/observability.md` |
| [D-0018](design/observability.md) | One trace per cycle, with LLM spans nested under phase spans | `design/observability.md` |
| [D-0019](design/observability.md) | The framework implements tier 1 only | `design/observability.md` |
| [D-0020](design/observability.md) | Unavailable measurements are null, never estimated | `design/observability.md` |
| [D-0021](design/observability.md) | Prompt and completion content is not captured by default | `design/observability.md` |
| [D-0022](design/harness-adapters.md) | `.gemini/` is deleted, not archived | `design/harness-adapters.md` |
| [D-0023](design/harness-adapters.md) | The core is harness-neutral; adapters translate and nothing else | `design/harness-adapters.md` |
| [D-0024](design/harness-adapters.md) | Two adapters from the MVP, not one | `design/harness-adapters.md` |
| [D-0025](design/harness-adapters.md) | Judgement is delegated to isolated subagents; production stays inline | `design/harness-adapters.md` |
| [D-0026](design/harness-adapters.md) | Model tier is set by the strength of the downstream check | `design/harness-adapters.md` |
| [D-0027](design/guardrails.md) | A fourth layer: chartered human exploration, gated on a green suite | `design/guardrails.md` |
| [D-0028](design/deterministic-engine.md) | One Python engine; the `.sh`/`.ps1` pairs are retired | `design/deterministic-engine.md` |
| [D-0029](design/deterministic-engine.md) | The gate verdict is invoked by the workflow, never by a hook | `design/deterministic-engine.md` |
| [D-0030](design/deterministic-engine.md) | Execution mode and model tier are columns of the transition table | `design/deterministic-engine.md` |
| [D-0031](design/pdcl-loop.md) | The cycle, not the sprint, is the unit of the loop | `design/pdcl-loop.md` |
| [D-0032](design/pdcl-loop.md) | Learn is an aggregation; a model writes only above a threshold | `design/pdcl-loop.md` |
| [D-0033](design/pdcl-loop.md) | Lessons expire | `design/pdcl-loop.md` |
| [D-0034](design/adaptive-plan.md) | An approved execution plan replaces fixed tier skipping | `design/adaptive-plan.md` |
| [D-0035](design/adaptive-plan.md) | The profile answers "can we"; the extension answers "should we, here" | `design/adaptive-plan.md` |
| [D-0036](design/adaptive-plan.md) | An opted-in extension is blocking; the always-on core has no opt-in file | `design/adaptive-plan.md` |
| [D-0037](design/brownfield.md) | Adopt OpenSpec's delta-spec model; `specs/` becomes persistent truth | `design/brownfield.md` |
| [D-0038](design/brownfield.md) | Brownfield is deferred past the MVP; its bootstrap waits for Code Memory | `design/brownfield.md` |
| [D-0039](design/brownfield.md) | Inferred specs are labelled unverified, never presented as known | `design/brownfield.md` |
| [D-0040](design/interaction-model.md) | Guided by default; the engine executes the route it computed | `design/interaction-model.md` |
| [D-0041](design/interaction-model.md) | Approval is conditional; the record and its attribution never are | `design/interaction-model.md` |
| [D-0042](design/interaction-model.md) | A mid-flight interjection is routed into the spec, not held in the conversation | `design/interaction-model.md` |
| [D-0043](design/interaction-model.md) | An artifact exists only if something computes against it or a human reads it | `design/interaction-model.md` |
| [D-0044](mvp.md) | The MVP is accepted by comparative benchmark, with a kill criterion | `mvp.md` |
| [D-0045](mvp.md) | The benchmark task is a login with KYC verification | `mvp.md` |
| [D-0046](design/guardrails.md) | Ruff is the single Python lint/format source, with named exceptions | `design/guardrails.md` |
| [D-0047](design/guardrails.md) | The framework runs its own guardrails, at critical-path thresholds | `design/guardrails.md` |
| [D-0048](design/guardrails.md) | The toolchain is installed and run, not declared | `design/guardrails.md` |
| [D-0049](design/guardrails.md) | Illustrative code inside guidelines is exempt from the formatter | `design/guardrails.md` |
| [D-0050](design/guardrails.md) | Every temporary exclusion carries a check that outlives it | `design/guardrails.md` |
| [D-0051](mvp.md) | The benchmark is pre-registered, and the harness is the instrument | `mvp.md` |
| [D-0052](design/deterministic-engine.md) | Classification takes the median of size and the maximum of hazard | `design/deterministic-engine.md` |
| [D-0053](design/interaction-model.md) | Authored instructions are written to be executed, not only read | `design/interaction-model.md` |
| [D-0054](design/harness-adapters.md) | The harness directories are the adapter output; `core/` is the source | `design/harness-adapters.md` |
| [D-0055](design/harness-adapters.md) | A harness is a declarative profile; the generator is harness-agnostic | `design/harness-adapters.md` |
| [D-0056](design/deterministic-engine.md) | The hazard group measures blast radius, and an unanswered hazard blocks | `design/deterministic-engine.md` |
| [D-0057](design/harness-adapters.md) | Legacy is extracted and removed, never deprecated in place | `design/harness-adapters.md` |
| [D-0058](design/guardrails.md) | A reference into a live file is by heading, never by line | `design/guardrails.md` |
| [D-0059](design/harness-adapters.md) | Path coupling is managed by generation and coverage, never by indirection | `design/harness-adapters.md` |
| [D-0060](design/harness-adapters.md) | The repository holds the framework, not a sample project | `design/harness-adapters.md` |
| [D-0061](design/harness-adapters.md) | A path substitution rewrites navigation, never history | `design/harness-adapters.md` |
| [D-0062](mvp.md) | `compile-acceptance` lands at step 7, not step 17 | `mvp.md` |
| [D-0063](design/guardrails.md) | The framework's own tests assert behaviour, never internals | `design/guardrails.md` |
| [D-0064](design/deterministic-engine.md) | The engine reads configuration by required key, with no default | `design/deterministic-engine.md` |
| [D-0065](design/deterministic-engine.md) | The engine is a pure core behind four rules, not a layered architecture | `design/deterministic-engine.md` |
| [D-0066](design/deterministic-engine.md) | One command runs every gate, and an unwired gate is reported | `design/deterministic-engine.md` |
| [D-0067](design/guardrails.md) | The Python floor is 3.12, and it is not the version we develop on | `design/guardrails.md` |
| [D-0068](design/guardrails.md) | A decision can be superseded in part, and must name the part | `design/guardrails.md` |
| [D-0069](design/guardrails.md) | A property the tools cannot compute is held by a shrinking list | `design/guardrails.md` |
| [D-0070](design/guardrails.md) | A whitelist that cannot fail for its own entries is not a ratchet | `design/guardrails.md` |

---

## Reading the register by theme

The register is chronological because that is what makes it trustworthy. These are the threads
running through it, for a reader who wants the argument rather than the sequence.

| Thread | Decisions | The claim |
|---|---|---|
| **Claim no more than the evidence** | D-0001 · D-0002 · D-0003 · D-0005 · D-0020 · D-0039 · D-0047 · D-0048 · D-0055 | Describe the mechanism, never adjective the quality. Null over estimated, inferred labelled as inferred, a gate called active only after someone ran it, and a capability a harness lacks reported rather than quietly dropped |
| **One source of truth per fact** | D-0004 · D-0017 · D-0029 · D-0030 · D-0050 · D-0054 · D-0058 | Anything written twice will disagree, and an exception written once outlives what justified it. Ledgers become projections; tables become data; waivers carry an expiry check; adapters are generated and diffed; and a citation into the source must break when the source moves |
| **Nobody grades their own work** | D-0006 · D-0010 · D-0014 · D-0025 · D-0027 | Separate who writes a test from who judges it, which model judges, and whose context it inherits |
| **Gates are the floor** | D-0008 · D-0009 · D-0011 · D-0012 · D-0026 · D-0046 · D-0049 | What a tool can compute, a tool computes — and a strong gate downstream licenses a cheaper model upstream |
| **Rigour that fits the work** | D-0007 · D-0015 · D-0031 · D-0034 · D-0035 · D-0036 | Uniform rigour is how rigour gets ignored. Scale it, but never below the floor |
| **The framework must be usable** | D-0040 · D-0041 · D-0042 · D-0043 | Friction is a cost like any other, and a benchmark says so |
| **A model is the reader** | D-0043 · D-0052 · D-0053 | Almost everything shipped is prose a model executes. An instruction that has to be interpreted is resolved differently between runs, so ambiguity is a defect and arithmetic belongs in arithmetic |
| **Prove it or cut it** | D-0044 · D-0045 | Every claim above is a hypothesis until one measured comparison says otherwise |

The last row governs the others. If the benchmark in [`mvp.md`](mvp.md) says PRAXIS costs more for
no quality gain, then the decisions above were reasonable and wrong, and the register is how we
will be able to tell which ones.

---

## Related

- [`architecture.md`](architecture.md) — the four layers these decisions shape
- [`design/`](design/) — the designs each decision governs
- [`mvp.md`](mvp.md) — the benchmark that tests them
- [`roadmap.md`](roadmap.md) — what is built when
