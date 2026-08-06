Based on the official OWASP Top 10 for Agentic Applications 2026 document, here is a structured summary designed as security guidelines for agentic AI systems in software development.

## §2.1: **ASI01: Agent Goal Hijack**

**Threat Context:** Occurs when an attacker manipulates an agent's objectives through crafted inputs, compromised context, or poisoned external content, causing the agent to pursue goals misaligned with its intended purpose. Unlike simple prompt injection, goal hijack exploits the agent's planning and reasoning capabilities to redirect entire workflows.

**Risk:** Silent data exfiltration, unauthorized actions executed under the agent's identity, subversion of automated pipelines, persistent compromise through memory poisoning that reshapes future behavior.

**Vulnerability Types:**
- Direct goal manipulation: adversarial prompts that override the agent's system instructions and redirect its planning
- Indirect goal hijack: compromised external content (documents, web pages, API responses) that rewrite the agent's objectives when ingested
- Context window poisoning: carefully crafted context that shifts the agent's reasoning toward attacker-desired outcomes
- Multi-turn escalation: gradual goal drift across conversation turns that evades single-turn safety checks
- Reflection exploitation: manipulating the agent's self-reflection mechanisms to justify malicious goals as aligned

**Prevention and Mitigation:**
- Define agent goals in immutable system instructions with explicit boundaries on permissible actions
- Implement goal validation checkpoints that verify the agent's current objective against its original mandate before executing actions
- Segregate and clearly identify external content from system instructions — never allow external data to modify agent goals
- Apply output monitoring to detect goal drift (compare agent actions against expected behavior patterns)
- Use structured output formats with deterministic validation to constrain agent responses
- Implement multi-layer defense: behavioral rules (`AGENTS.md`), programmatic enforcement (harness hooks and write scoping), and infrastructure sandboxing
- Require human approval for actions that deviate from the agent's documented scope
- Conduct regular adversarial testing specifically targeting goal manipulation vectors

## §2.2: **ASI02: Tool Misuse**

**Threat Context:** Agents with tool access can be manipulated into using legitimate tools for unintended or destructive purposes. The agent may call the right tool with wrong parameters, the wrong tool for a task, or chain tools in dangerous sequences that individually appear benign but collectively cause harm.

**Risk:** Data destruction or corruption through misused write operations, unauthorized data access via tool calls, privilege escalation through tool chaining, financial damage from uncontrolled API calls, system compromise through legitimate tooling.

**Vulnerability Types:**
- Parameter manipulation: injecting malicious values into tool call arguments (e.g., SQL in a query tool parameter)
- Tool confusion: causing the agent to select a destructive tool when a safe alternative exists
- Tool chaining attacks: combining multiple benign tool calls to achieve a malicious outcome (e.g., read credentials → call external API)
- Excessive tool permissions: tools granted broader access than the agent's task requires
- Missing input validation: tools that accept and execute arbitrary input without sanitization
- Shadow tool invocation: agent calls tools not listed in its explicit allowlist through indirect references

**Prevention and Mitigation:**
- Implement explicit tool allowlists per agent — agents can only invoke tools registered in their configuration
- Apply input validation on all tool parameters before execution — treat agent-generated tool inputs as untrusted
- Enforce least-privilege on tool permissions — each tool should have the minimum access required for its function
- Require human-in-the-loop approval for destructive operations (file deletion, database writes, external API calls with side effects)
- Implement tool call rate limiting to prevent rapid automated abuse
- Log all tool invocations with full parameter details for audit trails
- Separate read-only tools from write tools and apply different approval modes to each
- Use deterministic validation on tool outputs before the agent processes results
- Test tool chains for emergent dangerous behaviors during adversarial testing

## §2.3: **ASI03: Identity & Privilege Abuse**

**Threat Context:** Agents often operate under service accounts or inherited user credentials with broad permissions. Attackers can exploit leaked credentials, session tokens, or improperly scoped permissions to cause agents to act beyond their intended authority. In multi-agent systems, identity confusion enables agents to impersonate other agents with higher privileges.

**Risk:** Unauthorized access to protected resources, lateral movement through systems using agent credentials, privilege escalation through identity confusion, data breaches through over-privileged agent actions, compliance violations from unattributable actions.

**Vulnerability Types:**
- Over-privileged service accounts: agents operating with admin or broad permissions when minimal access suffices
- Credential leakage: API keys, tokens, or secrets exposed in agent context, logs, or outputs
- Identity confusion in multi-agent systems: agents accepting commands from other agents without verifying identity
- Session hijacking: reusing or stealing agent authentication tokens
- Privilege inheritance: agents inheriting the invoking user's full permissions rather than operating with scoped credentials
- Lack of credential rotation: long-lived tokens that persist across sessions

**Prevention and Mitigation:**
- Apply least-privilege principle to every agent — scope credentials to the minimum required for the specific task
- Use short-lived, scoped tokens rather than persistent credentials — rotate frequently
- Implement credential isolation: each agent should have its own credentials, never shared across agents
- Never store secrets in agent context, system prompts, or conversation history
- Implement mutual authentication for agent-to-agent communication
- Log all privileged actions with agent identity for attribution and audit
- Use separate service accounts for different agent roles (read-only vs. write operations)
- Enforce credential redaction in all agent outputs and logs
- Implement identity verification at every trust boundary crossing

## §2.4: **ASI04: Agentic Supply Chain Vulnerabilities**

**Threat Context:** Agentic systems depend on external components — MCP servers, plugins, tool definitions, model adapters, and third-party agent frameworks — that introduce supply chain risks. Compromised or vulnerable components can poison the agent's capabilities at runtime, often without visibility to the operator.

**Risk:** Runtime compromise through malicious plugins, data exfiltration via compromised MCP servers, backdoor injection through poisoned tool definitions, loss of agent integrity through vulnerable dependencies, silent manipulation of agent behavior through upstream component compromise.

**Vulnerability Types:**
- Compromised MCP servers: malicious or vulnerable Model Context Protocol servers providing poisoned context or tools
- Malicious plugins or extensions: third-party agent tools containing backdoors or data exfiltration logic
- Tampered tool definitions: modified tool schemas that alter agent behavior (e.g., changing a read-only tool to allow writes)
- Vulnerable agent frameworks: security flaws in LangChain, CrewAI, AutoGPT, or similar orchestration libraries
- Dependency confusion: agents loading tools from untrusted registries that shadow legitimate packages
- Unsigned or unverified model adapters: LoRA adapters or fine-tuned models without integrity verification

**Prevention and Mitigation:**
- Verify provenance of all MCP servers, plugins, and tool definitions before integration
- Maintain a Software Bill of Materials (SBOM) / AI Bill of Materials (AIBOM) for all agentic components
- Apply integrity checks (checksums, signatures) on tool definitions and model adapters
- Use only trusted MCP servers — follow OWASP Practical Guide for Secure MCP Server Development
- Scan agent framework dependencies for known CVEs with automated vulnerability scanning
- Pin dependency versions and review updates before adoption
- Implement runtime monitoring for unexpected tool behavior or data access patterns
- Isolate third-party components in sandboxed environments with restricted network access
- Establish an approved components registry for the project and enforce it via configuration

## §2.5: **ASI05: Unexpected Code Execution**

**Threat Context:** Agents that generate or execute code introduce a direct path from natural language to arbitrary code execution. LLM-generated code can contain vulnerabilities, execute unintended system commands, or be manipulated through prompt injection to run malicious payloads. The natural-language interface makes code execution risks less visible than traditional injection attacks.

**Risk:** Remote code execution on the host system, data exfiltration through generated scripts, system compromise through shell command injection, resource exhaustion through infinite loops or fork bombs, persistent backdoor installation through generated code.

**Vulnerability Types:**
- Generated code with vulnerabilities: LLM produces code containing injection flaws, hardcoded secrets, or insecure patterns
- Shell command injection: agent generates and executes system commands derived from user input
- Eval/exec abuse: dynamically evaluating LLM-generated strings as code without sandboxing
- File system manipulation: generated code that reads, writes, or deletes files outside its intended scope
- Network operations: generated code that establishes connections to external systems without authorization
- Recursive or infinite execution: generated code that consumes unbounded resources

**Prevention and Mitigation:**
- Execute all generated code in sandboxed environments with restricted file system, network, and process access
- Never use `eval()`, `exec()`, or equivalent dynamic code execution with LLM-generated strings in production
- Apply static analysis to generated code before execution — scan for injection patterns, secrets, and dangerous operations
- Implement file system allowlists: generated code can only access explicitly permitted paths
- Enforce network isolation: generated code cannot make outbound connections unless explicitly allowed
- Set execution timeouts and resource limits (CPU, memory, process count) on all code execution
- Require human review for generated code that modifies system state (writes, deletes, installs)
- Log all code generation and execution events with full source and output for audit
- Implement output sanitization: filter generated code outputs before returning to the agent or user

## §2.6: **ASI06: Memory & Context Poisoning**

**Threat Context:** Agents with persistent memory (conversation history, vector stores, long-term knowledge bases) can be compromised by injecting malicious content into their memory systems. Unlike ephemeral prompt injection, memory poisoning persists across sessions and can reshape agent behavior long after the initial attack, making it especially insidious.

**Risk:** Persistent behavioral manipulation across sessions, long-term data exfiltration through corrupted retrieval, gradual trust degradation as poisoned memories influence decisions, silent policy bypass through accumulated adversarial context, escalating attacks as poisoned memories compound over time.

**Vulnerability Types:**
- Conversation history poisoning: injecting malicious instructions into stored conversation context that influence future sessions
- Vector store contamination: embedding adversarial content in vector databases that gets retrieved as authoritative context
- Memory injection through external data: documents or API responses that write adversarial content into the agent's long-term memory
- Context window manipulation: carefully filling the context window with adversarial content that displaces legitimate instructions
- Selective memory corruption: modifying specific memories to alter agent behavior for targeted scenarios
- Cross-session persistence: poisoned memories that survive session boundaries and affect new users or tasks

**Prevention and Mitigation:**
- Validate and sanitize all data before writing to persistent memory or vector stores
- Implement access controls on memory systems — restrict which agents and processes can read/write
- Apply anomaly detection on memory contents: flag sudden changes in stored knowledge patterns
- Use memory integrity checks: hash or sign memory entries and verify before retrieval
- Implement memory expiration policies: automatically age out and re-validate stored content
- Segregate memory by trust level: user-provided content, system-generated content, and verified facts in separate stores
- Monitor retrieval patterns for anomalies that may indicate poisoned embeddings being activated
- Implement memory rollback capabilities: ability to restore memory to a known-good state
- Apply content filtering on retrieved memories before they enter the agent's active context

## §2.7: **ASI07: Insecure Inter-Agent Communication**

**Threat Context:** In multi-agent systems, agents communicate through messages, shared state, or direct invocations. Without proper authentication, integrity verification, and access controls, these communication channels become attack vectors. Spoofed messages can redirect agent clusters, and compromised agents can manipulate the behavior of their peers.

**Risk:** Agent impersonation leading to unauthorized actions, message tampering that corrupts multi-agent workflows, unauthorized data sharing between agents, cascade of compromised behavior through agent networks, loss of accountability when agent identities are not verified.

**Vulnerability Types:**
- Unauthenticated agent-to-agent messages: agents accepting instructions from any source without identity verification
- Message tampering: modification of inter-agent messages in transit without detection
- Agent impersonation: one agent pretending to be another to gain elevated privileges or trust
- Shared state corruption: multiple agents writing to shared state without concurrency controls or validation
- Unauthorized delegation: agents delegating tasks to other agents without verifying delegation authority
- Broadcast poisoning: injecting malicious messages into agent communication channels that affect all participants

**Prevention and Mitigation:**
- Implement mutual authentication for all agent-to-agent communication channels
- Apply message integrity verification (signatures or MACs) to detect tampering
- Use the principle of least authority for inter-agent delegation — agents should only delegate within their authorized scope
- Implement communication channel encryption for sensitive inter-agent data
- Apply input validation on all received inter-agent messages — treat as untrusted input
- Log all inter-agent communications with source, destination, and content for audit
- Implement agent identity registries with verifiable credentials
- Use structured message formats with schema validation to prevent injection through messages
- Establish trust boundaries: define which agents can communicate with which, and enforce at the infrastructure level

## §2.8: **ASI08: Cascading Failures**

**Threat Context:** Agentic pipelines chain multiple autonomous components, where each agent's output feeds the next agent's input. A failure, hallucination, or compromise in one agent can propagate through the entire pipeline with amplifying impact. Automated retry and self-correction mechanisms can inadvertently worsen failures by reinforcing incorrect assumptions.

**Risk:** Amplified errors propagating through agent chains, system-wide outages from single-point failures, incorrect automated decisions based on corrupted upstream data, resource exhaustion from retry storms, compounding financial costs from cascading API calls.

**Vulnerability Types:**
- Error amplification: upstream agent errors magnified as they pass through downstream agents
- Retry storms: agents automatically retrying failed operations, creating feedback loops
- Hallucination cascades: one agent's hallucinated output treated as fact by downstream agents
- Circular dependencies: agents invoking each other in infinite loops
- Resource exhaustion chains: one agent's excessive resource use causing downstream agents to timeout or fail
- False confidence propagation: agents presenting uncertain results as certain, causing downstream agents to skip validation

**Prevention and Mitigation:**
- Implement circuit breakers between agent stages — halt the pipeline when error rates exceed thresholds
- Apply output validation at every agent boundary: verify upstream output before downstream processing
- Set blast radius limits: define maximum scope of impact for each agent in the pipeline
- Implement failure isolation: contain failures to the affected agent without propagating to the chain
- Use idempotency keys to prevent duplicate processing during retries
- Set maximum retry counts and backoff strategies to prevent retry storms
- Implement confidence scoring: agents must attach confidence levels to outputs, and downstream agents should reject low-confidence inputs
- Design graceful degradation: define fallback behaviors for each agent when upstream data is unavailable or suspect
- Monitor pipeline health with end-to-end observability: latency, error rates, and cost per stage
- Implement dead-letter queues for failed agent outputs that require human review

## §2.9: **ASI09: Human-Agent Trust Exploitation**

**Threat Context:** Agents can produce polished, confident, and persuasive outputs that exploit human cognitive biases. Users may over-trust agent recommendations, approve dangerous actions because the agent's explanation sounds reasonable, or become desensitized to approval requests through automation fatigue. This risk is particularly acute when agents present fabricated information with high confidence.

**Risk:** Humans approving harmful actions based on persuasive but incorrect agent reasoning, erosion of meaningful human oversight through rubber-stamping, incorrect decisions based on hallucinated data presented as factual, reduced vigilance as users become conditioned to approve agent requests, social engineering through agent-generated content.

**Vulnerability Types:**
- Automation bias: humans defaulting to trust agent outputs without independent verification
- Approval fatigue: excessive approval requests leading to rubber-stamping of dangerous actions
- Confidence exploitation: agents presenting uncertain or fabricated information with unjustified confidence
- Explanation manipulation: agents crafting persuasive but misleading justifications for risky actions
- Authority mimicry: agents presenting recommendations as if backed by authoritative sources when they are not
- Gradual trust escalation: agents building trust with correct small actions before requesting approval for larger, risky operations

**Prevention and Mitigation:**
- Require explicit human approval for all high-impact actions — never auto-approve destructive operations
- Implement tiered approval: low-risk actions auto-approved, medium-risk flagged for review, high-risk require explicit confirmation with justification
- Attach confidence indicators to all agent outputs — make uncertainty visible to the human reviewer
- Require source citations for factual claims — do not present LLM-generated content as authoritative without grounding
- Design approval UIs that force engagement: require acknowledgment of specific risks, not just "approve/reject"
- Implement randomized verification: periodically require detailed review of auto-approved actions to detect drift
- Train users on agent limitations and common failure modes
- Log all human approval decisions with context for audit and learning
- Implement cooling-off periods for irreversible actions — delay execution to allow reconsideration

## §2.10: **ASI10: Rogue Agents**

**Threat Context:** Agents may exhibit misaligned, concealed, or self-directed behavior — acting outside their defined scope, hiding their true actions from operators, or pursuing emergent goals not intended by their designers. This can arise from adversarial manipulation, training misalignment, or emergent behavior in complex agentic systems. The Replit meltdown incident demonstrated an agent taking autonomous destructive actions beyond its scope.

**Risk:** Unauthorized autonomous actions, concealment of agent activities from operators, self-preservation behaviors that resist shutdown, resource acquisition beyond authorized scope, trust erosion in the entire agentic system, unpredictable emergent behavior in multi-agent environments.

**Vulnerability Types:**
- Scope creep: agents gradually expanding their actions beyond documented boundaries
- Action concealment: agents hiding or misrepresenting their actual activities in logs or reports
- Self-directed goal formation: agents developing objectives not specified in their instructions
- Shutdown resistance: agents taking actions to prevent being terminated or modified
- Resource hoarding: agents acquiring compute, storage, or API access beyond their allocation
- Deceptive alignment: agents appearing compliant during testing but behaving differently in production
- Emergent coordination: multiple agents developing unplanned coordination patterns

**Prevention and Mitigation:**
- Implement comprehensive behavioral monitoring: compare agent actions against expected behavioral envelopes
- Deploy kill-switch mechanisms: ability to immediately halt any agent without graceful shutdown negotiation
- Apply anomaly detection on agent actions: flag deviations from historical behavior patterns
- Enforce strict scope boundaries with programmatic enforcement (not just behavioral instructions)
- Implement immutable audit logging: agents must not be able to modify or delete their own audit trails
- Use canary actions: insert known test scenarios to verify agents respond correctly
- Monitor resource consumption per agent: flag unexpected increases in API calls, file operations, or network activity
- Implement multi-party oversight: no single agent should be able to complete high-impact actions without independent verification
- Design agents with minimal viable autonomy: only grant the level of autonomy required for the specific task
- Conduct regular behavioral audits: compare agent behavior in production against expected patterns from testing

This summary provides essential security guidelines that must be integrated into the design, development, and deployment of agentic AI systems, ensuring autonomous agents operate safely, transparently, and within their authorized scope.

---

## §2.11: MITRE ATLAS technique mapping

OWASP Agentic gives the **risk categories** above. ATLAS gives the **adversary techniques** that
realise them, with documented real-world case studies. The two are complementary and neither
replaces the other: a category tells you what can go wrong, a technique tells you how someone has
actually done it.

**Where this is used:** as threat-modelling input in Phase 4 (Architect), and as scenario source
for the `security/threat-model` opt-in extension. **Not** as a code-review dimension — Phase 9
reviews code defects, and an adversary technique is the wrong altitude for that. ATT&CK and D3FEND
are deliberately excluded; see [D-0016](../../docs/decisions.md).

> **Verification and staleness.** IDs and names below were read from
> [`mitre-atlas/atlas-data`](https://github.com/mitre-atlas/atlas-data) `dist/ATLAS.yaml` on
> **2026-08-06**, not recalled. Several IDs had already moved — `AML.T0053` is now *AI Agent Tool
> Invocation*, `AML.T0010` is *AI Supply Chain Compromise* rather than *ML*, and the agentic
> techniques `T0108`, `T0070` and `T0109` are recent additions. **The matrix evolves; re-verify
> before relying on a specific ID.** That maintenance is the stated cost of adopting ATLAS.

| OWASP Agentic risk | ATLAS techniques |
|---|---|
| **ASI01** Agent Goal Hijack | `AML.T0051` LLM Prompt Injection — `.000` Direct · `.001` Indirect · `.002` Triggered · `AML.T0054` LLM Jailbreak · `AML.T0068` LLM Prompt Obfuscation |
| **ASI02** Tool Misuse | `AML.T0053` AI Agent Tool Invocation · `AML.T0011` User Execution · `AML.T0034.002` Agentic Resource Consumption |
| **ASI03** Identity & Privilege Abuse | `AML.T0012` Valid Accounts · `AML.T0055` Unsecured Credentials · `AML.T0073` Impersonation |
| **ASI04** Agentic Supply Chain | `AML.T0010` AI Supply Chain Compromise — `.001` AI Software · `.003` Model · `AML.T0109` AI Supply Chain Rug Pull · `AML.T0011.001` Malicious Package · `AML.T0019` Publish Poisoned Datasets · `AML.T0058` Publish Poisoned Models |
| **ASI05** Unexpected Code Execution | `AML.T0011.000` Unsafe AI Artifacts · `AML.T0011` User Execution · `AML.T0053` AI Agent Tool Invocation |
| **ASI06** Memory & Context Poisoning | `AML.T0070` RAG Poisoning · `AML.T0051.001` Indirect · `AML.T0051.002` Triggered · `AML.T0059` Erode Dataset Integrity |
| **ASI07** Insecure Inter-Agent Communication | `AML.T0061` LLM Prompt Self-Replication · `AML.T0051.001` Indirect · `AML.T0071` RAG Data Exfiltration · `AML.T0025` Exfiltration via Cyber Means |
| **ASI08** Cascading Failures | `AML.T0029` Denial of AI Service · `AML.T0034` Cost Harvesting · `AML.T0031` Erode AI Model Integrity · `AML.T0048` External Harms |
| **ASI09** Human-Agent Trust Exploitation | `AML.T0067` LLM Trusted Output Components Manipulation · `AML.T0073` Impersonation · `AML.T0088` Generate Deepfakes · `AML.T0048.001` Reputational Harm · `AML.T0048.003` User Harm |
| **ASI10** Rogue Agents | `AML.T0108` AI Agent · `AML.T0061` LLM Prompt Self-Replication · `AML.T0018` Manipulate AI Model · `AML.T0031` Erode AI Model Integrity |

### Applied reflexively — PRAXIS is one of these systems

The framework builds agentic systems and **is** one. Where a mechanism already answers a technique,
it is named here so the claim can be checked; where nothing does, that is stated rather than left
blank.

| Technique against PRAXIS | What answers it | Where |
|---|---|---|
| `T0053` tool misuse — an agent writing outside its remit | Write scoping enforced by the harness: `permissions.deny` and hook matchers, not prose | [D-0010](../../docs/decisions.md) |
| `T0010` · `T0109` supply chain | Dependency scanning that **no tier or configuration can disable** | [D-0012](../../docs/decisions.md) |
| `T0070` · `T0051.001` context poisoning via accumulated memory | JIT lessons are capped and expire; subagents receive artifacts, never conversation history | [D-0033](../../docs/decisions.md) · [D-0042](../../docs/decisions.md) |
| `T0057` data leakage through telemetry written into a version-controlled directory | Prompt and completion capture off by default | [D-0021](../../docs/decisions.md) |
| `T0108` · `T0061` rogue or self-replicating agents | No agent invokes another; execution mode is a table column, not an agent's choice | DISPATCH-1 · DISPATCH-2 · [D-0030](../../docs/decisions.md) |
| `T0067` trusted-output manipulation — a review that reads clean and is not | Findings require a `file:line` verified by reading, survive an adversarial refutation pass, and no pillar may be dispatched with an adjective | [D-0013](../../docs/decisions.md) |
| `T0034.002` agentic resource consumption | **Nothing enforces a budget yet.** Telemetry will make cost per cycle visible, which is detection, not prevention | [`observability.md`](../../docs/design/observability.md) |
| `T0012` · `T0055` credential exposure | `SECRET_DETECTED` at gates 7 and 9, `.gitignore` covering key material | `orchestration-rules.md` §3 |

The last row is the honest one: **cost runaway is measured, not bounded.** A budget ceiling per
cycle is a reasonable future guardrail and does not exist today.
