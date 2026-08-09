# Workflow: Task Classification

> **Phase**: Pre-routing (runs before any implementation phase)
> **Agent**: Task Classifier (deterministic helper, not a persona — output consumed by the
> State Engine per `core/governance/orchestration-rules.md` §2)
> **Command**: `/task:classify {description}`

## Purpose

Classify a task into the appropriate PRAXIS level (0–4) **before** the user chooses an
implementation command. This enables prospective routing instead of retrospective detection.

---

## Criteria

Six criteria in two groups, because they do not measure the same thing.

**Size** answers *how much work is this*. **Hazard** answers *what can this break*. They are
combined differently on purpose: a median over magnitudes is meaningful, a median over risk
signals is not — one hazard does not average away against five non-hazards.

### Size — the group takes the **median**

| Criterion | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| `files_affected` | ≤ 1 | 2–3 | 4–10 | 11–40 | > 40 |
| `new_dependencies` | 0 | — | 1 | 2–3 | > 3 |
| `projected_stories` | 0 | 1 | 2–8 | 9–15 | > 15 |

`files_affected` counts **hand-written files only**. Generated, vendored and scaffolded files are
excluded, per `generated_paths` in `core/config.yaml`. A file nobody reasoned about is not
evidence of complexity.

### Hazard — the group takes the **maximum**

| Criterion | 0 | 2 | 3 | 4 |
|---|---|---|---|---|
| `public_contract` | none | internal only | external | cross-system |
| `schema_change` | none | additive only | migration required | cross-service |
| `new_architecture` | none | — | new component | cross-domain |

**There is no level-1 hazard**, and the missing column is deliberate. An earlier version of this
table forced all six criteria into one five-column grid, which made four of them read *"No"* in
both the 0 and the 1 column. That ambiguity was harmless while the rule was `max()` and became
load-bearing the moment a median was involved.

**Hazard measures blast radius into a running system, not importance.** Greenfield work reads 0 on
all three: nothing depends on it yet, so nothing can break. Scaffolding a new project is
high-importance and low-hazard — different axes, and this group measures the second. The reading
is self-limiting: the moment anything depends on the work, it is no longer greenfield.

### Resolving a criterion

A criterion takes the level of the cell its observation falls in. **Cells do not overlap.** If an
observation appears to satisfy two cells, the table is wrong — report it and stop. Do not pick
one. Inventing a resolution hides a defect that `engine doctor` check 11 exists to catch.

---

## Procedure

Run these in order. The order is part of the rule, not presentation: hazard is evaluated first
because its questions are closed and cheap, and refusing early avoids asking for an estimate that
will not be used.

**1 · Answer the three hazard questions.** If any cannot be answered from the description, ask
them (see below) and wait. If any remains unanswered, **stop**: emit `level: null`,
`confidence: LOW`, `level_source: hazard_undetermined`. Do not classify.

**2 · `hazard_level` = the maximum of the three hazard criteria.**

**3 · `size_level` = the median of the determined size criteria.**

| Determined | Take |
|---|---|
| 3 | the middle value |
| 2 | the **lower** of the two |
| ≤ 1 | stop — `confidence: LOW`, `level_source: size_undetermined` |

The median of three *is* a two-criteria minimum: the middle value is the level at least two
criteria reach. No separate promotion threshold is needed, and three being odd means there is no
tie to break.

**4 · Reversibility.** If the work can be discarded and redone in under an hour, set
`size_level = min(size_level, 1)`. The cap applies to size only. A task wrongly marked reversible
that touches a schema still lands on the hazard floor, so both mechanisms have to fail together
to under-classify it.

**5 · `level = max(size_level, hazard_level)`.**

**6 · Emit the record below.** Every criterion, both group levels, and which one bound.

An undetermined size criterion is **excluded from the median, never defaulted to 0**. A default is
an invented measurement, and inside a median it moves the position and not only the value.

### The three questions

These replace the generic clarifying questions this workflow used to ask. Ask them verbatim, and
only these:

1. Does this change a **public contract** — an API response, a shared interface, an event payload?
   Internal only, external consumers, or across systems?
2. Does it change a **schema or database** — additive, a migration, or across services?
3. Does it introduce a **new architectural component** into a system that is already running?

Size questions are not asked. They need estimates, and an estimate is worth less than the cost of
blocking on it — whereas these three are closed, take seconds, and one unanswered is enough to
route a breaking change to `/build:quick`.

---

## Output

Emit exactly this block. Every field is required; `null` is a value, not an omission.

```yaml
last_classification:
  task: "{description}"
  level: 2                    # 0-4, or null if the procedure stopped
  confidence: HIGH            # HIGH none null · MEDIUM one null · LOW two or more
  criteria:
    files_affected: 2
    new_dependencies: 1
    projected_stories: 2
    public_contract: 0
    schema_change: null
    new_architecture: 0
  size_level: 2
  hazard_level: 0
  reversible: false
  level_source: size_median   # size_median | hazard_floor | reversibility_cap
                              # | hazard_undetermined | size_undetermined
  recommended_command: "/plan:brief"
  classified_at: "{ISO-8601}"
```

Report the block. The engine records it under `last_classification`; this workflow does not write
`_praxis-output/status.yaml` and must not state that the classification was recorded unless the
engine confirmed it. Same rule as `VERDICT-WRITE-1` in `@core/helpers.md`, for the same reason: a
record claimed and not made is worse than no record, because the next step trusts it.

The intermediates are not decoration. With `criteria`, `size_level` and `hazard_level` recorded,
`engine doctor` can recompute `level` and catch a classification that skipped the procedure and
answered from impression. Without them a classification is an assertion.

---

## Worked examples

Three, chosen to pin the three mechanisms. The full set of twelve — including the regression cases
where the old `max()` rule was right — is in
[`classify-vectors.yaml`](classify-vectors.yaml), which is the acceptance fixture for this rule.

### The median deciding — scaffolding a greenfield monorepo

*"Initialise the monorepo: Next.js app, Nest API, shared config, CI."* Sixty files in the diff, of
which 52 are lockfiles and generated config; more than three new dependencies; one story.

```
size    files=2 (8 hand-written)  deps=4  stories=1   -> median = 2
hazard  contract=0  schema=0  architecture=0          -> max    = 0
level   max(2, 0) = 2                                    source: size_median
```

`new_architecture` reads 0 because nothing depends on the project yet. The old rule returned 4 —
*files affected > 40* alone — and routed folder creation to `/plan:prfaq`.

### The hazard floor deciding — a one-line contract break

*"Change the `phone` field from E.164 to national format in the public /users response."* One
file, no dependencies, one story, and external consumers parse that field.

```
size    files=0  deps=0  stories=1                    -> median = 0
hazard  contract=4  schema=0  architecture=0          -> max    = 4
level   max(0, 4) = 4                                    source: hazard_floor
```

Sorted, the six criteria are `[0,0,0,0,1,4]`. A median over all six would return **0** and send a
breaking change through the door built for typos. The floor is the only thing preventing that.

### The procedure refusing — an unanswered hazard question

*"Add pagination to the orders listing."* Four files, no dependencies, two stories — size is fully
determined. Whether the response shape is part of the published API contract is not.

```
hazard  contract=null                                 -> stop
level   null    confidence: LOW    source: hazard_undetermined
```

Size alone would answer L2 without hesitating, and the only unknown is the one that could raise it
to L3. Excluding it would mean classifying as though no contract were at stake. The old rule read
every unknown as *"No"* and answered L0 with full confidence — **a wrong answer delivered
confidently is worse than a refusal.**

---

## Recommended entry command

| Level | Command |
|-------|---------|
| 0 | `/build:quick {brief description}` |
| 1 | `/build:spec {brief description}` |
| 2 | `/plan:brief` → `/stories:breakdown` → `/build:story {id}` |
| 3 | `/discover:research` → `/plan:prd` → full pipeline |
| 4 | `/plan:prfaq` → full enterprise pipeline |

---

## Re-classification protocol

If during implementation the work is found to exceed its classified level:

1. Stop implementation
2. Run `/task:classify` again with the new context (e.g. *"originally L0, but a schema change
   turned out to be required"*)
3. The new classification supersedes the old one
4. Continue with the recommended command for the new level

A re-classification driven by a hazard that was answered wrongly is the case worth watching: it
means the three questions were answered from assumption rather than from the code.
