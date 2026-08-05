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

Last of the four design tracks. It depends on the engine for the fold and on the adaptive plan
for the entry point, and it is the largest change to existing artifacts. There is also a
sequencing argument on its own merits: `specs/` is far more useful once the Learn ledger exists,
because "which capabilities generate the most rework" is a question worth asking of a system,
and it needs both.

---

## Related

- [`deterministic-engine.md`](deterministic-engine.md) — `specs-fold`
- [`adaptive-plan.md`](adaptive-plan.md) — brownfield entry into the pipeline
- [`../reasons-canvas.md`](../reasons-canvas.md) — the artifact being reframed
- [Fission-AI/OpenSpec](https://github.com/Fission-AI/OpenSpec) — the source
