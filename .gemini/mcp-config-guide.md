# MCP Server Configuration Guide

> `mcpServers: {}` in `settings.json` is the correct default — PRAXIS works fully without MCP.
> MCP servers are **optional** integrations that enhance specific workflows.

---

## Supported MCP Servers

| Server | Purpose | When to Activate |
|--------|---------|-----------------|
| GitHub | PR creation, issue tracking, branch management | When using GitHub for version control |
| Jira | Story import, sprint sync, status updates | When using Jira for project management |
| SonarQube | Code quality metrics, security findings | When SonarQube is part of CI/CD pipeline |
| Context (generic) | External knowledge base, documentation | When agents need domain-specific external data |

## Configuration Examples

### GitHub MCP

```json
"mcpServers": {
  "github": {
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-github"],
    "env": {
      "GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_TOKEN}"
    }
  }
}
```

### Jira MCP

```json
"mcpServers": {
  "jira": {
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-jira"],
    "env": {
      "JIRA_URL": "${JIRA_URL}",
      "JIRA_API_TOKEN": "${JIRA_API_TOKEN}",
      "JIRA_USER_EMAIL": "${JIRA_USER_EMAIL}"
    }
  }
}
```

### SonarQube MCP

```json
"mcpServers": {
  "sonarqube": {
    "command": "npx",
    "args": ["-y", "@modelcontextprotocol/server-sonarqube"],
    "env": {
      "SONAR_URL": "${SONAR_URL}",
      "SONAR_TOKEN": "${SONAR_TOKEN}"
    }
  }
}
```

## Security Warning

- **NEVER** put credentials directly in `settings.json` — use environment variable references (`${VAR}`)
- If your `settings.json` is committed to version control, ensure credential values are in `.env` or system environment variables
- Add `.env` to `.gitignore` if not already present
- MCP server configurations with credentials should be added per-developer, not to the shared repository config
