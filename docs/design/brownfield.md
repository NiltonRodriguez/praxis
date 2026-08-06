# Design — Brownfield Support via Delta Specs

**Status: designed, not built.** Adds a persistent record of current system behaviour, against
which each cycle proposes a delta.

---

## Why

PRAXIS is shaped for greenfield. The pipeline starts at Discover and walks forward to a system
that did not previously exist. Every artifact describes what is being built, none describes what
is already there.

That shows up concretely in the REASONS Canvas. §Entities describes the domain model as if
authoring it; §Structure enumerates files as if creating them; §Operations specifies functions
as if none existed. For a new service that is right. For a change to a running system it means
either re-describing the whole surrounding system in every canvas, or describing the change in
isolation and losing the context that made it safe.

There is no persistent record of what the system currently does. `_praxis-output/` accumulates
per-cycle artifacts — discovery briefs, PRDs, stories, reviews — but nothing that answers "what
does this system do today?" without reading all of them in order.

Most software work is brownfield. This is the largest scope gap in the framework.

---

## A correction to the record

Earlier framework documentation and planning notes listed **OpenSpec** among the influences on
PRAXIS. It was not. A search of the repository found zero references — no mechanism, no
citation, no borrowed structure. The lineage was BMAD, SPDD, Refactoring Guru, Working
Backwards, IEEE 830 / INVEST and ISTQB.

OpenSpec ([Fission-AI/OpenSpec](https://github.com/Fission-AI/OpenSpec)) is a spec-driven
development framework whose stated posture is *brownfield-first*, and whose central mechanism is
exactly what is missing here. So the influence is being added deliberately now, and named
accurately.

---

## What OpenSpec does

Two separated spaces:

```
openspec/
  specs/      ← source of truth for current system behaviour
  changes/    ← proposed changes, each a self-contained package:
                proposal.md, design.md, tasks.md, and delta specs
```

The **delta spec** is the key idea. A change describes *what is changing* rather than restating
the whole specification. When the change lands, its delta folds into `specs/`, and `specs/` stays
current without anyone maintaining it as a separate document.

Flow: propose → specs → design → tasks → implement.

---

## Mapping onto PRAXIS

The mapping is close, because the REASONS Canvas is already a self-contained change package. It
is currently just pointed at the wrong baseline.

| OpenSpec | PRAXIS |
|----------|--------|
| `specs/` | `_praxis-output/specs/` — new. Current system behaviour, by capability |
| `changes/{id}/proposal.md` | Story file — the intent |
| `changes/{id}/design.md` | Canvas §Approach and §Structure |
| `changes/{id}/tasks.md` | Canvas §Operations |
| Delta spec | **The canvas, reframed as a delta against `specs/`** |
| Folding the delta in | New step at cycle close |

```
_praxis-output/
  specs/                        ← persistent; survives cycles
    capabilities/
      settlement.md
      user-management.md
    entities.md                 ← the living domain model
    system-map.md               ← components and their relationships
  changes/                      ← in flight
    STORY-014/
      proposal.md
      canvas.md                 ← the delta
      tasks.md
```

---

## What changes in the canvas

Each section gains a baseline. The canvas stops asserting and starts amending.

| § | Today | With a baseline |
|---|-------|-----------------|
| **E** Entities | Declares the entities involved | References `specs/entities.md`; declares only additions and modifications |
| **A** Approach | Strategic direction | Plus: which existing capability this touches |
| **S** Structure | File map and blast radius | Blast radius computed against `specs/system-map.md` rather than restated by hand |
| **O** Operations | Every function specified | Only new and changed functions; unchanged behaviour stays in `specs/` |
| **Safeguards** | Edge cases for this story | Plus: existing invariants from `specs/` that must not break |

That last row is the one that pays for the whole design. Today nothing tells an agent which
existing behaviours it must not break — the anti-regression mechanism is "run the full test
suite", which only catches what happens to be tested. Invariants declared in `specs/` are
checkable before code is written.

---

## Folding the delta

At cycle close, after Gate 9:

1. `engine specs-fold {story-id}` merges the canvas delta into `specs/`.
2. Entities added or modified in §E update `specs/entities.md`.
3. Operations in §O update the relevant `specs/capabilities/{name}.md`.
4. Safeguards promote to invariants in the affected capability.
5. The change package moves to `changes/archive/`.

Deterministic — a structured merge of structured sections, no model required. This is another
`engine` command, per [`deterministic-engine.md`](deterministic-engine.md).

---

## Bootstrapping an existing codebase

The obvious objection: adopting this on a real system requires a `specs/` that does not exist,
and writing it by hand for a large codebase is not going to happen.

So it does not have to be complete. `/project:setup` on an existing repository generates a
partial `specs/` from what can be read — modules, public interfaces, database schema, existing
tests as behaviour evidence — and marks everything it inferred as **unverified**.

```markdown
<!-- specs/capabilities/settlement.md -->
> Status: inferred from source, not human-verified.
> Generated 2026-08-04 from `backend/settlement/`. 12 of 31 behaviours have
> covering tests; the rest are inferred from implementation and may be wrong.
```

A capability's status upgrades to verified when a human confirms it, or when a cycle touches it
and the human approves the resulting delta. So `specs/` becomes accurate in the areas being
worked on, which is where accuracy matters, and stays honestly labelled everywhere else.

This is the same discipline as the rest of this rewrite: state what is known, mark what is
guessed, never present the second as the first.

---

## New entry point

Brownfield work does not start at Discover. It starts at "change this behaviour".

```
/change:propose {description}
```

Reads `specs/` to locate the affected capability, drafts a proposal with the delta scope and
blast radius, and enters the pipeline at the appropriate phase for the change's tier — rather
than at the top.

This pairs with [`adaptive-plan.md`](adaptive-plan.md): the execution plan for a brownfield
change starts from what the change touches, not from a tier default.

---

## What this changes

| Area | Change |
|------|--------|
| `_praxis-output/specs/` | New persistent directory |
| `_praxis-output/changes/` | Cycle work moves here |
| REASONS Canvas template | Sections gain baseline references |
| `/project:setup` | Generates a partial `specs/` for existing repositories |
| New command | `/change:propose` |
| New engine command | `specs-fold` |
| Transition table | Brownfield entry rows |
| Gate 6 | Canvas must reference a capability in `specs/`, or declare a new one |

---

## Sequencing

Last of the design tracks, and **entirely outside the MVP**. It depends on the engine for the
fold and on the adaptive plan for the entry point, and it is the largest change to existing
artifacts. There is also a sequencing argument on its own merits: `specs/` is far more useful once
per-cycle telemetry exists, because "which capabilities generate the most rework" is a question
worth asking of a system, and it needs both.

The bootstrap step is gated on something further out still — see D-0038.

---

## Decisions

### D-0037 · Adopt OpenSpec's delta-spec model; `specs/` becomes persistent truth — accepted · 2026-08-06
**Context** — every PRAXIS artifact describes what is being built and none describes what is
already there, so a canvas for a change to a running system either restates the surrounding system
or loses the context that made the change safe. Most software work is brownfield; this is the
largest scope gap in the framework. Earlier documentation listed OpenSpec as an influence when a
repository search found zero references to it — the influence is now being added deliberately and
named accurately.
**Decision** — separate `_praxis-output/specs/` (current behaviour, by capability) from
`_praxis-output/changes/` (in flight). The REASONS Canvas is reframed as a **delta against
`specs/`**, and `engine specs-fold` merges it at cycle close — a structured merge of structured
sections, no model.
**Rejected** — (a) restating the full system in every canvas: it grows with the system and nobody
reads it twice; (b) a hand-maintained architecture document: it is the artifact that always goes
stale first, because nothing forces it to change when the code does.
**Consequences** — §Safeguards can carry existing invariants that must not break, which is the
first anti-regression mechanism in the framework that does not reduce to "run the suite and hope
it covered that". Against it: the canvas stops being self-contained, so reading one requires
reading its baseline, and `specs-fold` becomes a piece of infrastructure whose correctness the
whole record depends on.

### D-0038 · Brownfield is deferred past the MVP; its bootstrap waits for Code Memory — accepted · 2026-08-06
**Context** — brownfield is the largest gap and it is tempting to treat that as a reason to build
it first. But generating a useful `specs/` from an existing repository needs structural
understanding of code — symbols, call graphs, module boundaries — which is a separate project
(tree-sitter plus a graph store) and not something to improvise inside this one.
**Decision** — the whole track sits after the MVP validation milestone, and the bootstrap step
(step 38 on the ladder) waits for Code Memory specifically. The MVP is greenfield and small-change
work, which is what the validation project actually is.
**Rejected** — (a) building brownfield inside the MVP because it is the biggest gap: biggest is not
the same as first, and it depends on the engine, the plan and the telemetry that the MVP builds;
(b) shipping a naive bootstrap based on file listing and regex: it would produce a `specs/` that
looks authoritative and is not, which is worse than none.
**Consequences** — the MVP stays achievable and the largest track starts with its hardest
dependency solved. Against it: the framework remains greenfield-shaped for the whole MVP, which is
the honest limitation to state in the README rather than a gap to imply is closing.

### D-0039 · Inferred specs are labelled unverified, never presented as known — accepted · 2026-08-06
**Context** — adopting `specs/` on a real codebase requires a `specs/` that does not exist, and
writing one by hand for a large system will not happen. Whatever is generated will be partly wrong.
**Decision** — `/project:setup` generates a partial `specs/` from what can be read and marks every
inferred behaviour **unverified**, with what it was inferred from and how much of it has covering
tests. A capability upgrades to verified when a human confirms it or when a cycle touches it and
the human approves the delta.
**Rejected** — (a) requiring a complete human-written `specs/` before the framework can be used on
an existing repository: that is an adoption barrier no team will clear; (b) presenting inferred
behaviour as established: it is the same overclaiming this refoundation removed, applied to the
artifact the whole track depends on.
**Consequences** — `specs/` becomes accurate exactly where work is happening, which is where
accuracy matters, and stays honestly labelled everywhere else. Against it: a mostly-unverified
`specs/` is of limited use for its main purpose — declaring invariants that must not break — so the
value of this track ramps up slowly rather than arriving with adoption.

---

## Related

- [`deterministic-engine.md`](deterministic-engine.md) — `specs-fold`
- [`adaptive-plan.md`](adaptive-plan.md) — brownfield entry into the pipeline
- [`pdcl-loop.md`](pdcl-loop.md) — "which capabilities generate the most rework"
- [`../reasons-canvas.md`](../reasons-canvas.md) — the artifact being reframed
- [`../decisions.md`](../decisions.md) — global decision index
- [Fission-AI/OpenSpec](https://github.com/Fission-AI/OpenSpec) — the source
