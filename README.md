# Secure Containerised Application Delivery and Recovery Platform

**Raphael Esowe · Cloud and DevOps Engineering Portfolio**

I containerised a React storefront, FastAPI service and PostgreSQL database so that a developer and a GitHub Actions runner can build and test the same stack. The local release runs both application containers without root privileges and exposes only Nginx on the host.

**Current scope.** Docker Compose and continuous integration have been tested. AWS deployment, continuous delivery and recovery from an independent backup remain planned.

## Project brief and attribution

A storefront release needs to preserve orders, keep the database private and catch dependency conflicts before rollout. I adapted [Freelancer project 40522033, Docker Specialist for Application Deployment](https://www.freelancer.com/projects/docker/docker-specialist-for-application) as an independent portfolio exercise. No paid client was involved.

Matheus Franco wrote the original [e-commerce application](https://github.com/matheusf8/e-commerce), released under the MIT licence. My work covers the Docker builds, networking, dependency remediation, runtime checks and CI workflow. See [source provenance](docs/source-provenance.md) and [LICENSE](LICENSE).

## Results

The backend image used 392 MB of local disk space, down from 642 MB upstream (39% less). Trivy reported four critical findings in the upstream frontend and zero in version 1.0.1. The backend and database images each retained one critical finding.

## Request flow

```mermaid
flowchart TD
    browser["Browser on the Docker host"] -->|"127.0.0.1:8080"| nginx["Frontend · Nginx · UID 101"]
    nginx -->|"Static requests"| assets["Compiled Vite assets in the frontend image"]
    nginx -->|"/api requests"| api["Backend · FastAPI · backend:8000 · UID 10001"]
    api -->|"SQL"| db[("PostgreSQL 15 · db:5432")]
    db --> volume[("Persistent Docker volume")]
```

Only Nginx publishes a host port. The browser uses the same origin for static files and API requests. Nginx forwards API traffic to the backend over the Compose network. PostgreSQL stays internal.

The frontend build uses Node.js 24 to compile the site. The final image serves the resulting files with unprivileged Nginx. The backend build installs Python dependencies in a virtual environment and copies it into a Python 3.11 slim runtime. The compiler and development headers stay in the build stage.

## Run locally

Use Bash with Git, Docker Engine or Docker Desktop, Docker Compose v2, OpenSSL and curl. Run the commands from the repository root after cloning.

```bash
git clone https://github.com/raphaelesowe/docker-application-engineering.git
cd docker-application-engineering
```

For a fresh local database, create credentials once. This block leaves an existing root `.env` untouched. Keep the file private and reuse it with the same database volume.

```bash
if [ ! -e .env ]; then
  (
    umask 077
    set -C
    {
      printf 'POSTGRES_ADMIN_PASSWORD=%s\n' "$(openssl rand -hex 24)"
      printf 'APP_DB_PASSWORD=%s\n' "$(openssl rand -hex 24)"
      printf 'SECRET_KEY=%s\n' "$(openssl rand -hex 32)"
    } > .env
  )
fi
```

```bash
docker compose config --quiet
docker compose pull db
docker compose build
docker compose up -d --no-build --wait --wait-timeout 180
docker compose ps
```

Open [the storefront](http://127.0.0.1:8080). All three services should report healthy.

## Verify the running stack

| Check | Command | Expected result |
| --- | --- | --- |
| Nginx | `curl -fsS http://127.0.0.1:8080/health` | `ok` |
| API through Nginx | `curl -fsS http://127.0.0.1:8080/api/products` | Product data as JSON |
| Python dependencies | `docker compose exec -T backend python -m pip check` | No broken requirements |
| Frontend identity | `docker compose exec -T frontend id -u` | 101 |
| Backend identity | `docker compose exec -T backend id -u` | 10001 |

To check data retention, record the order count with a known test order, recreate the stack and compare the count. The local check after the backend update returned one order.

```bash
count_orders() {
  docker compose exec -T db psql -U ecommerce_user -d ecommerce_db \
    -Atc 'SELECT count(*) FROM orders;'
}
count_orders
docker compose down
docker compose up -d --no-build --wait --wait-timeout 180
count_orders
```

Use `docker compose down` to stop the stack and retain the named volume. Adding `-v` removes the project’s named volumes. A persistence check does not establish that a backup can be restored.

## Continuous integration

[Docker CI](.github/workflows/docker-ci.yml) runs on pushes to `main` and `feature/application-development`, and on pull requests targeting `main`. GitHub Actions generates temporary credentials, validates Compose, builds both application images, starts the stack and checks dependencies, frontend health and the API response through Nginx. Cleanup removes the disposable test environment.

[Workflow history](https://github.com/raphaelesowe/docker-application-engineering/actions/workflows/docker-ci.yml) · Run 1 passed on commit `1783347` in 2 minutes 55 seconds. This workflow tests the stack. It does not publish images or deploy to AWS.

## Security review

Local Trivy image scans on 22 December 2026 counted package findings across operating system and application dependencies. A CVE affecting several packages can appear more than once.

| Image | High | Critical | Total |
| --- | ---: | ---: | ---: |
| ecommerce-frontend:upstream | 60 | 4 | 64 |
| ecommerce-frontend:1.0.1 | 9 | 0 | 9 |
| ecommerce-backend:upstream | 71 | 3 | 74 |
| ecommerce-backend:1.0.0 | 79 | 3 | 82 |
| ecommerce-backend:1.0.1 | 65 | 1 | 66 |
| postgres:15-alpine | 32 | 1 | 33 |

The first backend rebuild increased findings despite a smaller image. Updating FastAPI, Pydantic, AnyIO and python-jose and rebuilding reduced the total from 82 to 66. The remaining critical findings were CVE-2026-85394 in python-jose and CVE-2025-68121 in a Go binary in the PostgreSQL image. Review both before external deployment. Trivy also warned about OS support data for the upstream frontend and PostgreSQL image.

The project scan reported zero secret findings and two DS-0002 warnings. The running frontend inherited UID 101 from its base image. The separate development Dockerfile remains unverified.

Reproduce the image checks with Trivy installed. Results can change with image updates and advisory data.

```bash
for image in ecommerce-frontend:1.0.1 ecommerce-backend:1.0.1 postgres:15-alpine
do
  trivy image --image-src docker --scanners vuln --severity HIGH,CRITICAL "$image"
done
```

## Troubleshooting and rollback

If startup times out, use `docker compose ps -a` and `docker compose logs --tail 80 backend db`. If the frontend responds but product requests fail, query the backend from Nginx to isolate proxy issues.

```bash
docker compose exec -T frontend wget -qO- http://backend:8000/health
```

For a local backend rollback, first check schema compatibility and confirm that `docker image inspect ecommerce-backend:1.0.0` succeeds. Change only the backend image tag in `compose.yaml` to `1.0.0` and run the following command.

```bash
docker compose up -d --no-build --no-deps --wait --wait-timeout 180 backend
```

Repeat the API and order checks. This changes the application image only. It cannot reverse migrations. Version 1.0.0 has additional critical findings, so restore 1.0.1 after the exercise.

## Proposed AWS deployment and recovery plan

The proposed Terraform environment in London (`eu-west-2`) has a US$20 lab budget. Actual costs and capacity have yet to be measured.

| Area | Proposed design |
| --- | --- |
| Compute | One EC2 `m7i-flex.large` running Ubuntu Server 24.04 LTS, with 2 vCPUs and 8 GiB memory |
| Storage | 30 GiB encrypted gp3 EBS storage and independent PostgreSQL backups in S3 |
| Delivery | Versioned images in ECR, GitHub Actions authentication through OIDC and IAM, deployment through Systems Manager |
| Operations | Parameter Store for encrypted secrets and CloudWatch for logs, metrics and alarms |

The application and database would share a single point of failure. To validate recovery, restore a backup into an isolated database, compare order records and test the API. Record elapsed recovery time and the age of the newest recovered order. Measure CPU, memory and response times before choosing a longer term instance size.

## Engineering records

[Validation](docs/validation.md) · [Security findings](docs/security-findings.md) · [Incident register](docs/incident-register.md) · [Source provenance](docs/source-provenance.md)
