# Project Context — {PROJECT_NAME}

> **Status**: ⚠️ INCOMPLETE — Run `/project:setup` to complete this file interactively.
> Referenced by: Backend Developer, Frontend Developer, Code Reviewer, Scrum Master, Process Analyst

---

## Project Identification

**Name**: {PROJECT_NAME}
**Version**: {VERSION}
**Repository**: {REPO_URL}
**Deployment target**: {DEPLOYMENT_TARGET — e.g., Cloud Run, Vercel, AWS Lambda}
**Project status**: {New / In development / Maintenance}

<!-- example: Name: AuthService | Version: 0.1.0 | Deployment: Cloud Run (GCP) -->

## Functional Description

{REQUIRED — 2-3 paragraphs: What the project does, who it serves, what value it delivers.
Write in plain language — any agent must understand this without domain expertise.}

## Stack

| Layer      | Technology       |
|------------|------------------|
| Backend    | {REQUIRED} |
| Frontend   | {REQUIRED_IF_FRONTEND} |
| Database   | {REQUIRED} |
| Auth       | {REQUIRED} |
| Hosting    | {REQUIRED} |

## Concurrency Model

- **Backend I/O**: {REQUIRED — sync / async}
- **Frontend state**: {REQUIRED_IF_FRONTEND — state management approach}

## Key Architecture Decisions

> ADRs are stored in `_praxis-output/architecture/adrs/`.

| ADR # | Title | Status |
|-------|-------|--------|
| — | — | — |

## API Conventions

- **Style**: {REQUIRED — REST / GraphQL / gRPC}
- **Versioning**: {REQUIRED — URL path (`/v1/`) / Header}
- **Auth**: {REQUIRED — Bearer token / API key / Session}
- **Error format**: `{ "error": { "code": "", "message": "" } }`

## Naming Conventions

| Element | Convention | Example |
|---------|-----------|---------|
| Files (backend) | {REQUIRED} | {example} |
| Files (frontend) | {REQUIRED_IF_FRONTEND} | {example} |
| DB tables | {REQUIRED} | {example} |
| API endpoints | {REQUIRED} | {example} |
| Test files | {REQUIRED} | {example} |

<!-- example:
| Files (backend) | snake_case | user_service.py |
| DB tables | snake_case plural | user_accounts |
| API endpoints | kebab-case plural | /api/v1/user-accounts |
-->

## Environment Variables

<!-- List all env vars the project requires. NEVER put real values here. -->

| Variable | Purpose | Example Format |
|----------|---------|---------------|
| `DATABASE_URL` | Database connection | `postgresql://user:pass@host/db` |
| `SECRET_KEY` | Application secret | `sk_live_...` |
| `API_BASE_URL` | API base URL | `https://api.example.com` |

## Operational Constraints

- **Batch limit**: Maximum 500 lines of generated code per invocation
- **Coverage minimum**: 80% lines, 70% branches
- **Complexity maximum**: Cyclomatic ≤ 10 per function
- {OPTIONAL — additional project-specific constraints}

## Completion Checklist

- [ ] Project name and version filled
- [ ] Functional description written
- [ ] Stack table completed
- [ ] API conventions defined
- [ ] Naming conventions defined
- [ ] Environment variables listed
- [ ] Architecture decisions recorded (or "None yet")
