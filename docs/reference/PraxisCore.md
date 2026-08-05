%% Reference diagram — Gemini CLI implementation (v1.1).
%% Superseded in part by docs/design/antigravity-migration.md.

graph TB
    subgraph methodology["10-Phase Pipeline (LLM-Agnostic Core)"]
        p1["PHASE 1<br/>DISCOVER<br/>Problem space<br/>Analyst agent<br/>━━<br/>GATE 1"]
        p2["PHASE 2<br/>PLAN<br/>Requirements<br/>FRs w/ ACs<br/>Product Mgr<br/>━━<br/>GATE 2"]
        p3["PHASE 3<br/>VALIDATE<br/>INVEST + IEEE 830<br/>Validator<br/>━━<br/>GATE 3"]
        p4["PHASE 4<br/>ARCHITECT<br/>Design + ADRs<br/>Readiness ≥90%<br/>Architect<br/>━━<br/>GATE 4"]
        p5["PHASE 5<br/>DESIGN<br/>User flows + WCAG<br/>Designer<br/>━━<br/>GATE 5"]
        p6["PHASE 6<br/>STORIES<br/>Epics → AI Specs<br/>Sprint planning<br/>Scrum Master<br/>━━<br/>GATE 6"]
        p7["PHASE 7<br/>BUILD<br/>Step 0: TEST BASELINE<br/>→ Per-layer build<br/>Dev agents<br/>━━<br/>GATE 7 per story<br/>(full test suite)"]
        p8["PHASE 8<br/>TEST<br/>Unit/Integration/E2E<br/>Coverage ≥80%/70%<br/>Test engineer<br/>━━<br/>GATE 8<br/>(all tests pass)"]
        p9["PHASE 9<br/>REVIEW<br/>4-Domain Security<br/>WCAG + Docs<br/>+ EFFICIENCY<br/>Reviewers<br/>━━<br/>GATE 9<br/>(0 Crit/High)"]
        p10["PHASE 10<br/>RETRO<br/>Metrics + Learnings<br/>Action items<br/>+ Canvas Churn report<br/>Process Analyst<br/>━━<br/>GATE 10"]
    end

    subgraph baseline_gates["Quality Gates with Baseline Testing"]
        g7_detail["GATE 7: Per-Story<br/>━━━━━━━━━<br/>• Compile + format<br/>• Lint + type check<br/>• CC ≤10, ≤500 lines<br/>• Architecture follow<br/>• Input validation<br/>• No secrets<br/>• FULL TEST SUITE PASSES<br/>  (vs. Step 0 baseline)<br/>← BLOCKING"]
        g8_detail["GATE 8: Collective<br/>━━━━━━━━━<br/>• ≥80% line coverage<br/>• ≥70% branch coverage<br/>• All existing tests pass<br/>• New tests for stories<br/>← Coverage gates"]
        g9_detail["GATE 9: 4-Domain<br/>━━━━━━━━━<br/>🔒 Security:<br/>  • OWASP Web A01-A10<br/>  • OWASP LLM (if AI)<br/>  • OWASP Agentic<br/>  • NIST AI RMF<br/>♿ Accessibility:<br/>  • WCAG 2.2 AA<br/>📖 Documentation:<br/>  • Docstrings complete<br/>  • APIs documented<br/>⚡ Efficiency:<br/>  (green_enforcement)<br/>🔧 Refactoring:<br/>  (refactoring_mode)<br/>📊 Observability:<br/>  (observability_enforcement)"]
    end

    subgraph knowledge["Knowledge Base (JIT-Loaded)"]
        kb_router["Router<br/>knowledge-base.md<br/>Decision trees"]
        kb_arch["Architecture Catalogs<br/>16 backend styles<br/>9 frontend styles"]
        kb_patterns["Design Patterns<br/>GoF + DDD<br/>Integration patterns"]
        kb_principles["Principles<br/>SOLID, DRY, KISS<br/>SoC"]
        kb_sec["Security Guidelines<br/>4 domains<br/>Web, LLM, Agentic<br/>NIST AI RMF"]
        kb_refactoring["Refactoring<br/>Code smells<br/>Techniques catalog"]
        kb_observability["Observability<br/>Metrics, Logs, Traces<br/>Three-pillar reference"]
    end

    subgraph scales["Scale Adaptation (Tiers 0-4)"]
        l0["TIER 0: Solo<br/>Plan(lite)+Build+Test<br/>HITL plan confirmation<br/>Quick tasks"]
        l1["TIER 1: Startup<br/>Plan→Build→Test→Review"]
        l2["TIER 2: Medium<br/>Architecture + AI Specs<br/>7 phases"]
        l3["TIER 3: Large<br/>Full 10 phases<br/>Discovery + Design + Retro"]
        l4["TIER 4: Enterprise<br/>Multi-sprint cycles<br/>Performance + Contract tests<br/>Course correction"]
    end

    subgraph governance["Governance (4-Layer)"]
        lay1["Layer 1: Methodology<br/>10 phases, 16 agents<br/>Artifact chain<br/>DoR/DoD by tier"]
        lay2["Layer 2: Standards<br/>Golden rules<br/>IEEE 830 + INVEST<br/>DORA 2025"]
        lay3["Layer 3: Enforcement<br/>10 quality gates<br/>Tool allowlists<br/>Batch limits: 500 lines"]
        lay4["Layer 4: Quality Triad + Safety<br/>Green by Design<br/>Safe by Design<br/>Refactoring (advise|enforce)<br/>Observability (enforce|advise|off)<br/>Config: config.yaml"]
    end

    subgraph artifacts["Artifact Chain (Each → Next)"]
        a1["1. Discovery<br/>research-brief.md<br/>Problem + users"]
        a2["2. Planning<br/>PRD.md / PRFAQ.md<br/>FR-NNN, NFR-NNN<br/>+ AI Impl Specs"]
        a3["3. Validated<br/>Annotated PRD<br/>+ conflict resolution"]
        a4["4. Architecture<br/>architecture.md<br/>Components + APIs<br/>Data model + ADRs"]
        a5["5. Design<br/>ux-design.md<br/>Flows + tokens<br/>WCAG + states"]
        a6["6. Stories<br/>STORY-NNN.md<br/>w/ AI Impl Specs<br/>(data models,<br/>API contracts,<br/>file maps)"]
        a7["7. Source Code<br/>≤500 lines/story<br/>Per-layer commits<br/>No secrets"]
        a8["8. Tests<br/>Unit + Integration<br/>+ E2E + Gherkin<br/>≥80%/70% coverage"]
        a9["9. Reviews<br/>security-review.md<br/>a11y-review.md<br/>doc-review.md<br/>+ efficiency findings"]
        a10["10. Retrospective<br/>retro-sprint-N.md<br/>Metrics + actions<br/>Process changes"]
    end

    subgraph blast_radius["Blast Radius (Artifact Integrity)"]
        br_doc["Every story at L2+<br/>includes Blast Radius:<br/>• Affected dependencies<br/>• Dependents table<br/>• Mitigation strategy"]
        br_review["Code Reviewer verifies<br/>no undocumented<br/>cross-module impact<br/>(L1: advisory;<br/> L2+: required)"]
    end

    subgraph safe_by_design["Safe by Design (HITL + Traceability)"]
        safe_hitl["HITL Plan Confirmation:<br/>• Every tier (0–4) has<br/>  a plan step<br/>• User confirms before<br/>  any code is written<br/>• Blast radius presented<br/>• Spec created for traceability"]
        safe_antireg["Anti-Regression:<br/>• Full test suite baseline<br/>  BEFORE implementation<br/>• Full test suite AFTER<br/>  implementation<br/>• Compare vs. baseline<br/>• ALL tiers, ALL changes"]
        safe_ownership["Human Ownership:<br/>• Agent recommends commits<br/>• Human manages repository<br/>• Human approves merges<br/>• Human owns deployment"]
    end

    subgraph security["Security (4 Domains)"]
        sec1["Domain 1: OWASP Web<br/>A01-A10"]
        sec2["Domain 2: OWASP LLM<br/>LLM01-LLM10"]
        sec3["Domain 3: OWASP Agentic<br/>ASI01-ASI10"]
        sec4["Domain 4: NIST AI RMF<br/>Governance<br/>Transparency<br/>Bias/Fairness"]
    end

    subgraph agents_group["16 Specialized Agents (no Orchestrator — State Engine routes)"]
        ag1["Analyst"]
        ag2["Product Manager"]
        ag3["Validator"]
        ag4["Architect"]
        ag5["UX Designer"]
        ag6["Scrum Master<br/>(canvas authoring +<br/>SYNC-1 updates)"]
        ag7["Backend Developer"]
        ag8["Frontend Developer"]
        ag9["Code Reviewer<br/>(9 dims incl.<br/>Canvas-Code Sync)"]
        ag10["Test Engineer"]
        ag11["Security Reviewer"]
        ag12["Doc Reviewer"]
        ag13["Accessibility Checker"]
        ag14["Builder<br/>(extends<br/>orchestration-rules.md)"]
        ag15["Process Analyst<br/>(Phase 10:<br/>retro + churn report)"]
        ag16["AI Governance Agent"]
    end

    subgraph state_engine["State Engine (Layer 3 — Programmatic Routing)"]
        rules["orchestration-rules.md<br/>§2 Phase Transition Table<br/>§3 Verdict Schema<br/>§4 SYNC routing"]
        status_yaml["status.yaml<br/>gates.gate_N + routing.next_command"]
        verdict["gate-verdict.{sh,ps1}<br/>writes verdicts<br/>(zero LLM tokens)"]
        engine["State Engine<br/>TOML commands + hooks<br/>deterministic table lookup"]
    end

    subgraph spdd["Structured-Prompt Driven Development (SPDD)"]
        canvas["REASONS Canvas<br/>R / E / A / S / O / N / Safeguards"]
        tiers["Hybrid templates:<br/>L0/L1 slim embedded<br/>L2 full embedded<br/>L3/L4 standalone (versioned)"]
        sync1["SYNC-1<br/>Canvas → Code<br/>(/spdd:prompt-update)<br/>Logic correction"]
        sync2["SYNC-2<br/>Code → Canvas<br/>(/spdd:sync)<br/>Refactor mirror"]
        ha_skills["HA Skills<br/>HA-1 Abstraction First<br/>HA-2 Intent Alignment<br/>HA-3 Iterative Review"]
    end

    subgraph canvas_audit["Canvas Audit & Churn Metrics"]
        events["canvas_events:<br/>created / updated / synced<br/>(audit-canvas.{sh,ps1})"]
        audit_dir["_praxis-output/audit/<br/>session-{date}.yaml"]
        churn["canvas-churn-{N}.md<br/>per-story + per-sprint metrics<br/>'Patterns to Surface'"]
        feedback["Scrum Master JIT context<br/>(next sprint /stories:breakdown)"]
    end

    subgraph state["State & Context"]
        status["Project Status<br/>Level, phase, metrics"]
        context["Artifact Context<br/>Phase-specific loading<br/>500 lines max"]
        audit_trail["Audit Trail<br/>Decisions logged<br/>Reproducible"]
    end

    subgraph green["Green by Design (Sustainability Embedded)"]
        green_struct["Structural:<br/>• Batch limits (500 lines)<br/>  → no runaway codegen<br/>• JIT KB loading<br/>  → loads only needed catalogs<br/>• Artifact chain<br/>  → no redundant context<br/>• Phase skipping<br/>  → skip unnecessary work"]
        green_review["Code Review Efficiency Dim:<br/>• Unbounded queries<br/>• Missing pagination/caching<br/>• Polling vs events<br/>• O(n²+) algorithms<br/>• Async best practices<br/>• Idle resource cleanup"]
        green_enforce["Enforcement (config.yaml)<br/>green_enforcement:<br/>  enforce:<br/>    severity: High (blocking)<br/>    use: greenfield projects<br/>  advise:<br/>    severity: Medium (advisory)<br/>    use: brownfield legacy<br/>← Tier-configurable"]
    end

    subgraph refactoring["Refactoring (Code Health)"]
        refactor_smells["Smell Detection (5 categories):<br/>• Bloaters<br/>• OO Abusers<br/>• Change Preventers<br/>• Dispensables<br/>• Couplers<br/>← Refactoring Guru methodology"]
        refactor_techniques["Technique Catalog:<br/>• Composing Methods<br/>• Moving Features<br/>• Simplifying Conditionals<br/>• Method Calls<br/>• Generalization"]
        refactor_enforce["Enforcement (config.yaml)<br/>refactoring_mode:<br/>  advise: Medium (advisory)<br/>  enforce: High (blocking)<br/>← User-driven decisions"]
    end

    subgraph observability_group["Observability (Three-Pillar Telemetry)"]
        obs_metrics["Metrics:<br/>• Backend: RED method<br/>• Frontend: Core Web Vitals<br/>• Agentic: Cost/Latency/Quality"]
        obs_logs["Logs:<br/>• Structured JSON<br/>• Leveled output<br/>• Correlation IDs<br/>• No PII (ALWAYS High)"]
        obs_traces["Traces:<br/>• Distributed spans<br/>• W3C traceparent<br/>• Sampling strategies"]
        obs_enforce["Enforcement (config.yaml)<br/>observability_enforcement:<br/>  enforce: High (blocking)<br/>  advise: Medium (advisory)<br/>  off: skip entirely<br/>← Infrastructure-aware"]
    end

    p1 --> p2 --> p3 --> p4 --> p5 --> p6 --> p7 --> p8 --> p9 --> p10

    p1 --> a1
    p2 --> a2
    p3 --> a3
    p4 --> a4
    p5 --> a5
    p6 --> a6
    p7 --> a7
    p8 --> a8
    p9 --> a9
    p10 --> a10

    p7 -.->|Step 0:<br/>TEST BASELINE| baseline_gates
    baseline_gates -->|all stories| g8_detail
    g8_detail -->|collective| g9_detail

    p6 --> br_doc
    p9 --> br_review
    br_review -->|integrity check| g9_detail

    safe_hitl -->|Embedded in| methodology
    safe_antireg -->|Enforced at| baseline_gates
    safe_ownership -->|Governed by| governance
    safe_hitl -->|+ Blast radius| blast_radius

    methodology -->|References| kb_router
    kb_router -->|Loads per decision| kb_arch
    kb_router -->|Loads per decision| kb_patterns
    kb_router -->|Loads per decision| kb_principles
    kb_router -->|Always available| kb_sec
    kb_router -->|Loads per decision| kb_refactoring
    kb_router -->|Loads per decision| kb_observability

    methodology -->|Sized by| scales
    scales -->|Enables| governance

    governance -->|Implements| lay1
    governance -->|Enforces| lay2
    governance -->|Controls| lay3
    governance -->|Features| lay4

    methodology -->|Staffed by| agents_group

    sec4 -->|Dimension 4 of| g9_detail
    sec1 -->|Dimension 1 of| g9_detail
    sec2 -->|Dimension 2 of| g9_detail
    sec3 -->|Dimension 3 of| g9_detail

    green_struct -->|Embedded in| methodology
    green_review -->|dimension of| g9_detail
    green_enforce -->|Controls severity| green_review

    refactor_smells -->|dimension of| g9_detail
    refactor_techniques -->|mapped from| refactor_smells
    refactor_enforce -->|Controls severity| refactor_smells

    obs_metrics -->|dimension of| g9_detail
    obs_logs -->|dimension of| g9_detail
    obs_traces -->|dimension of| g9_detail
    obs_enforce -->|Controls severity| obs_metrics

    artifacts -->|Tracked in| state
    methodology -->|Updates| status
    methodology -->|Maintains| audit_trail

    methodology -->|state writes| status_yaml
    status_yaml -->|read by| engine
    rules -->|consulted by| engine
    engine -->|enforces| baseline_gates
    verdict -.->|writes verdict to| status_yaml

    a6 -->|is now| canvas
    tiers -->|configures| canvas
    canvas -->|drives| p7
    p7 -.->|on logic fail| sync1
    sync1 -->|regenerates from| canvas
    p7 -.->|after refactor| sync2
    sync2 -->|updates §S of| canvas
    ha_skills -->|gate criteria| g8_detail

    canvas -->|emits| events
    events --> audit_dir
    audit_dir -->|consumed by| ag15
    ag15 --> churn
    churn -.->|next sprint| feedback
    feedback -.->|informs| a6

    style methodology fill:#1A73E8,stroke:#0D47A1,stroke-width:3px,color:#fff
    style baseline_gates fill:#FB542B,stroke:#BF360C,stroke-width:2px,color:#fff
    style knowledge fill:#34A853,stroke:#1B5E20,color:#fff
    style scales fill:#7B1FA2,stroke:#4A148C,color:#fff
    style governance fill:#9C27B0,stroke:#6A1B9A,stroke-width:2px,color:#fff
    style artifacts fill:#00BCD4,stroke:#006064,color:#fff
    style blast_radius fill:#FF6D00,stroke:#E65100,stroke-width:2px,color:#fff
    style safe_by_design fill:#D32F2F,stroke:#B71C1C,stroke-width:2px,color:#fff
    style security fill:#E91E63,stroke:#880E4F,color:#fff
    style agents_group fill:#3F51B5,stroke:#1A237E,color:#fff
    style green fill:#4CAF50,stroke:#1B5E20,stroke-width:2px,color:#fff
    style refactoring fill:#FF9800,stroke:#E65100,stroke-width:2px,color:#fff
    style observability_group fill:#2196F3,stroke:#0D47A1,stroke-width:2px,color:#fff
    style state fill:#455A64,stroke:#263238,color:#fff
    style state_engine fill:#5C6BC0,stroke:#283593,stroke-width:2px,color:#fff
    style spdd fill:#26A69A,stroke:#00695C,stroke-width:2px,color:#fff
    style canvas_audit fill:#8E24AA,stroke:#4A148C,stroke-width:2px,color:#fff