Based on the NIST AI Risk Management Framework (AI RMF 100-1) and NIST GenAI Profile (600-1), here is a structured summary designed as governance guidelines for AI systems in software development.

## §4.1: **GOVERN — Establish AI Governance Foundation**

**Purpose:** Establish and maintain organizational policies, processes, and accountability structures for AI systems. This function is cross-cutting — it informs and is informed by all other functions.

### §4.1.1: Governance Stance Documentation

**What It Requires:** A documented organizational position on AI usage covering approved tools, decision authority, prohibited uses, and risk tolerances.

**Practical Checks:**
- Governance stance document exists and is current (reviewed within last 6 months)
- Document specifies approved AI tools and models with version constraints
- Prohibited AI uses are explicitly listed (e.g., no AI for final security decisions without human review)
- Decision authority is defined: who approves new AI tool adoption, who can override AI recommendations
- Risk tolerance thresholds are quantified where possible (e.g., acceptable false positive rate, maximum autonomous action scope)

**Artifacts to Produce:**
- `ai-governance-stance.md` — primary governance document
- Approved AI tools registry with version constraints
- AI incident response procedures

**Anti-patterns:**
- Writing a governance document once and never updating it
- Generic policies that say "use AI responsibly" without actionable criteria
- Governance that exists on paper but is not enforced in settings or tooling
- Missing clear escalation path when AI produces unexpected results

### §4.1.2: Roles and Responsibilities

**What It Requires:** Clear assignment of AI-related roles — who develops, deploys, monitors, and is accountable for AI systems and their outputs.

**Practical Checks:**
- AI-related roles are defined within the project team (even for solo developers: document which hat you wear)
- Accountability for AI outputs is explicitly assigned — who reviews AI-generated code before merge?
- Human oversight gates are defined per development phase
- Escalation paths exist for AI failures or unexpected behavior

**Artifacts to Produce:**
- Role-to-responsibility mapping in project documentation
- Phase-specific approval modes (autonomous vs. interactive) documented in configuration

**Anti-patterns:**
- Assuming "the AI handles it" without human accountability
- No designated reviewer for AI-generated artifacts
- Everyone responsible = nobody responsible

### §4.1.3: Policies and Processes

**What It Requires:** Operational policies for AI development, deployment, and monitoring that are integrated into existing development processes.

**Practical Checks:**
- AI-specific quality gates exist in the development pipeline
- Pre-commit checks include AI-relevant validations (no secrets, output sanitization)
- AI model and tool updates follow a review and approval process
- Data handling policies address AI training data, prompts, and outputs

**Artifacts to Produce:**
- Quality gate definitions with AI-specific criteria
- Data handling policy for AI interactions
- AI tool update and approval process

**Anti-patterns:**
- Treating AI tools as black boxes with no quality controls
- Skipping security review for AI-generated code because "the AI knows best"
- No process for handling AI-generated content that violates policies

---

## §4.2: **MAP — Contextualize AI Risks**

**Purpose:** Identify and document the context in which AI systems operate, including intended purposes, known limitations, and the specific risks they may pose in the deployment context.

### §4.2.1: System Context Documentation

**What It Requires:** Documentation of how AI is used in the system, what decisions it influences, who is affected, and what the failure modes look like.

**Practical Checks:**
- All AI components in the system are identified and documented
- Each AI component has a documented purpose, inputs, outputs, and failure modes
- Affected stakeholders are identified for each AI component (users, developers, downstream systems)
- Dependencies between AI components and non-AI components are mapped

**Artifacts to Produce:**
- AI component inventory in architecture documentation
- Failure mode analysis per AI component
- Stakeholder impact assessment

**Anti-patterns:**
- Using AI components without documenting their role in the system
- No analysis of what happens when the AI component fails or produces incorrect output
- Treating AI as interchangeable — not documenting model-specific behaviors and limitations

### §4.2.2: Risk Identification

**What It Requires:** Systematic identification of risks introduced by AI components, including technical risks (hallucination, bias, drift), operational risks (cost, availability), and societal risks (fairness, privacy).

**Practical Checks:**
- Hallucination risk is assessed for each AI component that generates content
- Bias risk is assessed for AI components that make or influence decisions about people
- Cost risk is assessed for AI components with usage-based pricing (API calls, token consumption)
- Privacy risk is assessed for AI components that process personal data
- Availability risk is assessed: what happens when the AI provider is down?

**Artifacts to Produce:**
- Risk register entries for each AI component
- Bias and fairness assessment (even if conclusion is "low risk — not decision-making about people")
- Cost projection and budget controls documentation

**Anti-patterns:**
- Assuming AI has no risks because it's "just generating text"
- Not considering cost as a risk (unbounded API calls can be financially destructive)
- No fallback plan for AI provider outages

### §4.2.3: GenAI-Specific Risk Mapping (NIST 600-1)

**What It Requires:** Additional risk mapping specific to generative AI systems, including confabulation, data privacy, environmental impact, and information security risks.

**Practical Checks:**
- Confabulation/hallucination: controls exist to verify AI-generated content accuracy
- Data privacy: AI interactions do not leak PII, and prompts do not include sensitive data unnecessarily
- Information security: AI-generated code is reviewed for security vulnerabilities before deployment
- Intellectual property: AI outputs are reviewed for potential copyright or licensing issues
- Environmental impact: AI usage is proportionate to the task (not using GPT-4 for tasks GPT-3.5 handles adequately)
- Information integrity: AI-generated content is distinguishable from human-created content

**Artifacts to Produce:**
- GenAI risk assessment addendum to risk register
- Data flow diagram showing what data enters and exits AI components

**Anti-patterns:**
- Sending production data to AI APIs without data classification review
- No distinction between AI-generated and human-written code in the codebase
- Using the most expensive/powerful model for every task regardless of complexity

---

## §4.3: **MEASURE — Quantify and Track AI Risks**

**Purpose:** Employ quantitative and qualitative methods to analyze, assess, benchmark, and monitor AI risks and their impacts.

### §4.3.1: Performance Metrics

**What It Requires:** Measurable criteria for evaluating AI system performance, accuracy, and reliability.

**Practical Checks:**
- AI-generated code quality is measured (lint pass rate, test pass rate, review rejection rate)
- AI component reliability is tracked (uptime, error rate, timeout rate)
- Token consumption and cost per task type are monitored
- User satisfaction with AI outputs is periodically assessed (even informally for personal projects)
- Hallucination rate is measured for content-generating AI (sample and verify accuracy)

**Artifacts to Produce:**
- Performance dashboards or periodic reports
- Cost tracking per AI component and task type
- Quality trend data (are AI outputs getting better or worse over time?)

**Anti-patterns:**
- No measurement at all — "it works" without data
- Measuring only speed/throughput without quality
- No baseline: cannot tell if AI quality is improving or degrading

### §4.3.2: Bias and Fairness Assessment

**What It Requires:** Regular assessment of AI outputs for bias, unfairness, or discriminatory patterns, especially for AI components that influence decisions about people.

**Practical Checks:**
- AI-generated user-facing content is reviewed for biased language or assumptions
- AI components that classify, rank, or filter are tested with diverse inputs
- Training data (if custom models) is assessed for representation gaps
- Requirements explicitly address fairness considerations (PRD template includes this)

**Artifacts to Produce:**
- Bias assessment findings (even "no bias concerns identified" is a valid finding)
- Test cases specifically targeting fairness and edge cases with diverse inputs

**Anti-patterns:**
- Assuming bias doesn't apply because the project is "technical, not social"
- Testing only with typical inputs — never testing edge cases or diverse scenarios
- No periodic re-assessment as AI models are updated

### §4.3.3: Continuous Monitoring

**What It Requires:** Ongoing monitoring of AI components in production for drift, degradation, emerging risks, and unexpected behavior.

**Practical Checks:**
- AI component behavior is monitored for drift from expected patterns
- Cost alerts are configured for usage-based AI services
- Error and timeout rates for AI components are tracked and alerted
- Audit logs capture AI interactions for post-incident analysis
- Model version changes are tracked and correlated with quality metrics

**Artifacts to Produce:**
- Monitoring configuration for AI components
- Alert definitions and escalation procedures
- Audit log retention policy

**Anti-patterns:**
- Deploy and forget — no monitoring after initial deployment
- Monitoring only infrastructure metrics (CPU, memory) but not AI-specific metrics (hallucination rate, quality)
- No alert thresholds — monitoring exists but nobody is notified of anomalies

---

## §4.4: **MANAGE — Mitigate and Respond to AI Risks**

**Purpose:** Allocate resources and implement plans to respond to, recover from, and communicate about AI risks and incidents.

### §4.4.1: Risk Response Planning

**What It Requires:** Documented response plans for identified AI risks, including mitigation strategies, acceptance criteria, and escalation procedures.

**Practical Checks:**
- Each identified AI risk has a documented response strategy: mitigate, accept, transfer, or avoid
- Mitigation controls are implemented and verified (not just documented)
- Fallback mechanisms exist for critical AI components (graceful degradation when AI is unavailable)
- Circuit breakers are configured to stop AI operations that exceed cost, error, or time thresholds

**Artifacts to Produce:**
- Risk response strategies per identified risk
- Fallback and degradation procedures
- Circuit breaker configurations

**Anti-patterns:**
- Identifying risks but never implementing mitigations
- No fallback when AI is unavailable (entire feature breaks instead of degrading gracefully)
- Risk acceptance without documented justification

### §4.4.2: Incident Response

**What It Requires:** Procedures for responding to AI-specific incidents — hallucination causing production issues, data leakage through AI, cost overruns, or AI-generated security vulnerabilities.

**Practical Checks:**
- AI incident types are defined (what constitutes an "AI incident"?)
- Response procedures exist for each incident type
- Post-incident review process includes AI-specific analysis (was the issue in the model, the prompt, the context, or the integration?)
- Communication procedures exist for AI incidents affecting users

**Artifacts to Produce:**
- AI incident classification and severity definitions
- Response playbooks per incident type
- Post-incident review template with AI-specific fields

**Anti-patterns:**
- Treating AI incidents as regular bugs without investigating the AI-specific root cause
- No communication to users when AI produces incorrect content they relied on
- No post-incident learning — same AI failure mode recurs repeatedly

### §4.4.3: Transparency and Documentation

**What It Requires:** Maintaining transparency about AI usage, limitations, and impacts — both internally (team documentation) and externally (user-facing disclosures).

**Practical Checks:**
- Users are informed when they are interacting with AI-generated content (where relevant)
- AI limitations are documented and communicated to stakeholders
- Decision rationale for AI-related design choices is recorded (ADRs)
- Audit trail exists for AI-generated artifacts (who prompted, what model, when, what output)

**Artifacts to Produce:**
- User-facing AI disclosure (where applicable)
- Architecture Decision Records for AI design choices
- Audit trail configuration and retention policy

**Anti-patterns:**
- Hiding AI involvement from users or stakeholders
- No record of which outputs were AI-generated vs. human-written
- Presenting AI-generated content as human-authored without disclosure

### §4.4.4: Human Oversight Integration

**What It Requires:** Meaningful human oversight of AI systems that is appropriate to risk level — not just rubber-stamping, but genuine human judgment at critical points.

**Practical Checks:**
- Human review gates are defined per development phase (approval modes in PRAXIS config)
- High-impact AI decisions require explicit human approval with justification
- Review processes are designed to prevent approval fatigue (tiered, risk-based)
- Humans reviewing AI outputs have the context and authority to override
- Periodic spot-checks verify that human oversight is functioning (not rubber-stamping)

**Artifacts to Produce:**
- Phase-specific approval mode configuration
- Review process documentation with prevention of approval fatigue
- Periodic oversight effectiveness assessment

**Anti-patterns:**
- Human review as a checkbox exercise without actual review
- All-or-nothing oversight: either fully autonomous or requiring approval for everything
- Human reviewers lacking context to meaningfully evaluate AI outputs
- Approval fatigue leading to rubber-stamping

This summary provides essential governance guidelines that must be integrated into the design, development, and deployment of AI systems, ensuring alignment with the NIST AI Risk Management Framework (AI RMF 100-1) and GenAI Profile (600-1) for responsible and transparent AI governance.
