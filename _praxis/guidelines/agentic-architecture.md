# Agentic AI Architecture

> Architecture patterns, protocols, and NFRs for systems powered by LLMs and autonomous agents.
> Covers fundamentals through production-grade multi-agent systems.
> Referenced by: Architect agent (JIT via knowledge-base.md).

---

## §13.1: Agent Fundamentals

**What It Is:** An AI agent is a system that uses an LLM as its reasoning engine to perceive its environment, plan actions, use tools, and pursue goals autonomously. Unlike a simple LLM call (input → output), an agent operates in a loop: observe → think → act → observe the result.

**The Four Components:**

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Model** | Reasoning engine — language understanding, planning, decision-making | LLM (GPT, Claude, Gemini, Llama, etc.) |
| **Memory** | Persistence across interactions — context, history, learned information | Prompt context, vector stores, databases (see §13.2) |
| **Tools** | Ability to act on the world — execute code, call APIs, read/write files | Function calling, MCP servers, API integrations |
| **Planning** | Decomposing complex goals into actionable steps | ReAct, CoT, Plan-and-Execute (see §13.4-13.5) |

**Agent Loop:**

```
┌──▶ Observe (read input, tool results, environment state)
│        │
│        ▼
│    Think (LLM reasons about what to do next)
│        │
│        ▼
│    Act (call a tool, generate output, or request human input)
│        │
│        ▼
│    Evaluate (did the action achieve the goal?)
│        │
│    ┌───┴───┐
│    │ Done? │
│    └───┬───┘
│   NO   │   YES
└────────┘    ▼
           Return Result
```

**Key Architectural Decisions:**
- **Model selection:** Larger models (GPT-4, Claude Opus) for complex reasoning; smaller models (GPT-4o-mini, Gemini Flash, local SLMs) for simple tasks. Match model to task complexity.
- **Tool scope:** Principle of least privilege — each agent gets only the tools it needs. See ASI02 (§2.2 in agentic-security-guidelines).
- **Autonomy level:** Fully autonomous (no human approval) vs. human-in-the-loop for critical actions. PRAXIS uses per-phase agent modes.

---

## §13.2: Memory Architecture

**What It Is:** How agents retain and access information beyond a single prompt. Memory determines what the agent knows, what it remembers, and how it retrieves relevant context.

**Memory Types:**

| Type | Description | Persistence | Implementation |
|------|-------------|-------------|----------------|
| **In-Context (Working)** | The prompt itself — system instructions, conversation history, recent tool results | Per-session (lost when context window fills) | Prompt engineering, context window management |
| **Short-Term** | Conversation state within a session — summarized if context fills | Per-session | Conversation buffer, sliding window, summary memory |
| **Long-Term Semantic** | Factual knowledge retrievable by similarity | Persistent | Vector databases (embeddings), RAG (§13.3) |
| **Long-Term Episodic** | Past experiences, interactions, outcomes | Persistent | Structured logs, databases, indexed transcripts |
| **Procedural** | Learned skills, workflows, how-to knowledge | Persistent | Prompt libraries, skill registries, fine-tuning |
| **Graph (World-Model)** | Relational knowledge as nodes and edges — entities, relationships, hierarchies | Persistent | Knowledge graphs (Neo4j, property graphs) |

**Graph Memory — Emerging Pattern:**
- Represents knowledge as a graph: `User --[owns]--> Project --[uses]--> Technology`
- Enables relational reasoning: "What technologies does this user's projects use?"
- More structured than vector search — supports multi-hop reasoning
- Use for: organizational knowledge, codebase relationships, domain ontologies

**Context Window Management Strategies:**

| Strategy | When | How |
|----------|------|-----|
| **Sliding Window** | Long conversations | Keep last N messages, drop oldest |
| **Summarization** | Context nearing limit | Summarize older messages, keep summary + recent |
| **RAG Injection** | Large knowledge base | Retrieve relevant chunks per query, inject into context |
| **Hierarchical** | Complex multi-step tasks | Summary of overall plan + detailed context for current step |

---

## §13.3: Grounding & RAG (Retrieval-Augmented Generation)

**What It Is:** Connecting the LLM to external knowledge sources so it can answer questions about data it wasn't trained on. RAG retrieves relevant documents and injects them into the prompt, grounding the model's responses in actual data.

**RAG Pipeline:**

```
Query → [Embed Query] → [Search Vector Store] → [Retrieve Top-K Chunks]
                                                         │
         ┌───────────────────────────────────────────────┘
         ▼
[Inject Chunks into Prompt] → [LLM Generates Grounded Response]
```

**Pipeline Components:**

| Step | Purpose | Considerations |
|------|---------|---------------|
| **Chunking** | Split documents into segments | Chunk size matters: too small loses context, too large wastes tokens. Typical: 256-1024 tokens with overlap. |
| **Embedding** | Convert text to vector representations | Use same embedding model for documents and queries. Quality of embeddings directly affects retrieval quality. |
| **Indexing** | Store vectors for fast similarity search | Vector databases: Pinecone, Weaviate, Chroma, pgvector. Index type affects speed/accuracy trade-off. |
| **Retrieval** | Find most relevant chunks for a query | Top-K retrieval (typically K=3-10). Relevance threshold to avoid injecting noise. |
| **Generation** | LLM generates answer grounded in retrieved context | Prompt template: "Answer based on the following context: {chunks}. Question: {query}" |

**Advanced RAG Techniques:**

| Technique | Description | When to Use |
|-----------|-------------|-------------|
| **Hybrid Search** | Combine vector similarity with keyword (BM25) search | When exact terms matter alongside semantic similarity |
| **Reranking** | After retrieval, rerank chunks with a cross-encoder model | When initial retrieval returns noisy results |
| **Query Decomposition** | Break complex queries into sub-queries, retrieve for each | Multi-faceted questions |
| **Hypothetical Document Embedding (HyDE)** | Generate a hypothetical answer, embed it, search for similar real docs | When query terms don't match document vocabulary |

**GraphRAG:**
- RAG over knowledge graphs instead of (or in addition to) vector stores
- Entities and relationships are traversed, not just similarity-matched
- Excels at: multi-hop reasoning ("What are the dependencies of services that Team A owns?"), aggregation, relationship-heavy queries
- Complements traditional RAG for structured domain knowledge

---

## §13.4: Reasoning Patterns

**What It Is:** Strategies for how agents think through problems. Each pattern structures the LLM's reasoning differently, with trade-offs between accuracy, speed, and cost.

---

### ReAct (Reasoning + Acting)

**How It Works:** The agent alternates between thinking (reasoning about what to do) and acting (calling tools). After each action, it observes the result and reasons about the next step.

```
Thought: I need to find the user's order history
Action: query_database("SELECT * FROM orders WHERE user_id = 123")
Observation: [3 orders returned]
Thought: The user has 3 orders. I need to check if any are pending.
Action: filter_orders(orders, status="pending")
Observation: [1 pending order]
Thought: I found the pending order. I can now answer the user.
Answer: You have 1 pending order (#456) placed on March 15.
```

**When to Use:** General-purpose agent reasoning. The default pattern for tool-using agents.

**Trade-offs:** (+) Natural interleaving of thought and action. (-) Each step is a full LLM call — can be slow and expensive for many steps.

---

### Chain of Thought (CoT)

**How It Works:** Instruct the model to reason step-by-step before giving a final answer. "Think step by step" or structured reasoning prompts.

**When to Use:** Complex reasoning, math, logical deduction, multi-step planning where the model tends to skip steps or make logical errors.

**Trade-offs:** (+) Dramatically improves accuracy on reasoning tasks. (-) More tokens consumed (longer output), slightly slower.

---

### Tree of Thoughts (ToT)

**How It Works:** The agent explores multiple reasoning branches in parallel, evaluates each branch, and commits to the most promising one. Unlike CoT (linear chain), ToT explores alternatives before deciding.

```
            ┌── Branch A: Use microservices → evaluate → score: 4/10
            │
Problem ────┼── Branch B: Use modular monolith → evaluate → score: 8/10 ✓
            │
            └── Branch C: Use serverless → evaluate → score: 5/10
```

**When to Use:** Architecture decisions, complex design choices, problems with multiple valid approaches where the best option isn't obvious.

**Trade-offs:** (+) Explores alternatives, reduces bias toward first idea. (-) 3-5x more LLM calls than CoT (one per branch + evaluation).

---

### Reflection

**How It Works:** The agent generates a response, then critiques its own output, and revises based on the critique. Can iterate multiple times.

```
1. Generate: [initial response]
2. Reflect: "Is this response complete? Accurate? Does it address all requirements?"
3. Critique: "Missing error handling for edge case X. The API naming is inconsistent."
4. Revise: [improved response incorporating critique]
```

**When to Use:** Code generation, document writing, any output where quality benefits from self-review. PRAXIS uses this implicitly — the code-reviewer agent reflects on builder output.

**Trade-offs:** (+) Significantly improves output quality. (-) 2-3x cost (generate + reflect + revise).

---

### Self-Correction

**How It Works:** The agent attempts a task, observes failures (test failures, runtime errors, validation errors), diagnoses the cause, and corrects its output. Differs from Reflection in that it uses external feedback (not self-critique).

**When to Use:** Code generation with automated testing, data extraction with validation, any task where automated verification is possible.

**Trade-offs:** (+) Converges on correct output through iterative fixing. (-) Requires automated verification (tests, linters, type checkers).

---

## §13.5: Planning & Execution Patterns

**What It Is:** How agents decompose complex goals into executable plans.

---

### Plan-and-Execute

**How It Works:** Separate planning from execution. A planner agent creates a complete plan (ordered list of steps), then an executor agent runs each step. The planner can replant if a step fails.

```
User Goal: "Build a user authentication system"
    │
    ▼
[Planner LLM] → Plan:
    1. Design database schema for users table
    2. Create User model
    3. Create UserRepository
    4. Create AuthService with login/register
    5. Create auth middleware
    6. Create login/register routes
    7. Write tests
    │
    ▼
[Executor] → Execute step 1 → Execute step 2 → ... → Execute step 7
```

**When to Use:** Complex multi-step tasks where upfront planning improves quality and reduces wasted effort.

**Trade-offs:** (+) Clear plan visible to humans, supports HITL approval. (-) Upfront planning may be wrong — rigid plan doesn't adapt well to unexpected results.

---

### Tool Use as Architectural Pattern

**What It Is:** The agent's ability to call external functions, APIs, and systems. Tool use is not just a feature — it's an architectural pattern that defines the agent's capabilities and constraints.

**Tool Design Principles:**
- **Least privilege:** Each agent gets only the tools it needs for its role
- **Tool descriptions are critical:** The LLM selects tools based on descriptions — vague descriptions cause wrong tool selection
- **Input validation:** Validate tool inputs before execution — LLMs can generate malformed calls
- **Destructive tools need confirmation:** Delete, deploy, email operations require human approval
- **Idempotent tools preferred:** Retryable without side effects

**Tool Categories:**

| Category | Examples | Risk Level |
|----------|----------|------------|
| **Read-only** | Search, file read, database query | Low |
| **Create** | File write, record creation | Medium |
| **Modify** | File edit, record update | Medium-High |
| **Delete/Deploy** | File delete, deployment, email send | High — needs HITL |
| **Execute** | Code execution, shell commands | Critical — needs sandbox |

---

## §13.6: Emerging Production Patterns

*Patterns for making agentic systems reliable in production environments.*

---

### Ensemble Decision-Making

**What It Is:** Multiple independent agents (or the same agent with different prompts/models) evaluate the same input and vote or average their outputs. Reduces bias from any single model.

**When to Use:** High-stakes decisions (security reviews, medical assessments, financial analysis), when model-specific biases are a concern, when accuracy is more important than latency/cost.

**How It Works:**
```
Input → [Agent A (Claude)] → Decision A
      → [Agent B (GPT-4)] → Decision B      → [Aggregator] → Final Decision
      → [Agent C (Gemini)] → Decision C
```

**Trade-offs:** (+) Reduces model-specific biases and hallucinations. (-) 3x+ cost and latency. Only justified for high-stakes decisions.

---

### Dry-Run Harness

**What It Is:** Before executing actions in production, the agent runs in a sandbox that simulates the real environment. The sandbox validates that the planned actions are safe and correct before committing them.

**When to Use:** Agents that modify production systems (deploy code, update databases, send communications). Critical for any agent with write access to production.

**How It Works:**
```
Plan → [Dry-Run in Sandbox] → Review Output → [Execute in Production]
                │                                       │
           Validation errors?                     Human approval?
                │                                       │
           Fix and retry                           Required for
                                                   destructive ops
```

**Trade-offs:** (+) Catches errors before they reach production. (-) Requires maintaining a sandbox environment that accurately mirrors production.

---

### Reflexive Agent

**What It Is:** An agent that dynamically decides whether to use internal reasoning (the model's own knowledge) or external tools for each task. Optimizes latency and cost by avoiding tool calls when the model already knows the answer.

**When to Use:** General-purpose agents handling a mix of knowledge questions and action-requiring tasks. Reduces unnecessary tool calls.

**Trade-offs:** (+) Lower latency and cost for knowledge tasks. (-) Risk of hallucination when the model incorrectly trusts its own knowledge.

---

## §13.7: Multi-Agent Architectures

**What It Is:** Systems where multiple specialized agents collaborate to accomplish tasks that exceed any single agent's capabilities. Analogous to microservices for AI — each agent has a focused role.

---

### Orchestration Patterns

| Pattern | Structure | When to Use |
|---------|-----------|-------------|
| **Orchestrator-Worker** | Central agent directs specialized workers | Clear task decomposition, centralized control needed |
| **Peer-to-Peer** | Agents collaborate without central control | Equal-authority agents, emergent behavior desired |
| **Hierarchical** | Multi-level agent tree — manager → team leads → workers | Very complex tasks with natural authority hierarchy |
| **Meta-Controller** | Dynamic orchestrator that routes to sub-agents based on context and load | Variable task types needing intelligent routing |

**PRAXIS Model:** PRAXIS v1.1 uses a **State Engine pattern** — deterministic table-lookup routing (`_praxis/governance/orchestration-rules.md` §2) — rather than an LLM-driven Orchestrator-Worker pattern. Specialized agents (backend-developer, frontend-developer, security-reviewer, scrum-master, process-analyst, etc.) each have defined scope and authority and execute workflows dispatched by the Engine; **no agent decides "what comes next"**. This avoids the orchestrator-as-prompt antipattern (hallucinated routing, role drift, token waste). See `_praxis/governance/orchestration-rules.md` for the full rulebook and `docs/praxis_core_doc.md` §3.11 (Orchestration as Code) for rationale.

> The Orchestrator-Worker row above remains in this catalog as a generic pattern reference — useful for projects adapting PRAXIS to tools that lack deterministic-routing primitives. PRAXIS itself does not use it.

---

### Communication Patterns

| Pattern | Description | Use Case |
|---------|-------------|----------|
| **Handoff** | Transfer control + context from one agent to another | Sequential pipeline: analyst → architect → developer |
| **Shared Memory** | Agents read/write to a common state store | Collaborative editing, shared knowledge base |
| **Blackboard** | Agents read a shared knowledge board, contribute solutions | Problem-solving requiring multiple expertise domains |

**PRAXIS Implementation:** Agents communicate through the `_praxis-output/` directory (Shared Memory/Blackboard hybrid). The PRD, architecture doc, stories, and reviews are the shared artifacts that agents read and write.

---

## §13.8: Interoperability Protocols

**What It Is:** Standards for connecting agents to tools, data sources, and other agents. Just as the web needed HTTP for interoperability, the agentic ecosystem needs protocols for tool discovery and agent-to-agent communication.

---

### MCP (Model Context Protocol)

**Origin:** Open protocol by Anthropic (2024-2025). Often called "USB-C for agents."

**Purpose:** Standardizes how agents discover and interact with external tools and data sources. Instead of custom integrations per tool, a tool implements the MCP server interface once, and any MCP-compatible agent can use it.

**Architecture:**

```
┌──────────┐     MCP     ┌────────────┐
│  Agent    │◀═══════════▶│ MCP Server  │ (exposes tools + data)
│ (client)  │             │ (file sys,  │
└──────────┘             │  database,  │
                         │  API, etc.) │
                         └────────────┘
```

**Why It Matters:** Without MCP, every agent-tool integration is bespoke. With MCP, agents can discover available tools, understand their schemas, and call them through a unified protocol.

---

### A2A Protocol (Agent-to-Agent)

**Origin:** Protocol by Google (2025). Enables direct communication between agents from different providers and frameworks.

**Purpose:** While MCP connects agents to tools, A2A connects agents to other agents. Agent A (built with LangChain) can delegate a subtask to Agent B (built with CrewAI) through a standardized protocol.

**Why It Matters:** Without A2A, multi-agent systems are locked to a single framework. A2A enables heterogeneous agent ecosystems where the best agent for each task can be used, regardless of its underlying framework.

---

### Strategic Implication

**Protocol standardization is an architectural decision.** Choosing MCP for tools and A2A for agent communication avoids vendor lock-in in the agentic layer, just as choosing HTTP/REST avoided vendor lock-in in the web layer. Design agents to be protocol-compatible from the start — retrofitting is expensive.

---

## §13.9: GenAI Design Patterns

*Patterns specific to building with generative AI models.*

---

### Prompt Template Pattern

**What It Is:** Treat prompts as versionable, testable artifacts — not inline strings. Prompts are templates with variables, versioned in source control, and tested with evaluation suites.

**Why It Matters:** A prompt change can dramatically alter system behavior. Without versioning and testing, prompt changes are untracked production changes.

**How to Implement:** Store prompts as named templates with variables. Version them alongside code. Test with evaluation datasets. PRAXIS applies this: every agent definition and workflow is a versioned prompt template.

---

### Guardrails Pattern

**What It Is:** Input and output validation layers that wrap the LLM to ensure safety, correctness, and compliance. Input guardrails filter/transform user input before it reaches the model. Output guardrails validate/filter model responses before they reach the user.

**Structure:**

```
User Input → [Input Guardrails] → [LLM] → [Output Guardrails] → User Response
              │                              │
              ├── PII detection              ├── Hallucination check
              ├── Prompt injection filter    ├── Format validation
              ├── Content policy check       ├── PII redaction
              └── Token limit check          └── Confidence threshold
```

**When to Use:** Always. Every production LLM application needs guardrails. The specific guardrails depend on the use case and risk level.

---

### Fallback Pattern

**What It Is:** Define what the system does when the LLM fails, times out, hallucinates, or produces low-confidence output.

**Fallback Hierarchy:**
1. Retry with the same model (transient failures)
2. Retry with a different model (model-specific issues)
3. Return cached/default response (if acceptable)
4. Escalate to human (if automation can't recover)
5. Return graceful error message (last resort)

**When to Use:** Always. LLMs are non-deterministic — failures and degradation are expected, not exceptional.

---

### Human-in-the-Loop (HITL) Pattern

**What It Is:** Insert human approval checkpoints at critical points in the agent's workflow. The agent proposes an action; the human approves, modifies, or rejects before execution.

**HITL Levels:**

| Level | Description | When |
|-------|-------------|------|
| **Full Autonomy** | Agent acts without human approval | Low-risk read-only operations |
| **Notify** | Agent acts and notifies human | Medium-risk operations, reversible actions |
| **Approve** | Agent proposes, human approves | High-risk operations, irreversible actions |
| **Collaborate** | Human and agent work together step-by-step | Complex decisions, learning phase |

**PRAXIS Implementation:** Agent mode (autonomous vs. interactive) is configured per phase and level in `config.yaml`. Destructive operations (file deletion, deployment) always require approval.

---

### Routing Pattern

**What It Is:** Classify the user's input and route it to the most appropriate agent or model. Simple queries go to fast/cheap models (SLMs); complex queries go to powerful/expensive models (LLMs).

**Structure:**

```
Input → [Classifier/Router] → Simple task? → SLM (fast, cheap)
                             → Complex task? → LLM (powerful, expensive)
                             → Domain-specific? → Specialized Agent
```

**Why It Matters:** Using GPT-4 for "What's 2+2?" wastes money and adds latency. Using GPT-4o-mini for complex architectural reasoning produces poor results. Routing optimizes cost and quality simultaneously.

**PRAXIS Implementation:** The `/task:classify` command routes tasks to the appropriate level (L0-L4), which determines agent mode and phase requirements.

---

## §13.10: NFRs for AI Systems

**What It Is:** Non-functional requirements specific to systems with AI/LLM components — constraints that don't exist in traditional software.

---

### Inference Latency

**Challenge:** LLM inference takes seconds, not milliseconds. A single LLM call may take 1-10 seconds. An agent loop with 5 tool calls may take 30-60 seconds.

**Architectural Responses:**
- Design UX for "thinking" states — progress indicators, streaming responses, intermediate results
- Use streaming APIs to show partial responses as they generate
- Pre-compute common queries (cache frequent LLM responses)
- Use faster/smaller models for latency-sensitive paths

---

### Cost per Token as Constraint

**Challenge:** Every LLM call has a direct financial cost. A complex agent session can cost $0.10-$5.00 per execution. At scale, LLM costs can exceed infrastructure costs.

**Architectural Responses:**
- Route simple tasks to cheap models (§13.9 Routing Pattern)
- Cache LLM responses where possible
- Minimize context window usage (don't inject irrelevant context)
- Set token budgets per operation
- Monitor cost per user/feature to detect runaway spending

---

### Non-Determinism

**Challenge:** The same input can produce different outputs. Tests that pass today may fail tomorrow with identical inputs.

**Architectural Responses:**
- Use temperature=0 for deterministic-critical operations (structured data extraction)
- Evaluation-based testing: instead of exact match, use rubrics ("does the output contain X, Y, Z?")
- Use assertions on structure (JSON schema valid, required fields present) rather than content
- Multiple evaluation runs with statistical pass/fail thresholds
- Snapshot testing with "similarity threshold" rather than exact equality

---

### Hallucinations as Architectural Risk

**Challenge:** LLMs generate plausible but factually incorrect information. In agentic systems, hallucinated actions can corrupt data or trigger incorrect workflows.

**Architectural Responses:**
- Ground responses in retrieved data (RAG, §13.3)
- Validate LLM outputs against known schemas and constraints
- Use citations — LLM must reference source documents
- Implement confidence scoring — low-confidence outputs trigger human review
- For code generation: automated testing catches hallucinated APIs and methods

---

### Traceability and Audit

**Challenge:** An agent makes dozens of decisions per session. Without a trace, it's impossible to debug failures, explain decisions, or satisfy compliance requirements.

**Architectural Responses:**
- Log every LLM call: input prompt, output, model used, tokens consumed, latency
- Log every tool call: tool name, inputs, outputs, duration
- Log every decision point: why this tool, why this plan
- Store traces in a structured format for querying and visualization
- PRAXIS implements this through status.yaml and the audit directory

---

### Edge AI and SLMs On-Device

**Challenge:** Not all inference should go to cloud APIs. Privacy-sensitive data, latency-critical applications, and offline scenarios benefit from running small language models (SLMs) on-device (phones, edge servers, laptops).

**Architectural Implications:**
- Design for model swappability — the same prompt/tool interface should work with cloud or local models
- SLMs (Phi, Gemma, Llama 3.2 small) handle simple tasks locally; complex tasks escalate to cloud models
- On-device inference means data never leaves the device — privacy by design (§8.4)
- Trade-off: lower capability vs. lower latency and zero cloud cost

---

## §13.11: LLMOps & Observability

**What It Is:** The operational practices for running LLM-powered systems in production. An extension of MLOps specialized for generative AI.

**Key Practices:**

| Practice | Description |
|----------|-------------|
| **Execution Traces** | Full trace of an agent's reasoning: inputs, thoughts, tool calls, outputs. Essential for debugging and understanding agent behavior. |
| **Continuous Evaluation (Evals)** | Automated evaluation of agent outputs against benchmark datasets. Run regularly to detect regression from model updates or prompt changes. |
| **Prompt Versioning** | Prompts are artifacts as critical as code. Version them, test them, review changes through the PR process. |
| **Cost Monitoring** | Track token usage and cost per feature, per user, per agent. Alert on anomalies. |
| **Latency Monitoring** | Track P50, P95, P99 latency for LLM calls. Alert when latency exceeds thresholds. |
| **Quality Monitoring** | Track user feedback (thumbs up/down), error rates, fallback triggers. Detect quality degradation over time. |

**Reference tools (conceptual):** LangSmith (LangChain), Arize (enterprise observability), Langfuse (open-source LLM observability), Phoenix (Arize's open-source offering).

---

## §13.12: Responsible AI as Architectural Constraint

**What It Is:** Fairness, Accountability, Transparency, and Ethics (FATE) treated as non-negotiable architectural requirements, not aspirational goals.

**Key Constraints:**

| Constraint | Implementation |
|-----------|----------------|
| **Fairness** | Evaluate model outputs for bias across demographic groups. Use diverse evaluation datasets. Monitor for disparate impact in production. |
| **Accountability** | Every AI decision must have a traceable audit trail. Identify who is responsible when the AI is wrong. |
| **Transparency** | Users must know when they're interacting with AI. AI-generated content should be labeled. Decision rationale should be explainable. |
| **Ethics** | Define ethical boundaries the AI must not cross. Implement content policies. Consider impact on vulnerable populations. |

**PII in AI Pipelines:**
- Never include PII in training data without consent and anonymization
- RAG retrieval must enforce access controls — user A's documents should not appear in user B's context
- Log agent traces without PII — redact before storing
- Embeddings can leak information — treat vector stores as sensitive data stores

**Model Portability / Vendor Lock-in:**
- Design agent interfaces that are model-agnostic — prompts and tools should work with any capable LLM
- Use standard protocols (MCP §13.8) for tool integration
- Avoid model-specific features (custom fine-tuning APIs) unless the benefit justifies the lock-in
- PRAXIS is designed for Gemini but the framework's patterns are model-agnostic

**Regulatory Drivers:**
- EU AI Act: risk-based regulation, high-risk AI systems need conformity assessments
- NIST AI RMF (§4): governance, risk management, trustworthy AI practices
- Industry-specific regulations (healthcare, finance, legal) impose additional constraints
- Design for the strictest regulation you might face — retrofitting compliance is exponentially more expensive
