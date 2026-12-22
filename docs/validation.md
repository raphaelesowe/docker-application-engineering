# Engineering validation register

**Secure Docker Application Engineering and CI Automation · 22 December 2026**

## Evidence for the updated stack

These observations apply to the recorded builds. The [README](../README.md) contains commands for another run.

| Check | Observed result | Evidence |
| --- | --- | --- |
| Configuration and startup | Compose accepted the configuration. Frontend, backend and database reported healthy | docker compose config --quiet and docker compose ps |
| Application identity | Nginx ran as UID 101 and the API as UID 10001 | docker compose exec frontend id and docker compose exec backend id |
| Host ports | Only 127.0.0.1:8080 was published. API and database ports had no host mappings | Compose configuration and running service list |
| Network configuration | Frontend and database use separate networks. Backend joins both | [Compose file](../compose.yaml), configuration review |
| Frontend health | GET /health returned ok | Local curl request |
| API connectivity | The frontend reached backend:8000/health. The products route through Nginx returned parseable JSON in CI | Local wget and GitHub Actions |
| Dependencies | pip check found no broken requirements | Backend image 1.0.1 and CI |
| Image disk usage | Backend fell from 642 MB upstream to 392 MB in 1.0.1, a 39% reduction | Docker image listing, disk usage column |
| Backend update | One order was present after switching to 1.0.1 | SELECT count(*) FROM orders |
| Vulnerabilities | Local Trivy scans completed with unresolved findings | [Security register](security-findings.md) |
| Continuous integration | Docker CI run 1 passed in 2 min 55 s on commit 1783347 | [Workflow history](https://github.com/raphaelesowe/docker-application-engineering/actions/workflows/docker-ci.yml) |

## Checks still to record

| Check | Acceptance criterion | Status |
| --- | --- | --- |
| Fresh clone using the published instructions | Build from a clean checkout with generated local credentials and pass the README smoke checks | Pending |
| Database container replacement | New container ID and unchanged PostgreSQL cluster identifier | Pending |
| Application rollback | Compatible previous image starts and API checks pass | Procedure documented, execution unverified |

The existing CI run used temporary runner credentials. It did not exercise the README credential generator. The one order observed after the backend update does not establish database container replacement or backup restoration.

## Original application baseline

The initial local test used the upstream application with network restrictions and synthetic data. The frontend baseline was a development image. Its disk usage is not directly comparable with the final static web server.

| Measure | Original observation |
| --- | --- |
| Frontend / backend / PostgreSQL disk usage | 599 MB / 642 MB / 432 MB |
| Running containers / database tables | 3 / 9 |
| Products / users / simulated orders | 6 / 2 / 1 |
| Registration, login, basket and simulated checkout | Passed in the baseline test |

The current Compose configuration disables automatic seeding. A new installation may have no products or orders. Baseline checkout results do not establish checkout behaviour for the updated build.

## Recorded workstation

Ubuntu on WSL2, AMD64, 7.6 GiB WSL memory, Git 2.53.0, Docker Engine 29.10.2, Compose 5.8.1 and Buildx 0.39.0. These describe the original workstation and are not minimum requirements.

When adding results, record the date, commit, tool versions and observed outcome. Remove secrets and personal data from evidence.
