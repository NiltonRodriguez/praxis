graph TB
    subgraph methodology["10-Phase Pipeline (LLM-Agnostic Core)"]
        p1["PHASE 1<br/>DISCOVER<br/>Problem space<br/>Analyst agent"]
        p2["PHASE 2<br/>PLAN<br/>Requirements<br/>Product Mgr"]
        p3["PHASE 3<br/>VALIDATE<br/>Quality gate<br/>Validator"]
        p4["PHASE 4<br/>ARCHITECT<br/>Tech design<br/>Architect"]
        p5["PHASE 5<br/>DESIGN<br/>UX design<br/>Designer"]
        p6["PHASE 6<br/>STORIES<br/>Breakdown<br/>Scrum Master"]
        p7["PHASE 7<br/>BUILD<br/>Implementation<br/>Dev agents"]
        p8["PHASE 8<br/>TEST<br/>Testing<br/>Test engineer"]
        p9["PHASE 9<br/>REVIEW<br/>Final gate<br/>Reviewers"]
        p10["PHASE 10<br/>RETRO<br/>Learnings<br/>Orchestrator"]
    end

    subgraph knowledge["Knowledge Base (JIT-Loaded)"]
        kb_router["Router<br/>knowledge-base.md<br/>Decision trees"]
        kb_arch["Architecture Catalogs<br/>16 backend styles<br/>9 frontend styles"]
        kb_patterns["Design Patterns<br/>GoF + DDD<br/>Integration patterns"]
        kb_principles["Principles<br/>SOLID, DRY, KISS<br/>SoC"]
        kb_sec["Security Guidelines<br/>4 domains<br/>Web, LLM, Agentic<br/>NIST AI RMF"]
    end

    subgraph scales["Scale Adaptation (Levels 0-4)"]
        l0["Level 0: Solo<br/>Build+Test only"]
        l1["Level 1: Startup<br/>Plan→Retro"]
        l2["Level 2: Medium<br/>Full 10 phases"]
        l3["Level 3: Large<br/>Full + interactive"]
        l4["Level 4: Enterprise<br/>Full + strict gates"]
    end

    subgraph governance["Governance (4-Layer Model)"]
        lay1["Layer 1: Methodology<br/>10 phases, 16 agents<br/>Artifact chain"]
        lay2["Layer 2: Standards<br/>DORA 2025, Golden rules<br/>Coding standards"]
        lay3["Layer 3: Enforcement<br/>Quality gates<br/>Tool allowlists<br/>Approval modes"]
        lay4["Layer 4: Phase Context<br/>Different enforcement<br/>per phase"]
    end

    subgraph artifacts["Artifact Chain"]
        a1["Discovery brief"]
        a2["PRD + PRFAQ"]
        a3["Requirements validated"]
        a4["Architecture.md<br/>16+ architecture<br/>options supported"]
        a5["Design specs"]
        a6["Story backlog<br/>w/ AI Impl Specs"]
        a7["Source code<br/>500 line max<br/>per task"]
        a8["Test suite<br/>80% coverage<br/>ISTQB techniques"]
        a9["Review report<br/>Security/Docs<br/>Accessibility"]
        a10["Retrospective<br/>Metrics<br/>Actions"]
    end

    subgraph security["Security (4 Domains)"]
        sec1["Domain 1: OWASP Web<br/>A01-A10"]
        sec2["Domain 2: OWASP LLM<br/>LLM01-LLM10"]
        sec3["Domain 3: OWASP Agentic<br/>ASI01-ASI10"]
        sec4["Domain 4: NIST AI RMF<br/>Governance<br/>Transparency<br/>Bias/Fairness"]
    end

    subgraph agents_group["16 Specialized Agents"]
        ag1["Analyst"]
        ag2["Product Manager"]
        ag3["Validator"]
        ag4["Architect"]
        ag5["UX Designer"]
        ag6["Scrum Master"]
        ag7["Backend Developer"]
        ag8["Frontend Developer"]
        ag9["Code Reviewer"]
        ag10["Test Engineer"]
        ag11["Security Reviewer"]
        ag12["Doc Reviewer"]
        ag13["Accessibility Checker"]
        ag14["Builder"]
        ag15["Orchestrator"]
        ag16["AI Governance Agent"]
    end

    subgraph state["State & Context"]
        status["Project Status<br/>Level, phase, metrics"]
        context["Artifact Context<br/>Phase-specific loading<br/>500 lines max"]
        audit_trail["Audit Trail<br/>Decisions logged<br/>Reproducible"]
    end

    subgraph green["Green by Design"]
        green_structural["Structural Mechanisms<br/>Batch limits (500 lines)<br/>JIT loading<br/>Artifact chain<br/>Phase skipping"]
        green_review["Code Review (6th Dim)<br/>Unbounded queries<br/>Missing caching<br/>Polling vs events<br/>O(n²+) algorithms"]
        green_enforce["Enforcement<br/>enforce: blocking (greenfield)<br/>advise: advisory (brownfield)<br/>config.yaml controlled"]
    end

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

    methodology -->|References| kb_router
    kb_router -->|Loads per decision| kb_arch
    kb_router -->|Loads per decision| kb_patterns
    kb_router -->|Loads per decision| kb_principles
    kb_router -->|Always available| kb_sec

    methodology -->|Sized by| scales
    scales -->|Enables| governance

    governance -->|Implements| lay1
    governance -->|Enforces| lay2
    governance -->|Controls| lay3
    governance -->|Adapts| lay4

    methodology -->|Staffed by| agents_group

    green_structural -->|Embedded in| methodology
    green_review -->|Part of| p9
    green_enforce -->|Configured via| governance

    sec4 -->|Reviews| p9
    sec1 -->|Reviews| p9
    sec2 -->|Reviews| p9
    sec3 -->|Reviews| p9

    artifacts -->|Tracked in| state
    methodology -->|Updates| status
    methodology -->|Maintains| audit_trail

    style methodology fill:#1A73E8,stroke:#0D47A1,color:#fff
    style knowledge fill:#34A853,stroke:#1B5E20,color:#fff
    style scales fill:#FB542B,stroke:#BF360C,color:#fff
    style governance fill:#9C27B0,stroke:#6A1B9A,color:#fff
    style artifacts fill:#00BCD4,stroke:#006064,color:#fff
    style security fill:#FF6D00,stroke:#E65100,color:#fff
    style agents_group fill:#7B1FA2,stroke:#4A148C,color:#fff
    style state fill:#455A64,stroke:#263238,color:#fff