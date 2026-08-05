# REASONS Canvas

The REASONS Canvas is the binding implementation specification for a story. It is the framework's
primary mechanism against hallucinated implementation: intent is structured *before* code exists,
and code is generated from that structure rather than from a conversation.

It is the PRAXIS implementation of SPDD's "structured prompt as a first-class artifact" — see
[`spdd.md`](spdd.md). Renamed from v1.0's "AI Implementation Specs".

**Template:** [`../_praxis/templates/reasons-canvas.md`](../_praxis/templates/reasons-canvas.md)

---

## The seven sections

| § | Section | Contents | Function |
|---|---------|----------|----------|
| **R** | Requirements | Problem statement, FR/NFR references, user story, Given-When-Then acceptance criteria, Definition of Done with testable scenarios | Anchors intent |
| **E** | Entities | Entity / field / type / constraint table, relationships, domain invariants | Domain model authored before §O can reference it |
| **A** | Approach | One paragraph of strategic direction, JIT `@`-links to pattern catalogues, explicit **out of scope** | Names patterns without pasting them |
| **S** | Structure | Component / action / path / purpose table, new dependencies, **blast-radius table** (affected file × dependents × risk × mitigation) | Every file §O writes to is enumerated here first |
| **O** | Operations | Per function: signature, layer, file, numbered step-by-step body, API contract (method, path, request, response, error codes) | **Code is generated directly from these** |
| **N** | Norms | Norm × source `@link` × scope. Story-specific norms only; project defaults are inherited | JIT-linked standards, not pasted text |
| **Safeguards** | Safeguards | Forbidden libraries and patterns, hard limits (p99 latency, throughput, memory), **edge-case table** (scenario / input / expected / error code), security rules | Violations fail Gate 7 with `SAFEGUARD_VIOLATION`; each edge case becomes a test case |

The ordering is not cosmetic. §E and §S must be complete before §O references them — that is
HA-1 (Abstraction First), enforced as a Gate 6 criterion with its own failure code
`ABSTRACTION_FIRST_VIOLATED`.

---

## What the canvas controls

1. **It is the only legal input to code generation.** `/build:story` regenerates from it.
2. **Its human approval is the Gate 6 verdict.** No code generation runs against an unapproved
   canvas. Approval is recorded in the canvas frontmatter as `approved_by` and `approved_at`.
   After approval, build is autonomous *within the canvas bounds*.
3. **Tests derive strictly from §R, §O and §Safeguards.** `/test:generate` forbids improvising
   test cases outside the canvas.
4. **It is the drift reference.** `sync-check` compares changed source files against §S.
5. **Its mutation history is telemetry.** Canvas events feed the churn report — see
   [`spdd.md`](spdd.md) § Canvas audit and churn.

---

## Tier-gated rendering

The same canvas content lives in different places depending on project level. Agents must not
branch on tier internally — they call the resolver in
[`../_praxis/helpers.md`](../_praxis/helpers.md) § Canvas Location Resolution (Rule CANVAS-1).

| Tier | Canvas location | Template |
|---|---|---|
| L0 / L1 | Slim REASONS embedded in `.gemini/specs/SPEC-{NNN}.md` | `story-lite.md` |
| L2 | Full REASONS embedded in `STORY-{NNN}.md` | `story.md`, frontmatter `canvas_mode: embedded` |
| L3 / L4 | Standalone at `_praxis-output/stories/epics/{epic}/canvases/STORY-{NNN}-canvas.md` | `reasons-canvas.md`; the story file is a thin wrapper, `canvas_mode: linked` |

The L3/L4 split exists so that canvas updates produce isolated git diffs instead of polluting
story-file blame history. This is SPDD's principle that prompts are version-controlled artifacts
that travel with the code.

---

## Approval and sync history

The template carries two blocks that make the canvas auditable:

- **Approval block** — who approved, when. This is the Gate 6 signature.
- **Sync history** — auto-populated table of canvas mutations, written by the canvas-audit hook
  (pure shell plus sha256 hashing, no model involved).

---

## Known gaps

- **Nothing validates the canvas structurally.** Completeness is assessed by an agent reading
  it. A schema check — sections present, §O operations resolving to files declared in §S, edge
  cases having error codes — would be deterministic and cheap. This is the `validate-canvas`
  command in [`design/deterministic-engine.md`](design/deterministic-engine.md).
- **The canvas assumes greenfield.** It specifies a story as if the surrounding system were
  fully described. For brownfield work the canvas should be a *delta* against a persistent
  record of current system behaviour — see [`design/brownfield.md`](design/brownfield.md).

---

## Related

- [`spdd.md`](spdd.md) — the methodology the canvas comes from, and the sync rules
- [`phases.md`](phases.md) — where Gate 6 sits
- [`../_praxis/templates/reasons-canvas.md`](../_praxis/templates/reasons-canvas.md) — the template itself
