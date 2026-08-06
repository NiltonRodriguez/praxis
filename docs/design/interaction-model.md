# Design — Interaction Model

**Status: designed, not built.** How a human drives PRAXIS: what advances by itself, where it
stops, how to interrupt it mid-flight, and how to take manual control of every step.

This document exists because of a measured result, not a preference. See § Why.

---

## Why

A benchmark of a heavyweight spec-driven framework — 18 agents, 90+ skills — against a
lightweight one — 7 commands, 4 skills — on the same task produced this:

| | Heavyweight | Lightweight |
|---|---|---|
| Cost and wall-clock | **> 2×** | baseline |
| Quality, scored on 4R + architecture | 4.5 | 4.2 |

**More than double the cost bought +0.3 of quality.** The heavyweight framework bought
*documentation*, not better software.

PRAXIS has the shape of the heavyweight one: ten phases, a large command surface, an artifact per
phase. What separates it is supposed to be computed gates, determinism, tiering and telemetry —
all designed, none yet built. That is a hypothesis, not a defence.

**Measured against the current design, one L2 cycle requires the user to type eight commands.**
And the most avoidable friction has a name:

> The engine computes the next command, and then asks the human to type it.

`engine route` performs a deterministic lookup and returns the next step. The human adds no
information by transcribing it. That is pure toll.

---

## Three ways to drive

Not two. The middle one is the default; the outer two are real use cases, not fallbacks.

| Mode | The user | The loop |
|---|---|---|
| **Guided** *(default)* | Types one command with an intent. Answers at blocking gates. May interject at any moment | Advances by itself between phases, following `engine route` |
| **Expert** | Types every phase command | Never advances on its own |
| **Unattended** | Reviews the record afterwards | Advances through everything its autonomy level permits |

Switching is per cycle, not per project: `--mode expert` on any invocation, or a default in
`config.yaml`.

**Guided is not the agent deciding.** It executes a lookup the engine computed. That distinction
is rule DISPATCH-2 and it is what keeps this from being the orchestrator antipattern v1.1 removed:
the agent is the transport, never the router.

### The user-facing surface

| Command | When |
|---|---|
| `/praxis <intent>` | **The only recurring one.** Classifies, plans, runs the cycle, stops where it must |
| `/praxis:status` | Where the cycle stands, which gates are open |
| `/praxis:init` | Once per project |
| `/praxis:run <phase>` | Expert mode: one phase, manually |
| `/praxis:dashboard` | The telemetry |

**Five commands the user must know.** The other fourteen skills still exist — the agent invokes
them. These are two different surfaces and the framework had been budgeting them as one.

`doctor` enforces both: at most 20 skills, at most 13 agents, **at most 6 user-facing commands**.

---

## Approval is conditional; the record never is

The naive way to remove friction is to stop writing the artifact when nobody is going to read it.
That is wrong, and it is worth being precise about why.

**An artifact is not a request for attention. It is a record of a decision and of who made it.**
Governance survives the human not participating pointillistically, as long as every decision an
agent took is attributable and traceable afterwards. That is what keeps spec-first meaningful when
the human is not watching each step.

So the two things separate:

| | Always | Conditional |
|---|---|---|
| The artifact is written | ✅ | |
| Every decision records its author | ✅ | |
| A human signature blocks progress | | Depends on autonomy level and tier |

### Attributed autonomy

Every decision recorded in any artifact carries its author. Three kinds, and they are not
interchangeable:

```yaml
decided_by:
  actor: agent | human | engine
  identity: architect                     # agent name, or the person
  via: /architect                         # the skill, when actor is agent
  model_tier: heavy                       # when actor is agent
  evidence: architecture.md#L42-58        # what it was based on
  reviewed_by: null                       # set if a human later confirmed it
```

**An agent may decide. It may not decide anonymously.** `doctor` checks that every decision field
in every artifact has a non-empty `decided_by.actor`, and reports the ratio of agent-decided to
human-decided per cycle — which is the number that tells you whether autonomy drifted past what
anyone intended.

This is what makes the artifact pass the test in § Artifacts must earn their place: it is consumed
by a computation, not only read by a person.

### Which gates block

Per tier, in `config.yaml`. The defaults:

| Gate | L0 | L1 | L2 | L3 | L4 |
|---|---|---|---|---|---|
| **0** Execution plan | record | record | record, blocks **only if the plan departs from the tier default** | blocks | blocks |
| **6** Canvas signature | record | blocks | **blocks — not configurable** | **blocks** | **blocks** |
| **8b** Exploratory session | skip | skip | blocks | blocks | blocks |
| **9** Review findings | record | record | blocks on 🔴 | blocks on 🔴 | blocks on 🔴/🟡 |

`record` means the verdict is computed and written, and the loop continues. It is not a skip: a
`record` gate that would have failed appears in telemetry and in `status.yaml` exactly as a
failure, and shows up in the Learn step. The difference is only whether it stops the loop.

**Gate 6 at L2 and above is not configurable, and that is the one hard floor.** It is SPDD's
binding approval, and the entire test architecture rests on it: layer 3 is compiled from an
approved canvas at Gate 6. An auto-approved canvas would produce acceptance tests derived from
something nobody agreed to, which is worse than having none — it looks like validation and is not.
See [`guardrails.md`](guardrails.md).

Gate 0's rule is the reconciliation of governance with friction: **the plan is always written; the
signature is asked for only when the agent departed from what the tier already implied.** Nothing
is skipped in silence, and nobody signs a form to confirm the default.

---

## Interrupting mid-flight

A guided loop that can only be corrected at its next gate is a batch job. Real steering happens
when the human notices something halfway through — and the correction has to survive.

**An interjection is an input to the spec, not to the conversation.** If the user says *"wait,
settlement is per transaction, not per batch"* and the agent simply remembers it, the framework
has acquired an undocumented requirement. That is precisely the drift it exists to prevent.

So an interjection is triaged into machinery that already exists:

| What the interjection changes | Route |
|---|---|
| A requirement or acceptance criterion | Canvas §R → **SYNC-1**, re-approve at Gate 6, recompile layer 3 |
| An approach, structure or operation | Canvas §A/§S/§O → **SYNC-1**, back to Build |
| A constraint or edge case | Canvas §Safeguards → SYNC-1 |
| The plan itself — a phase to run or skip | `execution-plan.md`, re-record with `decided_by.actor: human` |
| A preference with no spec impact | Recorded in the cycle notes; the loop continues |

The last row matters as much as the others: **not every interjection is a spec change**, and
treating them all as one would make interrupting expensive enough that nobody does it.

Mechanically: the loop is interruptible between steps, never mid-tool-call. On resume, `engine
route` is consulted again — so an interjection that changed the canvas naturally re-enters at the
phase the change implies, rather than continuing from where it was.

Reason code `SPEC_CHANGED_BY_INTERJECTION`, so that a cycle full of mid-flight corrections is
visible in the Learn step. Frequent interjections mean the Plan step is producing canvases that do
not survive contact with the work — a canvas-quality signal, like exploratory findings.

---

## Artifacts must earn their place

The benchmark's finding, turned into a rule the framework can apply to itself:

> **An artifact exists if something computes against it, or if a human genuinely reads it.**
> Prose written by a model for another model to read is cost without verifiable benefit.

Applied honestly to the current chain:

| Artifact | Consumed by | Verdict |
|---|---|---|
| `research-brief.md` | the PRD, a model | ❌ prose → prose |
| `PRD.md` | architecture and stories, models | ❌ |
| annotated PRD | the architect, a model | ⚠️ only its flags |
| `architecture.md` | the canvas, a model | ⚠️ only the readiness threshold |
| **REASONS Canvas** | `compile-acceptance`, `validate-canvas`, `drift`, Gate 6 | ✅ heavily |
| `execution-plan.md` | `engine route`, and `doctor` for attribution | ✅ *once decisions are attributed* |
| source and tests | gates 7 and 8, mutation | ✅ |
| review reports | Gate 9 severity counts | ⚠️ |

**The canvas is the only upstream artifact anything computes against.** And at L2 there is a
verified duplication: canvas §A, §S and §E cover, at story scope, what `architecture.md` states as
prose — one of them structured and compiled, the other read once.

The tier defaults follow from this rather than from taste. What a tier runs is a question for
[`adaptive-plan.md`](adaptive-plan.md) and Gate 0; what this document fixes is the criterion.

---

## Diagram 1 — the full sequence

```mermaid
sequenceDiagram
    actor H as Human
    participant A as Main agent
    participant E as engine
    participant S as Subagent

    H->>A: /praxis "retry failed settlements"
    A->>E: classify + plan
    E-->>A: execution-plan.md · tier L2 · no departures
    Note over A: Gate 0 recorded, not blocking

    loop until engine route returns done
        A->>E: route
        E-->>A: next command · execution · tier
        alt execution = inline
            A->>A: run the phase in the main context
        else execution = delegated
            A->>S: artifacts in, clean context
            S-->>A: artifact out, no routing advice
        end
        A->>E: verdict --gate N
        E-->>A: pass · fail · report · skipped_env
    end

    A->>H: Gate 6 — sign the canvas
    Note over H,A: blocking at L2+, not configurable
    H-->>A: signed
    A->>E: compile-acceptance
    Note over E: layer 3 emitted before any code exists

    A->>A: Build · Test 8a
    H-)A: "settlement is per transaction"
    Note over A: interjection triaged, not remembered
    A->>E: canvas §R updated · SYNC-1 · recompile
    A->>H: Gate 6 — re-sign
    H-->>A: signed

    A->>S: review ×3, parallel, heavy tier
    S-->>A: findings with verified file:line
    A->>H: Gate 8b — exploratory charter
    H-->>A: 2 findings, both routed to §R
    A->>E: telemetry close cycle
    E-->>H: lesson written, dashboard updated
```

## Diagram 2 — the full process

```mermaid
flowchart TD
    START(["/praxis {intent}"]) --> CLS["engine classify + plan"]
    CLS --> G0{"Gate 0<br/>departs from tier default?"}
    G0 -- "no" --> REC["record, keep going"]
    G0 -- "yes" --> SIGN0["human signs the departure"]
    REC --> PLAN
    SIGN0 --> PLAN

    subgraph PLANNING ["PLAN — only the phases the plan kept"]
        PLAN["discover · plan · validate · architect · design"] --> CANVAS["stories → REASONS Canvas"]
    end

    CANVAS --> G6{"Gate 6 · canvas signature<br/>hard floor at L2+"}
    G6 -- "rejected" --> CANVAS
    G6 -- "signed" --> COMPILE["engine compile-acceptance<br/>layer 3, before any code"]

    COMPILE --> BUILD["DO · build<br/>inline · executor tier"]
    BUILD --> G7{"Gate 7 · computed<br/>lint · types · complexity · cognitive · suite"}
    G7 -- "SYNC-class reason" --> FIXSPEC["fix the canvas, never the code"]
    FIXSPEC --> G6
    G7 -- "pass" --> TEST["CHECK · test<br/>delegated · executor tier"]

    TEST --> G8A{"Gate 8a · computed<br/>coverage · mutation · acceptance · property"}
    G8A -- "fail" --> FIXSPEC
    G8A -- "pass" --> G8B{"Gate 8b · human<br/>chartered exploration"}
    G8B -- "findings" --> FIXSPEC
    G8B -- "clean" --> REVIEW["review ×3<br/>delegated · parallel · heavy tier"]

    REVIEW --> G9{"Gate 9 · 5R<br/>evidence verified · refutation pass"}
    G9 -- "blocking findings" --> BUILD
    G9 -- "pass" --> LEARN["LEARN · project the telemetry"]
    LEARN --> TH{"threshold crossed?"}
    TH -- "no" --> DONE(["cycle closed"])
    TH -- "yes" --> LESSON["lesson written"]
    LESSON --> DONE
    DONE -.->|"JIT into the next PLAN"| START

    INT(["human interjects, any time"]) -.-> TRIAGE{"changes the spec?"}
    TRIAGE -. "yes" .-> FIXSPEC
    TRIAGE -. "no" .-> NOTE["cycle notes, loop continues"]
```

## Diagram 3 — guided versus expert

```mermaid
flowchart LR
    subgraph GUIDED ["Guided — 1 command, 2 to 3 stops"]
        direction TB
        GA(["/praxis 'retry failed settlements'"]) --> GB["engine route drives<br/>every phase"]
        GB --> GC{{"stop: sign the canvas"}}
        GC --> GD["build · test · review<br/>advance automatically"]
        GD --> GE{{"stop: exploratory session"}}
        GE --> GF(["cycle closed"])
        GG(["interject at any moment"]) -.-> GB
    end

    subgraph EXPERT ["Expert — 1 command per phase, zero auto-advance"]
        direction TB
        EA(["/praxis:run classify"]) --> EB(["/praxis:run plan"])
        EB --> EC(["/praxis:run stories"])
        EC --> ED{{"sign the canvas"}}
        ED --> EE(["/praxis:run build"])
        EE --> EF(["/praxis:run test"])
        EF --> EG(["/praxis:run review"])
        EG --> EH(["cycle closed"])
    end

    GUIDED ~~~ EXPERT
```

Both paths run **the same transitions, the same gates and the same verdicts**. The only difference
is who invokes the next step. That is what makes offering both cheap: expert mode is not a second
implementation, it is the auto-advance turned off.

---

## Decisions

### D-0040 · Guided by default; the engine executes the route it computed — accepted · 2026-08-06
**Context** — one L2 cycle requires the user to type eight commands, and `engine route` already
computes each of them deterministically. The human transcribing a lookup adds no information. A
benchmark of a comparable heavyweight framework showed >2× cost for +0.3 quality against a
lightweight one, and command friction is part of that cost.
**Decision** — three modes. Guided is the default: one command with an intent, the loop advances
between phases by executing `engine route`, and stops only at blocking gates. Expert runs one
command per phase with no auto-advance. Unattended advances through everything its autonomy level
permits. The user-facing surface is five commands, budgeted separately from the internal skills and
checked by `doctor`.
**Rejected** — (a) keeping command-per-phase as the only mode: it is the friction the benchmark
punishes, and it makes the human the transport layer for a decision already computed; (b) making
auto-advance a property the agent decides: an agent choosing whether to continue is an agent
routing, which is the antipattern v1.1 removed.
**Consequences** — the common path drops from eight typed commands to one, and expert mode costs
nothing extra because it is the same transitions with auto-advance off. Against it: a loop that
advances by itself is harder to follow than one the user drives, so `status` and the telemetry stop
being conveniences and become the only way to see what happened.

### D-0041 · Approval is conditional; the record and its attribution never are — accepted · 2026-08-06
**Context** — removing friction by not writing artifacts nobody reads would destroy the governance
that makes spec-first work. But asking a human to sign a plan identical to the tier default is
ceremony, and ceremony is what teams route around.
**Decision** — separate the record from the signature. The artifact is always written and every
decision in it carries `decided_by` — actor, identity, the skill used, the model tier, the
evidence. A human signature blocks only where the tier and autonomy level say so. Gate 0 blocks
only when the plan **departs** from the tier default. `doctor` rejects any decision without an
author and reports the agent-decided to human-decided ratio per cycle.
**Rejected** — (a) auto-approving by not writing the artifact: it buys friction reduction with
traceability, which is the wrong trade in a spec-first framework; (b) blocking on every gate at
every tier, which is AI-DLC applied uniformly and is the ceremony this is correcting.
**Consequences** — an agent may decide but never anonymously, so autonomy stays auditable after the
fact and the plan artifact earns its place by being machine-checked rather than merely read.
Against it: attribution is only as good as the agents' honesty in filling it, so `doctor` can check
presence but not truth — a limit worth stating rather than papering over.

### D-0042 · A mid-flight interjection is routed into the spec, not held in the conversation — accepted · 2026-08-06
**Context** — a guided loop correctable only at its next gate is a batch job. Real steering happens
mid-flight. But a verbal correction the agent simply remembers becomes an undocumented requirement,
which is exactly the drift the framework exists to prevent.
**Decision** — the loop is interruptible between steps. An interjection is triaged: spec-affecting
ones become canvas edits routed through SYNC-1 and re-approved at Gate 6; plan-affecting ones
re-record `execution-plan.md` with a human author; the rest go to cycle notes and the loop
continues. On resume, `engine route` is consulted again, so the cycle re-enters at the phase the
change implies. Reason code `SPEC_CHANGED_BY_INTERJECTION`.
**Rejected** — (a) queueing interjections until the next gate: it makes the user wait to correct
something they can already see is wrong, and the work in between is wasted; (b) treating every
interjection as a spec change: it makes interrupting expensive enough that nobody does it, which
returns the loop to being a batch job by another route.
**Consequences** — steering is possible without losing the record, and frequent interjections
become a measurable signal that the Plan step is producing canvases that do not survive contact
with the work. Against it: triage is a judgement made mid-flight, and a misclassified interjection
either bloats the canvas or loses a real requirement in the notes.

### D-0043 · An artifact exists only if something computes against it or a human reads it — accepted · 2026-08-06
**Context** — the benchmark's central finding is that a heavyweight framework bought documentation
rather than quality. Applied to PRAXIS, the upstream chain — research brief, PRD, annotated PRD,
architecture document — is prose written by a model for another model, and at L2 the canvas's §A,
§S and §E already state the same content in structured, compiled form.
**Decision** — an artifact must be consumed by a computation or genuinely read by a human. Prose
between two model calls does not qualify; a model can carry that in context for free. Attribution
is what promotes a record-keeping artifact into a computed one, so `execution-plan.md` qualifies
while a restated architecture does not.
**Rejected** — (a) keeping every artifact because documentation is intrinsically good: that is the
belief the benchmark falsified; (b) deleting the upstream phases outright: at L3 and L4 a human
genuinely reads a PRD, and the phases carry governance the tiers depend on.
**Consequences** — the framework gains a criterion it can apply to its own outputs, and tier
defaults follow from evidence instead of taste. Against it: "genuinely read by a human" is not
checkable, so the rule constrains design discussions rather than being enforceable by `doctor`.

---

## Related

- [`adaptive-plan.md`](adaptive-plan.md) — Gate 0 and which phases run
- [`guardrails.md`](guardrails.md) — Gate 6 as the hard floor, and gate 8b
- [`harness-adapters.md`](harness-adapters.md) — execution modes and model tiers per transition
- [`deterministic-engine.md`](deterministic-engine.md) — `route`, whose output the loop executes
- [`pdcl-loop.md`](pdcl-loop.md) — where interjection frequency surfaces as a signal
- [`../mvp.md`](../mvp.md) — the benchmark that accepts or rejects all of this
- [`../decisions.md`](../decisions.md) — global decision index
