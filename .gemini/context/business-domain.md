# Business Domain Dictionary

> Referenced by: Analyst, Product Manager, Architect, all agents during naming decisions
> Run `/project:setup` to fill this interactively, or complete manually before first use.

---

## Ubiquitous Language

> Terms that mean the same thing across code, documentation, and conversation.

| Term | Definition | Code Name | Example |
|------|-----------|-----------|---------|
| {REQUIRED — at least 3 terms} | {Plain language definition} | {variable/class name} | {Usage example} |

<!-- example:
| Tenant | An organization that subscribes to the platform | tenant / Tenant | "Each tenant has isolated data" |
| Subscription | A billing agreement between tenant and platform | subscription / Subscription | "Subscription expires after 30 days" |
-->

## Bounded Contexts

<!-- If using DDD, list contexts. Otherwise write "Not applicable — monolithic domain." -->

| Context | Responsibility | Key Entities | Owner |
|---------|---------------|-------------|-------|
| {OPTIONAL} | {What this context manages} | {Main entities} | {Team/service} |

## Domain Events

| Event | Trigger | Producer | Consumer(s) |
|-------|---------|----------|-------------|
| {OPTIONAL} | {What causes it} | {Service/module} | {Who reacts} |

## Business Rules

| Rule ID | Description | Enforcement |
|---------|------------|-------------|
| BR-001 | {REQUIRED — at least 1 rule} | {Where/how it's enforced in code} |

<!-- example:
| BR-001 | Users cannot delete their own organization | Authorization middleware rejects self-delete |
-->

## Actors / User Roles

| Role | Description | Permissions |
|------|------------|-------------|
| {REQUIRED — at least 1 role} | {What this user does} | {What they can access} |

<!-- example:
| Admin | Manages organization settings and users | Full CRUD on all resources |
| Member | Uses the product features | Read + write own resources |
-->

## Completion Checklist

- [ ] At least 3 domain terms defined
- [ ] Bounded contexts documented (or marked N/A)
- [ ] At least 1 business rule documented
- [ ] At least 1 actor/role defined
