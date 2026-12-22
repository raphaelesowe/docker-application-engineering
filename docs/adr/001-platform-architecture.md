# ADR 001 · Local application architecture

**First recorded 16 December 2026 · Revised 22 December 2026 · Accepted for local delivery and CI**

## Decision

Run the storefront, API and database as three Docker Compose services on a single Docker host. Use the same Compose file on a disposable GitHub Actions runner. This revision replaces the initial cloud hosting proposal for Project 1.

## Context

The storefront needs a predictable build, an API reachable from the browser and a database that can outlive its container. A reviewer should be able to start the application without cloud credentials.

## Implementation and tradeoffs

| Decision | Reason | Operational consequence |
| --- | --- | --- |
| Build the frontend with Node.js 24 and serve compiled assets with unprivileged Nginx | Keep build tooling out of the final frontend image | Rebuild to change compiled frontend settings |
| Publish only HTTP on 127.0.0.1:8080 | Give the local browser one entry point | Nginx serves static files and forwards /api/ paths. TLS is outside this local setup |
| Separate application and database networks | Limit direct database connectivity | The backend joins both networks. The frontend has no direct connection to the database network |
| Install Python dependencies in a build stage | Keep compiler tooling out of the runtime | The runtime uses the copied virtual environment as user app |
| Use PostgreSQL 15 with the postgres-data volume | Retain the database through container replacement | Initial role setup runs on an empty data directory. Keep the associated credentials |
| Gate startup on health checks | Allow PostgreSQL to initialise before migrations and the API to start before Nginx | Startup can take longer on a cold build |
| Use GitHub Actions for CI | Run build and HTTP checks on a fresh runner | The workflow removes its temporary volume. It neither deploys the service nor enforces a Trivy gate |

## Limits

A single host can fail. The named volume provides local persistence. Independent restore, high availability and load testing remain unverified. The [security register](../security-findings.md) records residual risks.

[Compose configuration](../../compose.yaml) · [Validation](../validation.md) · [Project overview](../../README.md)
