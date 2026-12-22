# Security findings register

**Initial review 17 December 2026 · Evidence update 22 December 2026**

The register distinguishes configuration review, runtime observations and residual risks. It covers the local Compose stack.

| ID | Original concern | Evidence and remaining work |
| --- | --- | --- |
| SEC-001 | Database URL in logs | The revised [startup script](../backend/start.sh) reports connection status without printing the URL. Other application logs still need review before sharing |
| SEC-002 | Hardcoded database passwords | Compose requires POSTGRES_ADMIN_PASSWORD and APP_DB_PASSWORD. The root .env was ignored and untracked. Earlier commits need separate review |
| SEC-003 | Hardcoded signing secret | Compose requires SECRET_KEY. CI generates a temporary value. Application fallback values and Git history were not audited here |
| SEC-004 | Published PostgreSQL port | No host binding for 5432 in Compose or the running stack |
| SEC-005 | Published API port | No host binding for 8000. Nginx proxies /api/ and the products request passed in CI |
| SEC-006 | Shared network | The database network is internal. Only the API joins both networks. This is a configuration review |
| SEC-007 | Node.js 18 runtime | Frontend build uses Node.js 24. The final stage uses unprivileged Nginx |
| SEC-008 | Dependencies | Trivy scans completed. Two critical findings remain across the three selected images |
| SEC-009 | Backend root privileges | Runtime identity check returned UID 10001 |
| SEC-010 | Automatic demonstration accounts | Backend 1.0.2 seeds products only. The legacy SQLite script is excluded from the runtime image. Existing accounts are unchanged |
| SEC-011 | Application source mounts | Compose builds application code into images. The database role script is mounted read only |

## Local Trivy results

Counts are findings by package, not unique CVEs. The [README](../README.md#security-review) includes upstream comparisons and scan commands.

| Image | High | Critical | Critical finding |
| --- | ---: | ---: | --- |
| ecommerce-frontend:1.0.1 | 9 | 0 | None reported |
| ecommerce-backend:1.0.1 | 65 | 1 | CVE-2026-85394 in python-jose |
| postgres:15-alpine | 32 | 1 | CVE-2025-68121 in a Go binary |

The backend scan fell from three critical findings in 1.0.0 to one in 1.0.1. Reassess the remaining library advisory and check for a refreshed database image. Trivy reported incomplete OS support information for the PostgreSQL image. Record the next scan against the exact images tested.

Trivy reported DS-0002 for both frontend Dockerfiles. The selected frontend image inherited UID 101 and the running container confirmed it. The development Dockerfile remains unverified. The project scan reported zero secret findings within its scope.

## Release limits

The current workflow runs smoke checks. Trivy ran separately. Review all outstanding high and critical findings before external deployment. Before making the source public, inspect Git history, example files and documentation for real credentials. A clean working tree scan alone cannot establish that earlier commits are clean.
