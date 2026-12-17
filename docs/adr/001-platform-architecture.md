# ADR 001: Application Platform Architecture

**Date:** 16 December 2026

**Status:** Accepted design, implementation validation pending

## Context

The simulated ecommerce business requires reproducible application deployments, improved security, persistent storage, automated delivery and reliable recovery procedures.

The project has a maximum AWS resource consumption budget of $20.

## Architecture Decisions

| Decision | Selected Solution | Justification |
|---|---|---|
| Application packaging | Docker | Consistent dependencies and portable application images |
| Container management | Docker Compose | Appropriate for a modest single server workload |
| Computing infrastructure | Amazon EC2 | Direct control over the Linux and Docker environment |
| Database | Containerised PostgreSQL | Meets persistence and database administration requirements |
| CI/CD | GitHub Actions | Automated delivery without maintaining a dedicated Jenkins server |
| Registry | Amazon ECR | Secure distribution of versioned container images |
| Reverse proxy | Nginx | Application routing and HTTPS termination |
| Authentication | IAM and OIDC | Temporary pipeline credentials |
| Administration | Systems Manager | Removes the requirement for public inbound SSH |
| Secrets | Parameter Store | Cost efficient encrypted parameter storage |
| Backups | Amazon S3 | Independent database backup storage |
| Monitoring | CloudWatch | Centralised infrastructure and application visibility |
| Provisioning | AWS CLI and Bash | Reproducible, idempotent infrastructure automation |

## Alternatives Considered

Amazon RDS would reduce database administration responsibilities but introduce separate infrastructure and reduce the scope of containerised database operations.

Amazon ECS and EKS provide orchestration capabilities that are not justified by the assumed initial workload.

An Application Load Balancer would introduce additional infrastructure costs without resolving the single host availability limitation.

## Jenkins Replacement

GitHub Actions replaces Jenkins in this independent simulation.

Jenkins pipelines, agents and credentials are represented by GitHub workflows, hosted runners and OIDC authentication. Deployment controls will use trusted branches and supported approval mechanisms.

Replacing a mandatory client technology would require client approval in an actual commercial engagement.

## Accepted Risks

- Single application host and Availability Zone
- Potential downtime during container replacement
- Self managed PostgreSQL maintenance
- Limited automatic scaling

These risks will be addressed through appropriate monitoring, independent backups and tested recovery procedures.

## Validation

Architecture decisions remain subject to security, performance, recovery and financial testing.