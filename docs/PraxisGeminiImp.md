graph TB
    subgraph gemini["🔷 GOOGLE GEMINI CLI (Core Runtime)"]
        gemini_cli["Gemini CLI<br/>Slash commands<br/>Model routing<br/>Plan mode"]
    end

    subgraph toml["TOML Commands (35 slash commands)"]
        discover["/discover:brainstorm<br/>/discover:research"]
        plan["/plan:prd<br/>/plan:brief"]
        validate["/validate:requirements"]
        architect["/architect:design<br/>/architect:readiness"]
        design["/design:ux"]
        stories["/stories:breakdown<br/>/stories:sprint"]
        build["/build:story<br/>/build:quick<br/>/build:spec"]
        test["/test:generate<br/>/test:gherkin"]
        review["/review:security<br/>/review:accessibility<br/>/review:docs"]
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

    subgraph gates["Quality Gates (Gemini Checkpoints)"]
        gate1["Gate 1: Discover<br/>Problem articulated"]
        gate2["Gate 2: Plan<br/>FRs have criteria"]
        gate3["Gate 3: Validate<br/>INVEST compliant"]
        gate4["Gate 4: Architect<br/>Readiness ≥90%"]
        gate5["Gate 5: Design<br/>WCAG coverage"]
        gate6["Gate 6: Stories<br/>AI Specs complete"]
        gate7["Gate 7: Build<br/>Pre-commit passes"]
        gate8["Gate 8: Test<br/>Coverage ≥80%"]
        gate9["Gate 9: Review<br/>0 Critical/High"]
        gate10["Gate 10: Retro<br/>Actions assigned"]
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
        status["status.yaml<br/>Project level<br/>Phase status<br/>Metrics tracking"]
        audit["Audit logs<br/>Decision trail<br/>Secret redaction"]
    end

    subgraph green["Green by Design"]
        green_mech["Structural Mechanisms<br/>Batch limits (500 lines)<br/>JIT loading<br/>Artifact chain<br/>Phase skipping"]
        green_dim["Efficiency Review<br/>6th Code Review dimension<br/>Unbounded queries<br/>Caching · Polling · O(n²+)"]
        green_cfg["config.yaml<br/>green_enforcement:<br/>enforce | advise"]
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
    gates -->|Produces via agents| agents
    agents -->|Generate| artifacts
    artifacts -->|Tracked in| state
    infra -->|Logs to| audit

    green_mech -->|Embedded in| gemini_cli
    green_dim -->|Part of| review
    green_cfg -->|Controls| governance

    style gemini fill:#4285F4,stroke:#1967D2,color:#fff
    style toml fill:#EA4335,stroke:#C5221F,color:#fff
    style context fill:#FBBC04,stroke:#F57F17,color:#000
    style governance fill:#34A853,stroke:#1B5E20,color:#fff
    style infra fill:#9C27B0,stroke:#6A1B9A,color:#fff
    style gates fill:#FF6D00,stroke:#E65100,color:#fff
    style agents fill:#00BCD4,stroke:#006064,color:#fff