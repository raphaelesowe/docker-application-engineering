# Engineering Incident Register

## P01-INC-001: GitHub CLI Compatibility Failure

Date: 17 December 2026

- Symptom: Pull request retrieval failed with a GraphQL deprecation error.
- Root cause: GitHub CLI 2.46.0 queried the deprecated Projects Classic API.
- Investigation: Checked the installed GitHub CLI version.
- Corrective action: Installed GitHub CLI from the official package repository.
- Updated version: 2.108.0.
- Verification: Authentication retained and pull request retrieved successfully.
- Status: RESOLVED.

## P01-INC-002: Application Authentication Error

Date: 17 December 2026

- Symptom: Adding products to the basket returned Missing authorization header.
- Root cause: Customer attempted a protected operation without authentication.
- Investigation: Verified frontend accessibility, API availability and authentication endpoints.
- Corrective action: Registered and authenticated a synthetic test customer.
- Verification: Basket operations, checkout and database order creation succeeded.
- Application code changes: None.
- Infrastructure changes: None.
- Status: RESOLVED.

## P01-INC-003 · Backend dependency resolution

**22 December 2026 · Resolved for image 1.0.1**

The first upgrade dry run failed because FastAPI 0.168.3 required Pydantic 2.9.0 or later while the project pinned 2.5.0. Updating the Pydantic pin to 2.14.4 allowed dependency resolution. The rebuild succeeded, pip check passed and the services became healthy. The [security review](security-findings.md) tracks the remaining findings separately.

## Engineering Lessons

- Verify tooling compatibility before modifying repository configuration.
- Distinguish application authentication failures from infrastructure failures.
- Validate corrective actions using observable evidence.
- Do not weaken security controls to resolve authentication errors.
