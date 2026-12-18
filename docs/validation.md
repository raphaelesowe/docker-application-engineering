# Engineering Validation Register

## Project 01

Secure Containerised Application Delivery and Recovery Platform

## Environment Validation

| Test | Actual Result | Status |
|---|---|---|
| WSL2 Ubuntu workspace | Verified | PASS |
| Git installation | 2.53.0 | PASS |
| GitHub authentication | Verified | PASS |
| Docker Engine | 29.10.2 | PASS |
| Docker Compose | 5.8.1 | PASS |
| Docker Buildx | 0.39.0 | PASS |
| AWS CLI | 2.31.35 | PASS |
| CPU architecture | AMD64 | PASS |
| WSL memory | 7.6 GiB | PASS |
| Independent repository | Created and cloned | PASS |

## Implementation Acceptance Tests

| Test | Target | Actual | Status |
|---|---|---|---|
| Application functionality | All defined tests pass | Pending | NOT TESTED |
| Image optimisation | Measure size reduction | Pending | NOT TESTED |
| Build caching | Measure build time improvement | Pending | NOT TESTED |
| Container security | Nonroot and restricted permissions | Pending | NOT TESTED |
| Network isolation | Internal services inaccessible publicly | Pending | NOT TESTED |
| Database migration | Reconcile at least 100 records | Pending | NOT TESTED |
| Volume persistence | No data loss after container recreation | Pending | NOT TESTED |
| Database restoration | Successful independent restore | Pending | NOT TESTED |
| Image portability | AMD64 and ARM64 validation | Pending | NOT TESTED |
| Vulnerability scanning | No unapproved HIGH or CRITICAL findings | Pending | NOT TESTED |
| CI/CD security gate | Failed checks block deployment | Pending | NOT TESTED |
| Application update | Release v1.1.0 successfully | Pending | NOT TESTED |
| Schema compatibility | Previous application works with compatible new schema | Pending | NOT TESTED |
| Application rollback | Within five minutes | Pending | NOT TESTED |
| Database recovery | Within 30 minutes | Pending | NOT TESTED |
| HTTPS | Trusted certificate | Pending | NOT TESTED |
| Monitoring | Controlled failure detected | Pending | NOT TESTED |
| Performance | p95 below 500 ms under 10 concurrent users | Pending | NOT TESTED |
| Infrastructure automation | Repeatable provisioning and teardown | Pending | NOT TESTED |
| AWS expenditure | Below $20 | Pending | NOT TESTED |

## Evidence Standard

Record the test date, commands executed, expected result, actual result, relevant logs, recovery duration and evidence location.

Failed tests must be documented alongside their root causes and corrective actions.

All published evidence must be sanitised to remove credentials and sensitive infrastructure information.

## Original Application Baseline

| Metric | Actual Result |
|---|---|
| Frontend image disk usage | 599 MB |
| Backend image disk usage | 642 MB |
| PostgreSQL image disk usage | 432 MB |
| Running containers | 3 |
| Database tables | 9 |
| Product records | 6 |
| Registered users | 2 |
| Simulated orders | 1 |
| Registration and authentication | PASS |
| Catalogue and basket | PASS |
| Simulated checkout | PASS |
| Database order creation | PASS |
| AWS expenditure | USD 0 |

The frontend baseline is a development image.
Image optimisation comparisons must state this distinction.