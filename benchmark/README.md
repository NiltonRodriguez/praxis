# Benchmark — how the MVP is accepted or rejected

[`D-0044`](../docs/mvp.md) makes its own validity conditional: the task **and** the baseline must be
fixed and written down *before* the MVP is built, or the benchmark degenerates into a search for a
task PRAXIS happens to win. [`D-0045`](../docs/mvp.md) fixed the task. This directory fixes
everything else, and [`D-0051`](../docs/mvp.md) records why each choice was made.

This is a **pre-registration**, in the experimental sense. Every parameter below is settled before
a single run exists. Changing one after data is in hand — "let's measure only the build phase",
"that run doesn't count" — is indistinguishable from choosing the result, however honest the
intent. If a parameter has to change, the change is recorded here with its date and reason, and
the runs taken before it are reported separately.

## What is actually being compared

The baseline is not a naive one. Read [`baseline/README.md`](baseline/README.md) before assuming
this is heavyweight-versus-lightweight: SPDD carries the same REASONS Canvas, the same 4R+
architecture rubric, complexity tiering, per-phase model routing, a reviewer separated from the
author, a never-invent-a-threshold rule, and a mandatory dependency scan. PRAXIS adopted its canvas
and its rubric from that lineage.

So the experiment isolates a narrower and more interesting variable: **the same methodology with
two enforcement mechanisms.** SPDD enforces through personas and advisory hooks — prose a model is
asked to honour. PRAXIS enforces through a deterministic engine — gates a tool computes. That is
the whole of the PRAXIS thesis, and it is what the numbers below will support or refute.

Consequence worth stating in advance, not discovering afterwards: because both arms share a rubric
and a canvas, **quality is likely to converge**, and the decision will fall mostly to cost. The
kill criterion is therefore more likely to fire here than against a weaker baseline. That is the
correct outcome of a fair test, not a flaw in it.

## The two arms

| | **A** | **B** |
|---|---|---|
| Framework | PRAXIS, at the MVP ladder step where the benchmark runs | SPDD, frozen — see [`baseline/`](baseline/) |
| Harness | Claude Code | Claude Code |
| Model generation | current, per each framework's own routing | current, per its own routing |
| Repository | fresh clone of the same empty greenfield repo | same |
| Stops when | [`task/acceptance.feature`](task/acceptance.feature) passes | same |

Both arms run on **the same harness**. Running PRAXIS on one harness and SPDD on another would
leave the harness free to vary, and the comparison would measure nothing. A cross-harness run is a
separate, later question.

## The seven fixed points

| # | Parameter | Fixed value |
|---|---|---|
| 1 | **Baseline identity** | SPDD as archived in [`baseline/`](baseline/), with exactly one modification, diffed and justified there |
| 2 | **Harness and model** | Claude Code, both arms. Each framework keeps its own per-phase routing — that is a real differentiator, not a confound — but both are pinned to the same model generation |
| 3 | **Stopping condition** | [`task/acceptance.feature`](task/acceptance.feature), written and signed before either arm runs, external to both frameworks |
| 4 | **Measurement boundary** | First prompt to the moment condition 3 holds. Retries, corrections and failed phases of both arms are inside the boundary |
| 5 | **Instrument** | The harness transcript, via [`measure.py`](measure.py). Not PRAXIS telemetry — see below |
| 6 | **Repetitions** | **3 runs per arm, 6 total.** Reported as median and range, never mean |
| 7 | **Scoring** | Blind, product-only, by a clean-context reviewer, human tiebreak — see [`scoring/`](scoring/) |

### 3 · Why the stopping condition is external

If arm A stops when its gates go green and arm B stops when a human looks at the output and calls
it done, the comparison is between a finished product and a possibly-unfinished one — and the bias
runs *against* PRAXIS, which will have spent more because it did more.

So the acceptance criteria are written by the human before either arm starts, in plain Gherkin,
owned by neither framework. This is [`D-0006`](../docs/design/guardrails.md) applied to the
experiment rather than to the product: acceptance is frozen before the work exists. A framework
that argues for that principle should be willing to be judged by it.

### 5 · The framework cannot be the instrument that measures it

PRAXIS emits OTLP telemetry with token counts. SPDD emits nothing. Measuring arm A with its own
telemetry and arm B by hand puts two different accounting systems in charge of deciding the
winner — do cache tokens count, reasoning tokens, retried turns? — and makes one contestant its own
referee. That is [`D-0014`](../docs/design/review-rubric.md), the reviewer-is-not-the-author rule,
generalised from the judge to the instrument.

Both arms are therefore measured from the **harness transcript**, which is external to both:

```
~/.claude/projects/<project-slug>/<session-id>.jsonl
  message.model    per assistant message: which model produced it
  message.usage    input, output, cache_read, cache_creation (with TTL split)
  timestamp        ISO 8601, per record
  isSidechain      marks subagent turns
```

Three properties follow, and each closes a hole a stopwatch would have left open:

- **Wall clock comes from `timestamp`**, identically for both arms, with no human timing error.
- **Subagent turns are counted.** PRAXIS delegates judgement to isolated subagents
  ([`D-0025`](../docs/design/harness-adapters.md)); `isSidechain` captures those tokens. Timing by
  hand would have silently excluded them.
- **Cost is reported twice.** Because the model is recorded per message, `measure.py` computes an
  *as-run* cost, where each framework pays for the routing it chose, and a *normalised* cost, where
  every token is priced identically. The first answers "which costs less"; the second answers
  "which spends fewer tokens". Reporting one without the other confuses a routing decision with a
  token-efficiency result.

PRAXIS telemetry still has a job: **explaining** the result — which phase cost what, how many
attempts per gate. It never produces it. If the two sources disagree, that is a defect in
`telemetry.py` and a finding worth having.

**Prices are pinned**, in [`prices.json`](prices.json), not read on the day of the run. One of the
models in play carries introductory pricing with an expiry date inside the plausible window of
these runs; a benchmark whose cost ratio depends on which week it executed is not measuring the
frameworks. `measure.py` reads that file and stamps its version into every result.

### 6 · Why three, and why median

Run-to-run variance on an agentic task is of the same order as the effect being measured. With one
run per arm the result is an anecdote — [`D-0045`](../docs/mvp.md) says so in as many words. Three
is the smallest number where a single catastrophic run does not decide the outcome and where a
spread can be reported honestly. The 1.5x threshold applies to the **median**; if the ranges of the
two arms overlap, that is reported as the headline finding rather than buried under the medians.

### 7 · Why the reviewer never sees the process artifacts

The finding that started all of this was that a heavyweight framework *bought documentation, not
software*. If the reviewer is handed PRAXIS's output complete with canvases, execution plans and
decision records, it will score higher — and the benchmark will have re-measured documentation,
using the framework that produces the most of it.

So the reviewer receives **only the product**: sources and tests, normalised layout, labelled A and
B with the mapping held back. The uncomfortable corollary is accepted deliberately: if process
artifacts do not enter the score, they earn no measurable credit here. That is
[`D-0043`](../docs/design/interaction-model.md) — an artifact exists if something computes it or a
human genuinely reads it — presenting its bill. Artifacts should earn their place through the code
they improve.

## The kill criterion

From [`D-0044`](../docs/mvp.md), unchanged:

> If PRAXIS costs more than **1.5x** the baseline and the quality difference is less than **+0.5**,
> the MVP has failed. Scope is cut until the ratio inverts.

Two clarifications that belong here rather than in a post-hoc argument:

- **It is a kill criterion, not a grade.** Everything outside the failure quadrant — 1.4x for +0.1,
  say — neither fails nor declares success. That region is reported as "did not fail, did not
  demonstrate", and the decision about what to do with it is the author's, made in the open.
- **Survivability carries no threshold**, because no prior distribution exists to set one against,
  and inventing a number is the exact failure this refoundation removed. It is reported and argued,
  not scored against a bar.

## Running it

1. Fix nothing further. Everything above is already fixed; re-read rather than re-decide.
2. For each arm, for each of the three runs: fresh clone of the task repo, fresh harness session,
   paste [`task/requirement.md`](task/requirement.md) verbatim as the first message.
3. Stop when `acceptance.feature` passes. Record the session id.
4. Run `python benchmark/measure.py --runs runs/<arm>-<n>.json --session <path-to-jsonl>`.
5. Score per [`scoring/rubric.md`](scoring/rubric.md), blind.
6. Report medians, ranges, both cost figures, and the stated limitations.

**Raw transcripts are not committed.** They contain full prompts and completions, and
[`D-0021`](../docs/design/observability.md) decided that content is not captured. Only derived
metrics land in [`runs/`](runs/). Applying our own decision to our own experiment.

## Stated limitations, written before the result

A limitation disclosed after an unfavourable result reads as an excuse; disclosed before, it is
part of the design.

- **One task cannot generalise.** A security-heavy task plausibly favours a framework whose
  differentiators are security-heavy. Named in `D-0045`, repeated here.
- **The baseline shares this project's lineage.** PRAXIS took its canvas and rubric from the same
  source. That makes the comparison sharper and also narrower: it says nothing about PRAXIS against
  a framework built on different foundations.
- **n=3 bounds what can be claimed.** Enough to reject a decided result, not enough to resolve a
  close one.
- **The author is not blind to the arms**, only the scoring model is. The human tiebreak on
  survivability is therefore the least protected number in the report, and is labelled as such.

## Files

| Path | What |
|---|---|
| [`task/requirement.md`](task/requirement.md) | The requirement, pasted verbatim into both arms |
| [`task/acceptance.feature`](task/acceptance.feature) | The stopping condition, signed before any run |
| [`task/stack.md`](task/stack.md) | Language, versions, what the mocks stand in for |
| [`baseline/README.md`](baseline/README.md) | SPDD provenance, and its one modification |
| [`scoring/rubric.md`](scoring/rubric.md) | Blind scoring: 5R and survivability |
| [`measure.py`](measure.py) | Harness transcript to metrics |
| [`prices.json`](prices.json) | Pinned prices, with their source date |
| [`runs/`](runs/) | Derived metrics per run. No raw transcripts |

## Related

- [`../docs/mvp.md`](../docs/mvp.md) — the ladder, the acceptance criterion, `D-0044` and `D-0051`
- [`../docs/design/observability.md`](../docs/design/observability.md) — what PRAXIS telemetry is
  for, and why it is not the instrument here
- [`../docs/design/review-rubric.md`](../docs/design/review-rubric.md) — the 5R pillars the scoring
  rubric applies
