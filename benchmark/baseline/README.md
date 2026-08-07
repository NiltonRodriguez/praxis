# Baseline — SPDD, frozen

The comparison arm. Structured Prompt-Driven Development, adapted for Claude Code, supplied on
2026-08-06 as the lightweight implementation from the measured comparison that produced
[`D-0044`](../../docs/mvp.md).

## Identity

Pinned by digest so that "the baseline" cannot quietly become a different thing between run 1 and
run 6.

```
archive  sha256  68247c9140668bee60fa14e7740843e90fba390f37bf7fb7dbe4a10472fa0e75
```

| sha256 (first 12) | Path |
|---|---|
| `58318c67cc85` | `CLAUDE.md` |
| `aea0918a78a6` | `.claude/settings.json` |
| `25369dd800c8` | `.claude/commands/spdd-analysis.md` |
| `1231395044af` | `.claude/commands/spdd-story.md` |
| `a3905807f2e1` | `.claude/commands/spdd-reasons-canvas.md` |
| `0600c1b5e4e4` | `.claude/commands/spdd-acceptance-test.md` |
| `dcc277ed28ea` | `.claude/commands/spdd-generate.md` |
| `755cea87c2a9` | `.claude/commands/spdd-code-review.md` |
| `7f8f3f2e077a` | `.claude/commands/spdd-prompt-update.md` |
| `5214ede5808c` | `.claude/commands/spdd-sync.md` |
| `882acb9b0494` | `.claude/skills/reasons-canvas/SKILL.md` |
| `277191f61216` | `.claude/skills/testing-strategy/SKILL.md` |
| `d4923e3d8a75` | `.claude/skills/4r-code-review/SKILL.md` |
| `1cc61a4a50be` | `.claude/hooks/spdd-session-start.js` |
| `3d11057f34ad` | `.claude/hooks/spdd-post-edit.js` |

**The source is not committed here.** It is a third party's implementation, and redistributing it
inside this repository is not ours to do. What is committed is enough to establish identity, to
detect substitution, and to describe the configuration precisely enough that an equivalent could be
rebuilt: the digests above, the shape below, and the one modification. If the owner later agrees to
publication, the files land here and this paragraph goes away.

## Shape

Eight commands, three skills, five personas, two advisory hooks, and a write-scoping permission
set. Its phases, in the order it runs them:

```
story -> analysis -> reasons-canvas -> acceptance-test -> generate -> code-review
                                    (prompt-update and sync are corrective, run as needed)
```

Its stated core principle is *when reality diverges, fix the prompt first, then the code* — the
design contract is the source of truth, and code that contradicts it is regenerated rather than
patched.

## What it already does that PRAXIS claims

This matters more than any other section here, because it is what the benchmark is actually
testing. Read before assuming a heavyweight-versus-lightweight comparison.

| Mechanism | SPDD | PRAXIS |
|---|---|---|
| REASONS Canvas, seven dimensions | yes | yes, **the same artifact** |
| 4R plus architecture as the review rubric | yes | yes, **the same rubric**, as 5R |
| Complexity tier drives artifact depth | yes, three levels | yes, four |
| Model routing per phase | yes | [`D-0026`](../../docs/design/harness-adapters.md) |
| Reviewer is not the author | yes, by persona | [`D-0014`](../../docs/design/review-rubric.md) |
| Test author does not write production code | yes, **as a persona constraint** | [`D-0010`](../../docs/design/guardrails.md), **as a harness-enforced scope** |
| Never invent a threshold; report a gap | yes | [`D-0008`](../../docs/design/guardrails.md) |
| Dependency scanning always runs | yes | [`D-0012`](../../docs/design/review-rubric.md) |
| Mutation testing | yes | yes |
| Acceptance derived from criteria, before code | yes, **authored** by the QA persona | [`D-0006`](../../docs/design/guardrails.md), **compiled** from canvas |
| Enforcement | advisory, non-blocking hooks | a deterministic engine, blocking |
| Telemetry | none | [`D-0017`](../../docs/design/observability.md) |

PRAXIS took its canvas and its rubric from this lineage. The rows that remain are the whole of the
difference, and every one of them is some form of the same claim: **computed rather than asked
for.** That claim is what the benchmark supports or refutes.

## The one modification

SPDD pins its models in each command's frontmatter. Five commands named the previous Opus
generation. Left alone, arm B would run a generation behind arm A, and the quality dimension would
be measuring the models rather than the frameworks — a confound that no price normalisation can
repair, because the newer model writes better code, not merely cheaper code.

So exactly one class of edit is applied, and it is recorded here in full:

```diff
 .claude/commands/spdd-story.md
 .claude/commands/spdd-analysis.md
 .claude/commands/spdd-reasons-canvas.md
 .claude/commands/spdd-acceptance-test.md
 .claude/commands/spdd-code-review.md
-model: claude-opus-4-8
+model: claude-opus-5

 CLAUDE.md, the Model routing table
-| ... | Deep reasoning | Opus 4.8 | `claude-opus-4-8` |
+| ... | Deep reasoning | Opus 5   | `claude-opus-5`   |
```

`spdd-generate` and `spdd-prompt-update` keep `claude-sonnet-5`; `spdd-sync` keeps
`claude-haiku-4-5-20251001`. **Per-phase routing itself is not touched** — it is a mechanism both
frameworks designed on purpose, and neutralising it would measure less than either of them is.

Nothing else changes: not a prompt, not a persona, not a hook, not the permission set. Any further
edit would need its own entry here, with its reason, before the run it affects.

## Related

- [`../README.md`](../README.md) — the protocol these files are the second arm of
- [`../../docs/mvp.md`](../../docs/mvp.md) — `D-0044`, `D-0045`, `D-0051`
