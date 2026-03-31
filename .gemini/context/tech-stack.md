# Tech Stack

> Referenced by: All Build/Test agents, Architect agent
> Run `/project:setup` to fill this interactively, or complete manually before first use.

---

## Core Stack

<!-- List every technology used. Leave rows as {REQUIRED} if not yet decided. -->

| Layer | Technology | Version |
|-------|-----------|---------|
| Language (Backend) | {REQUIRED} | {REQUIRED} |
| Framework (Backend) | {REQUIRED} | {REQUIRED} |
| Language (Frontend) | {REQUIRED_IF_FRONTEND} | {version} |
| Framework (Frontend) | {REQUIRED_IF_FRONTEND} | {version} |
| Database | {REQUIRED} | {REQUIRED} |
| ORM / Query Builder | {REQUIRED} | {version} |
| Cache | {OPTIONAL — None if not used} | {version} |
| Message Queue | {OPTIONAL — None if not used} | {version} |

<!-- example:
| Language (Backend) | Python | 3.12 |
| Framework (Backend) | FastAPI | 0.115 |
| Database | PostgreSQL | 16 |
-->

## Development Tools

| Tool | Purpose | Version |
|------|---------|---------|
| Package Manager | {REQUIRED} | {version} |
| Linter | {REQUIRED} | {version} |
| Formatter | {REQUIRED} | {version} |
| Test Runner | {REQUIRED} | {version} |
| Build Tool | {OPTIONAL} | {version} |

<!-- example:
| Package Manager | pip + pip-tools | 24.x |
| Linter | ruff | 0.8 |
| Formatter | black + isort | 24.x |
| Test Runner | pytest | 8.x |
-->

## Infrastructure

| Component | Technology |
|-----------|-----------|
| Container Runtime | {OPTIONAL — Docker, Podman, None} |
| Orchestration | {OPTIONAL — Kubernetes, Docker Compose, None} |
| CI/CD | {REQUIRED} |
| Cloud Provider | {REQUIRED} |
| Hosting | {REQUIRED} |

<!-- example:
| CI/CD | GitHub Actions |
| Cloud Provider | GCP |
| Hosting | Cloud Run |
-->

## Concurrency Model

- **Backend**: {REQUIRED — sync / async (asyncio) / threaded / event-loop}
- **Frontend**: {REQUIRED_IF_FRONTEND — single-threaded event loop / web workers}
- **Database**: {REQUIRED — connection pooling config, max connections}

## Constraints

<!-- List hard constraints that agents must respect during implementation. -->

- {OPTIONAL — e.g., "Must use Python 3.11+ for async support"}
- {OPTIONAL — e.g., "No external HTTP calls from within DB transactions"}

## Approved AI Tools

| Tool | Permitted Use |
|------|--------------|
| Gemini CLI | Full workflow execution |
| Code Assist | Inline completion, chat |
| Jules | Async story implementation |

## Completion Checklist

- [ ] Core Stack filled (all REQUIRED rows)
- [ ] Development Tools filled
- [ ] Infrastructure filled
- [ ] Concurrency Model documented
- [ ] Constraints listed (or "None")
- [ ] Approved AI Tools verified
