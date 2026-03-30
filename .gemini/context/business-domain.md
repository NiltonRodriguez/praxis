# Business Domain Dictionary

> Fill this template with your project's domain language.
> Referenced by: Analyst, Product Manager, Architect, all agents during naming decisions

---

## Ubiquitous Language

> Terms that mean the same thing across code, documentation, and conversation.

| Term | Definition | Code Name | Example |
|------|-----------|-----------|---------|
| {Domain Term} | {Plain language definition} | {Variable/class name} | {Usage example} |

## Bounded Contexts

{If using DDD, list the bounded contexts and their responsibilities}

| Context | Responsibility | Key Entities | Owner |
|---------|---------------|-------------|-------|
| {Context} | {What this context manages} | {Main entities} | {Team/service} |

## Domain Events

| Event | Trigger | Producer | Consumer(s) |
|-------|---------|----------|-------------|
| {EventName} | {What causes it} | {Service/module} | {Who reacts} |

## Business Rules

| Rule ID | Description | Enforcement |
|---------|------------|-------------|
| BR-001 | {Business rule description} | {Where/how it's enforced in code} |

## Actors / User Roles

| Role | Description | Permissions |
|------|------------|-------------|
| {Role} | {What this user does} | {What they can access} |
