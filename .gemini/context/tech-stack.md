# Tech Stack

> Fill this template with your project's technology choices.
> Referenced by: All Build/Test agents, Architect agent

---

## Core Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| Language (Backend) | {e.g., Python, TypeScript, Go, Java} | {version} |
| Framework (Backend) | {e.g., FastAPI, Express, Spring Boot} | {version} |
| Language (Frontend) | {e.g., TypeScript, JavaScript} | {version} |
| Framework (Frontend) | {e.g., React, Vue, Angular, Svelte} | {version} |
| Database | {e.g., PostgreSQL, MongoDB, SQLite} | {version} |
| ORM / Query Builder | {e.g., SQLAlchemy, Prisma, TypeORM} | {version} |
| Cache | {e.g., Redis, Memcached, None} | {version} |
| Message Queue | {e.g., RabbitMQ, Kafka, None} | {version} |

## Development Tools

| Tool | Purpose | Version |
|------|---------|---------|
| Package Manager | {e.g., pip, npm, pnpm, yarn} | {version} |
| Linter | {e.g., ruff, eslint, pylint} | {version} |
| Formatter | {e.g., black, prettier} | {version} |
| Test Runner | {e.g., pytest, vitest, jest} | {version} |
| Build Tool | {e.g., vite, webpack, esbuild} | {version} |

## Infrastructure

| Component | Technology |
|-----------|-----------|
| Container Runtime | {e.g., Docker, Podman} |
| Orchestration | {e.g., Kubernetes, Docker Compose, None} |
| CI/CD | {e.g., GitHub Actions, Cloud Build, Jenkins} |
| Cloud Provider | {e.g., GCP, AWS, Azure, None} |
| Hosting | {e.g., Cloud Run, ECS, Vercel, Railway} |

## Concurrency Model

{Describe the concurrency model:}
- **Backend**: {sync / async (asyncio) / threaded / event-loop}
- **Frontend**: {single-threaded event loop / web workers}
- **Database**: {connection pooling config, max connections}

## Constraints

- {List any specific constraints, e.g., "Must use Python 3.11+ for async support"}
- {e.g., "Frontend must work offline — use service workers"}
- {e.g., "All API responses must be under 200ms at p95"}

## Approved AI Tools

| Tool | Permitted Use |
|------|--------------|
| Gemini CLI | Full workflow execution |
| Code Assist | Inline completion, chat |
| Jules | Async story implementation |
