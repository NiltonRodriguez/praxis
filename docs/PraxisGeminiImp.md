graph TB
    subgraph gemini["🔷 GOOGLE GEMINI CLI (Core Runtime)"]
        gemini_cli["Gemini CLI<br/>Slash commands<br/>Model routing<br/>Plan mode"]
    end

    subgraph toml["TOML Commands (38 slash commands)"]
        discover["/discover:brainstorm<br/>/discover:research"]
        plan["/plan:prd<br/>/plan:brief"]
        validate["/validate:requirements"]
        architect["/architect:design<br/>/architect:readiness"]
        design["/design:ux"]
        stories["/stories:breakdown<br/>/stories:sprint"]
        build["/build:story<br/>/build:quick<br/>/build:spec"]
        test["/test:generate<br/>/test:gherkin"]
        review["/review:security<br/>/review:accessibility<br/>/review:docs<br/>/review:observability"]
        refactor["/refactor:analyze<br/>/refactor:plan"]
        retro["/retro:run"]
        project["/project:setup<br/>/project:status"]
    end

    subgraph context["GEMINI.md — Hierarchical Context"]
        root["Root GEMINI.md<br/>Entry point"]
        import["@import directives<br/>Modular loading"]
        phases["Phase-specific<br/>context files"]
    end

    subgraph governance["settings.json — Machine Enforcement"]
        approval["Approval modes<br/>approve_always<br/>auto_edit"]
        tools["Tool allowlists<br/>Read/Write/Terminal<br/>Phase-contextual"]
        rules["Golden rules<br/>Code integrity<br/>Requirement clarity"]
        batch["Batch limits<br/>500 lines max<br/>Split warnings"]
    end

    subgraph infra["Infrastructure Layer"]
        hooks["Hooks<br/>SessionStart<br/>AfterTool<br/>Pre-commit"]
        sandbox["Sandboxing<br/>Docker/Seatbelt<br/>Code execution isolation"]
        checkpoint["Checkpointing<br/>Phase gates<br/>Rollback points"]
        mcp["MCP Integration<br/>Jira<br/>Sonar<br/>GitHub"]
    end

    subgraph gates["Quality Gates: Per-Story to Collective"]
        gate7["Gate 7 (Per Story)<br/>━━━━━━━━━<br/>Step 0: Full test<br/>suite baseline<br/>→ Build<br/>→ Gate 7 checks:<br/>  • Full test suite PASSES<br/>  • Pre-commit GREEN<br/>  • ≤500 lines<br/>  • No secrets<br/>← BLOCKING"]
        gate8["Gate 8 (Collective)<br/>━━━━━━━━━<br/>After all stories:<br/>• ≥80% line coverage<br/>• ≥70% branch coverage<br/>• All tests pass<br/>+ Performance tests<br/>+ Contract tests"]
        gate9["Gate 9 (Collective)<br/>━━━━━━━━━<br/>4-Domain Review:<br/>• Security: 0 Crit/High<br/>• Accessibility: 0 A/AA<br/>• Documentation: complete<br/>• Efficiency: findings<br/>  (green_enforcement)<br/>• Refactoring: smells<br/>  (refactoring_mode)<br/>• Observability: posture<br/>  (observability_enforcement)"]
        gate_baseline["Step 0: Test Baseline<br/>━━━━━━━━━<br/>Before ANY code<br/>changes per story:<br/>• Run full test suite<br/>• Record baseline count<br/>• Any failure: STOP<br/>← Foundation check"]
    end

    subgraph artifacts["Artifact Chain — Phase Outputs"]
        disc_out["Discovery brief"]
        plan_out["PRD + PRFAQ"]
        val_out["Validated requirements"]
        arch_out["Architecture.md"]
        des_out["Design specs"]
        stry_out["Story backlog"]
        build_out["Source code"]
        test_out["Tests + coverage"]
        rev_out["Security/Docs review"]
        retro_out["Retrospective"]
    end

    subgraph state["State Management"]
        status["status.yaml<br/>Project level<br/>Current tier/phase<br/>Gate results<br/>Metrics: velocity,<br/>coverage, findings"]
        audit["Audit logs<br/>Decision trail<br/>Secret redaction<br/>Reproducibility"]
    end

    subgraph blast_radius_gemini["Blast Radius Tracking"]
        br_story["Every story at L2+: Blast Radius<br/>• Affected dependencies<br/>• Dependents table<br/>• Mitigation strategy"]
        br_code_review["Code Reviewer verifies<br/>no undocumented<br/>cross-module impact<br/>(part of Gate 9)"]
    end

    subgraph safe_by_design_gemini["Safe by Design (HITL + Traceability)"]
        safe_hitl_g["HITL Plan Confirmation:<br/>• Every tier (0–4) has<br/>  plan step + spec<br/>• /build:quick creates spec,<br/>  presents plan, waits for<br/>  user confirmation<br/>• Blast radius analyzed<br/>• Jules: HITL via PR review"]
        safe_antireg_g["Anti-Regression:<br/>• Step 0: Full test baseline<br/>  BEFORE implementation<br/>• Full test suite AFTER<br/>• Compare vs. baseline<br/>• ALL tiers, ALL changes"]
        safe_ownership_g["Human Ownership:<br/>• Agent recommends commits<br/>• Human manages repository<br/>• settings.json: approval modes<br/>• Review phase: approve_always"]
    end

    subgraph green["Green by Design (Structural + Enforcement)"]
        green_mech["Structural Mechanisms<br/>• Batch limits (500 lines)<br/>  → no runaway codegen<br/>• JIT loading (KB)<br/>  → efficient context<br/>• Artifact chain<br/>  → no redundancy<br/>• Phase skipping<br/>  → skip unnecessary work"]
        green_dim["Efficiency Review<br/>(Code Review Dimension)<br/>• Unbounded queries<br/>• Missing pagination/caching<br/>• Polling vs events<br/>• O(n²+) algorithms<br/>• Async patterns<br/>• Idle resources"]
        green_cfg["config.yaml<br/>green_enforcement:<br/>  enforce (blocking)<br/>    → greenfield<br/>  advise (advisory)<br/>    → brownfield<br/>← Tier-configurable"]
    end

    subgraph refactoring_group["Refactoring (Code Health)"]
        refactor_smells["Smell Detection:<br/>• Bloaters<br/>• OO Abusers<br/>• Change Preventers<br/>• Dispensables<br/>• Couplers<br/>← Refactoring Guru"]
        refactor_cfg["config.yaml<br/>refactoring_mode:<br/>  advise (advisory)<br/>  enforce (blocking)<br/>← User-driven"]
    end

    subgraph observability_group["Observability (Three-Pillar Telemetry)"]
        obs_pillars["Three Pillars:<br/>• Metrics (RED + CWV)<br/>• Logs (structured JSON)<br/>• Traces (W3C spans)<br/>× 3 focuses:<br/>  backend, frontend, agentic"]
        obs_cfg["config.yaml<br/>observability_enforcement:<br/>  enforce (blocking)<br/>  advise (advisory)<br/>  off (skip)<br/>← Infrastructure-aware"]
    end

    subgraph agents["16 Specialized Agents"]
        analyst["Analyst<br/>(Discover)"]
        pm["Product Manager<br/>(Plan)"]
        validator["Validator<br/>(Validate)"]
        architect_ag["Architect<br/>(Architect)"]
        designer["UX Designer<br/>(Design)"]
        scrum["Scrum Master<br/>(Stories)"]
        backend["Backend Dev<br/>(Build)"]
        frontend["Frontend Dev<br/>(Build)"]
        test_eng["Test Engineer<br/>(Test)"]
        security_rev["Security Reviewer<br/>(Review)"]
    end

    gemini_cli -->|Controls| toml
    toml -->|Loads context| context
    context -->|Enforces| governance
    governance -->|Executes via| infra
    infra -->|Creates| checkpoint
    checkpoint -->|Maps to| gates
    gates -->|Per-story: Step 0| gate_baseline
    gate_baseline -->|→ Build| gate7
    gate7 -->|all stories| gate8
    gate8 -->|then| gate9
    gate9 -->|Produces via agents| agents
    agents -->|Generate| artifacts
    artifacts -->|Tracked in| state
    artifacts -->|Integrity verified| blast_radius_gemini
    safe_hitl_g -->|Embedded in| toml
    safe_antireg_g -->|Enforced at| gates
    safe_ownership_g -->|Governed by| governance
    safe_hitl_g -->|+ Blast radius| blast_radius_gemini
    infra -->|Logs to| audit

    green_mech -->|Embedded in| gemini_cli
    green_dim -->|Part of GATE 9 Review| gate9
    green_cfg -->|Controls severity| green_dim
    green_mech -->|+ Blast radius| blast_radius_gemini

    refactor_smells -->|Part of GATE 9 Review| gate9
    refactor_cfg -->|Controls severity| refactor_smells

    obs_pillars -->|Part of GATE 9 Review| gate9
    obs_cfg -->|Controls severity| obs_pillars

    style gemini fill:#4285F4,stroke:#1967D2,stroke-width:2px,color:#fff
    style toml fill:#EA4335,stroke:#C5221F,color:#fff
    style context fill:#FBBC04,stroke:#F57F17,color:#000
    style governance fill:#34A853,stroke:#1B5E20,stroke-width:2px,color:#fff
    style infra fill:#9C27B0,stroke:#6A1B9A,color:#fff
    style gates fill:#FF6D00,stroke:#E65100,stroke-width:2px,color:#fff
    style blast_radius_gemini fill:#FF6D00,stroke:#E65100,stroke-width:2px,color:#fff
    style safe_by_design_gemini fill:#D32F2F,stroke:#B71C1C,stroke-width:2px,color:#fff
    style agents fill:#00BCD4,stroke:#006064,color:#fff
    style state fill:#455A64,stroke:#263238,color:#fff
    style green fill:#4CAF50,stroke:#1B5E20,stroke-width:2px,color:#fff
    style refactoring_group fill:#FF9800,stroke:#E65100,stroke-width:2px,color:#fff
    style observability_group fill:#2196F3,stroke:#0D47A1,stroke-width:2px,color:#fff