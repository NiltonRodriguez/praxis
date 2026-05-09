# PRAXIS — Antigravity IDE Integration

> Setup guide for using PRAXIS with [Google Antigravity IDE](https://antigravity.dev)

## Overview

PRAXIS integrates with Antigravity through three primitives:

| PRAXIS Concept | Antigravity Primitive | Location |
|---|---|---|
| Golden Rules + Governance | Always-On Rules | `.agents/rules/` |
| Slash Commands | Workflows | `.agents/workflows/` |
| Agent Definitions | Skills | `.agents/skills/` |

The `.agents/` directory is the Antigravity-specific integration layer. The methodology core (`_praxis/`) is shared across all tools (Gemini CLI, Antigravity, Jules, Code Assist).

---

## Quick Start

1. Open the project root in Antigravity
2. Rules in `.agents/rules/` are automatically loaded (Always On activation)
3. Workflows appear as slash commands (e.g., `/task-classify`, `/build-quick`)
4. Skills are auto-discovered and available to the agent

---

## Available Workflows

| Workflow | Invocation | Level | Purpose |
|----------|-----------|-------|---------|
| Task Classify | `/task-classify {desc}` | Pre-routing | Determine task level and correct workflow |
| Build Quick | `/build-quick {desc}` | L0 Micro | Single-file bug fix, typo, config change |
| Build Spec | `/build-spec {desc}` | L1 Small | Small feature with lightweight spec |
| Discover Brainstorm | `/discover-brainstorm {topic}` | L2+ | Problem space exploration |
| Plan Brief | `/plan-brief {feature}` | L2 | Product brief with requirements |
| Project Setup | `/project-setup` | Init | Interactive project configuration |
| Status | `/status` | Any | Project state and next actions |
| Review Security | `/review-security {scope}` | L2+ | 4-domain security review |

> **Naming**: Antigravity uses hyphens (`/build-quick`) vs Gemini CLI colons (`/build:quick`). Same underlying workflow logic.

---

## Available Skills

| Skill | Purpose |
|-------|---------|
| Code Reviewer | 9-dimensional code review incl. Canvas-Code Sync (SPDD) |
| Security Reviewer | 4-domain security assessment (OWASP Web + LLM + Agentic + NIST AI RMF) |
| Test Engineer | ISTQB-based test generation with coverage targets; tests derived from canvas §R/§O/§Safeguards |
| Process Analyst | Phase 10 retrospectives + canvas-churn metrics |
| Architect | System design, ADRs, readiness assessment |

---

## Recommended Agent Settings

### Review Policy (by Phase)

| Phase | Setting | Rationale |
|-------|---------|-----------|
| Discover, Plan, Validate | **Request Review** | Critical decisions need human approval |
| Architect, Design | **Request Review** | Foundational decisions |
| Stories | **Always Proceed** | Formulaic generation |
| Build | **Always Proceed** | Fast iteration within batch limits |
| Test | **Always Proceed** | Test generation is safe |
| Review | **Request Review** | Final human gate |
| Retro | **Request Review** | Human validates insights |

### Terminal Permissions

For Build and Test phases, allow:
- Package managers: `npm`, `yarn`, `pip`, `cargo`
- Test runners: `pytest`, `jest`, `vitest`, `go test`
- Build tools: `tsc`, `webpack`, `vite`, `cargo build`
- Formatters: `black`, `prettier`, `rustfmt`
- Linters: `ruff`, `eslint`, `clippy`

For Review phases, restrict to read-only commands.

### Sandboxing

For maximum security:
- Enable Seatbelt (macOS) or nsjail (Linux) when running untrusted code
- Restrict network access during Build phase
- Allow network access for dependency installation only

---

## Adding More Workflows

Use the Builder pattern to create additional Antigravity workflows:

1. Create the workflow logic in `_praxis/workflows/{phase}/{name}.md`
2. Create the Antigravity entry point in `.agents/workflows/{phase}-{name}.md`
3. Reference the core workflow via `@_praxis/workflows/{phase}/{name}.md`

This ensures the methodology stays in `_praxis/` (shared) while the Antigravity-specific invocation stays in `.agents/` (tool-specific).

---

## Architecture

```
_praxis/              ← Tool-independent methodology core (SHARED)
  agents/             ← Agent definitions
  governance/         ← Rules, DoR/DoD, golden rules
  guidelines/         ← Standards, security, architecture knowledge base
  templates/          ← Document templates
  workflows/          ← Workflow logic
  config.yaml         ← Scale levels, template mapping

.gemini/              ← Gemini CLI integration layer
  commands/*.toml     ← TOML slash commands
  settings.json       ← Hooks, sandboxing, tool allowlists
  scripts/*.py        ← Hook automation

.agents/              ← Antigravity integration layer (THIS)
  rules/              ← Always-on behavioral rules
  workflows/          ← Markdown slash commands
  skills/             ← Auto-discovered agent skills
  README.md           ← This file
```
