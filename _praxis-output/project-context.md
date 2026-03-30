# Project Context

> This file is generated during the **Architect** phase and holds the resolved technical conventions for this project.
> The orchestrator and agents reference this to stay aligned with project-specific decisions.

## Stack

| Layer      | Technology       |
|------------|------------------|
| Backend    | {backend_framework} |
| Frontend   | {frontend_framework} |
| Database   | {database}       |
| Auth       | {auth_provider}  |
| Hosting    | {hosting}        |

## Concurrency Model

- **Backend I/O**: {sync | async}
- **Frontend state**: {state_management_approach}

## Key Architecture Decisions

> ADRs are stored in `_praxis-output/architecture/adrs/`.

| ADR # | Title | Status |
|-------|-------|--------|
| — | — | — |

## API Conventions

- **Style**: REST / GraphQL / gRPC
- **Versioning**: URL path (`/v1/`) / Header
- **Auth**: Bearer token / API key / Session
- **Error format**: `{ "error": { "code": "", "message": "" } }`

## Naming Conventions

| Element | Convention | Example |
|---------|-----------|---------|
| Files (backend) | snake_case | `user_service.py` |
| Files (frontend) | PascalCase | `UserProfile.jsx` |
| CSS modules | camelCase | `styles.headerNav` |
| DB tables | snake_case plural | `user_accounts` |
| API endpoints | kebab-case plural | `/api/v1/user-accounts` |
| Test files | matches source | `test_user_service.py` |

## Environment Variables

| Variable | Purpose | Source |
|----------|---------|--------|
| `DATABASE_URL` | Database connection | `.env` |
| `SECRET_KEY` | Application secret | `.env` |
| `API_BASE_URL` | API base URL | `.env` |
