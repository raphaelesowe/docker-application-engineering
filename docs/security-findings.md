# Security Findings Register

Assessment date: 17 December 2026

## Identified Findings

| ID | Finding | Planned Remediation | Status |
|---|---|---|---|
| SEC-001 | Database connection URL containing credentials printed in startup logs | Remove sensitive logging | OPEN |
| SEC-002 | Hardcoded database credentials | Secure secret injection using AWS Parameter Store | OPEN |
| SEC-003 | Hardcoded JWT signing secret | Generate and securely manage signing secret | OPEN |
| SEC-004 | PostgreSQL port published on host | Remove database port publishing | FIXED IN BASELINE |
| SEC-005 | Backend port published on host | Route API traffic through Nginx | RESTRICTED LOCALLY |
| SEC-006 | All containers share one network | Implement network segmentation | OPEN |
| SEC-007 | Unsupported Node.js 18 runtime | Upgrade to supported LTS version | OPEN |
| SEC-008 | Potentially vulnerable application dependencies | Trivy scanning and dependency remediation | SCAN PENDING |
| SEC-009 | No explicit nonroot backend container user | Implement least privilege execution | OPEN |
| SEC-010 | Automatic creation of demonstration accounts | Controlled database initialisation | OPEN |
| SEC-011 | Application source directories mounted into containers | Deploy immutable application images | OPEN |

## Remediation Standard

Each finding must have documented corrective action, verification results and supporting evidence.

Findings must not be marked resolved without successful validation.

No real credentials, access tokens or customer information may appear in published evidence.

## Release Security Gate

No unapproved HIGH or CRITICAL vulnerability findings may remain before public deployment.
