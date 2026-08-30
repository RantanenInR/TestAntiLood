---
name: project-context
description: Use when working in TestAntiLood to load its current architecture, operational state, and approved integration boundaries before changing code or infrastructure.
---

# TestAntiLood project context

Before planning or modifying the project, read `../../PROJECT.md` and `../../STATE.md` from this skill's directory. Use `../../AGENTS.md` for the shared work conventions.

Keep implementation aligned with the existing FastAPI, PostgreSQL, Docker Compose, and exchange-adapter architecture. Do not add a new exchange, external MCP server, cloud service, credential, or trading operation without the user's explicit choice and authorization.

When a task materially changes the project, update `../../STATE.md` with the completed work, verification result, and remaining decision.
