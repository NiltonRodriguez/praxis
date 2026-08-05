# Builder System

The Builder creates custom agents, workflows and templates without modifying framework core
files. It is how a team adapts PRAXIS to its own practice while remaining able to take upstream
changes.

```
/builder:create-agent      → _praxis/agents/{name}.md
/builder:create-workflow   → _praxis/workflows/{phase}/{name}.md  (+ matching command file)
/builder:create-template   → _praxis/templates/{name}.md
```

Definition: [`../_praxis/agents/builder.md`](../_praxis/agents/builder.md).

---

## Example

```
User: /builder:create-agent
PRAXIS: What should this agent do?
User: Review database migrations for safety — data loss, long-running
      locks, backwards compatibility.

→ writes the agent definition   as _praxis/agents/{name}.md
→ writes the invocation wrapper as .gemini/commands/review/{name}.toml
```

The generated agent follows the standard definition format (Role, Phases, Input Artifacts,
Output Artifacts, Scope, Process, Quality Criteria, Helpers), so it is dispatched and scoped the
same way as the built-in sixteen.

---

## The extension contract

The Builder may:

1. **Add rows to the phase transition table** in
   [`../_praxis/governance/orchestration-rules.md`](../_praxis/governance/orchestration-rules.md) §2,
   for new workflows.
2. **Add reason codes** to the verdict schema in §3, for new gate failure modes — and extend the
   verdict-writer script to handle them.
3. **Add agents, workflows and templates** under `_praxis/`.

The Builder may **not**:

- Create an `orchestrator`, `coordinator`, or `router` agent. Routing belongs to the transition
  table. This is the one hard prohibition, and it exists because delegating routing to a persona
  is the failure mode v1.1 was built to remove — see
  [`architecture.md`](architecture.md) § No orchestrator agent.
- Edit framework core files to make an extension work. If an extension requires a core change,
  that is a signal the core is wrong, not that the rule should be bent.

---

## Extending safely

Because reason codes are stable strings consumed by both the routing table and the verdict
writer, adding one means touching three places. The Builder's own process enumerates them:

1. Add the code to `orchestration-rules.md` §3 with its gate and meaning.
2. Add the transition row that responds to it, if the new failure mode should route somewhere
   specific rather than simply blocking.
3. Extend the verdict-writer script so it accepts and persists the code.

Skipping step 3 produces exactly the class of defect this framework has already had once: a
declared mechanism with nothing behind it. When the deterministic engine lands, its `doctor`
command checks this triple for consistency automatically — see
[`design/deterministic-engine.md`](design/deterministic-engine.md).

---

## Note on harness portability

Today `/builder:create-workflow` generates a TOML command file alongside the workflow, which
ties the output to Gemini CLI. In the target structure the workflow is harness-neutral and the
Builder emits one thin invocation wrapper per configured adapter. Any methodology content that
ends up inside an adapter directory is a defect.

See [`design/antigravity-migration.md`](design/antigravity-migration.md).
