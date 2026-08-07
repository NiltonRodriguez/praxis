# Scoring — blind, product only

[`D-0044`](../../docs/mvp.md) requires that neither framework grades itself and that the reviewer
produced neither output. This file says how that is arranged, and what the reviewer is deliberately
not shown.

The quality scale is **1 to 5**, matching the comparison that produced `D-0044` so that its
measured gap of +0.3 and its `+0.5` threshold mean the same thing here.

## Preparing a package

For each of the six runs, build a scoring package. The point of every step is that the reviewer
cannot tell which framework produced what, and cannot be influenced by anything that is not the
software.

1. Take **only** `kycaccess/` and `tests/`, plus `pyproject.toml`.
2. **Delete every process artifact**: canvases, analyses, plans, decision records, review outputs,
   generated reports, any `spdd/`, `_praxis-output/` or equivalent directory, and any README that
   narrates how the work was done.
3. Strip framework fingerprints: comments or docstrings naming a phase, a persona, a gate, a
   command, or either framework by name. Record every strip in `strips.md`. A package needing many
   strips is itself worth noting.
4. Normalise the layout: same directory names, same file ordering, no git history, no timestamps.
5. Label the packages `A1 A2 A3 B1 B2 B3`, shuffle the mapping, and keep the mapping in a sealed
   file that the scoring session never reads.

**Why step 2 is not optional.** The finding this project exists to answer was that a heavyweight
framework bought documentation rather than software. A reviewer shown canvases and plans scores
them, and the benchmark quietly re-measures documentation using the framework that generates the
most of it. The corollary is uncomfortable and accepted: process artifacts earn no credit in this
score. They are meant to earn their place through the code, which is exactly what
[`D-0043`](../../docs/design/interaction-model.md) asks of every artifact.

## Who scores

- **A model in a clean context.** A fresh session with no history of this project, given the
  rubric, the fixed interface from [`../task/stack.md`](../task/stack.md), and one package. One
  session per package: a reviewer that has seen `A1` is no longer clean for `A2`.
- **The human, on survivability and on ties.** Survivability asks questions a model reads worse
  than a practitioner does, and there is prior calibration from the earlier comparison.

The reviewer never receives: the requirement's framing, the other arm's package, the arm labels,
this protocol, or any part of the PRAXIS repository.

## The five pillars

Adapted from [`../../docs/design/review-rubric.md`](../../docs/design/review-rubric.md). Each is
scored 1 to 5, and each score must cite `file:line` evidence — a pillar cannot be discharged with
an adjective, and a score with no citation is void.

| # | Pillar | Read for |
|---|---|---|
| 1 | **Architecture** | Module boundaries; dependency direction; abstraction over concretion; no cycles; the state machine is represented once, not scattered; the provider seam holds |
| 2 | **Risk** | Password storage and comparison; the redaction boundary; whether document data can reach a log by any path; callback authenticity; failure messages that do not leak internals |
| 3 | **Readability** | Names that reveal intent; single responsibility; comments that explain why; documented public API; no duplication; bounded complexity |
| 4 | **Reliability** | Happy path, boundary and error cases; assertions that would actually fail if behaviour changed; idempotency and ordering genuinely asserted rather than assumed; off-by-one, empty and `None` handling |
| 5 | **Resilience** | Provider failure handled without corrupting standing; retry and limit semantics; resources released; domain errors mapped to distinct types; the history is complete enough to reconstruct a dispute |
| x | **Consistency** | Transversal, no separate score: anything applied differently within the package than elsewhere in it, even where each choice is defensible on its own |

Anchors, so that two sessions mean the same thing by a 4:

| Score | Means |
|---|---|
| 5 | No finding at this pillar that a competent reviewer would raise in a real review |
| 4 | Minor findings only; none would block a merge |
| 3 | At least one finding that would block a merge, and it is straightforward to fix |
| 2 | A structural problem: the fix touches the design, not a line |
| 1 | The pillar's concern is essentially unaddressed |

The reported quality figure is the **mean of the five pillars**, per package, then the **median
across the three runs of an arm**. `D-0044` compares those two medians.

### Adversarial pass, before any score is final

Every finding is re-read with the intent to **refute** it. What survives is scored; what does not
is reported as attempted and discarded. A finding without verified `file:line` evidence is worse
than no finding, and padding a review to look thorough is the failure mode this pass exists to
catch. This is [`D-0013`](../../docs/design/review-rubric.md), applied to the reviewer of the
benchmark rather than to a reviewer inside it.

## Survivability

Reported, argued, **never thresholded** — there is no prior distribution to set a bar against, and
inventing one is the precise failure this refoundation removed. Five questions, each answered with
evidence, per package:

| Question | Evidence to look for |
|---|---|
| Can you tell what it is doing when it misbehaves? | Observability at the boundaries of the product itself — not of any framework |
| Could a different person change this in six months? | Cognitive complexity, duplication, and mutation score: a suite that kills no mutants cannot protect a change |
| Does it degrade, or fall over? | Provider outage, callback storms, resource release, error mapping |
| What is its dependency posture? | Vulnerable or unmaintained dependencies; how much was pulled in for how little |
| Could a bad release be undone? | Reversibility of the standing transitions, idempotency, whether the history supports reconstruction |

Answers go in prose with citations. Where the two arms differ, say how and by how much; where they
do not, say that too — a null result here is a finding, not a gap.

## Recording

One file per package under this directory, `score-<label>.md`:

```
label            A1 .. B3, before unsealing
pillars          five scores, each with file:line evidence
refuted          findings attempted and discarded, with why
quality          mean of the five
survivability    five answers, in prose
strips           what step 3 removed, if anything
```

Unseal the mapping only after all six are written. Then compute the medians, and report the ranges
beside them: if the arms' ranges overlap, that overlap is the headline, not the medians.
