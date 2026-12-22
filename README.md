# Secure Docker Application Engineering and CI Automation

**Raphael Esowe · Cloud and DevOps Engineering Portfolio**

I containerised a React storefront, a FastAPI service and PostgreSQL so developers can run the same application stack locally and in GitHub Actions. Only Nginx publishes a port, bound to `127.0.0.1:8080`. Both application containers run without root privileges.

## Results

| Measure | Baseline | Result |
| --- | --- | --- |
| Backend image disk usage | 642 MB upstream | 392 MB in 1.0.1, down 39% |
| Frontend high and critical findings | 64 upstream | 9 in 1.0.1, including zero critical |
| Backend high and critical findings | 82 in 1.0.0 | 66 in 1.0.1, including one critical |
| CI smoke tests | Release commit `19acf13` | [Passed on main](https://github.com/raphaelesowe/docker-application-engineering/actions/runs/51175025200) with six distinct products |

**Scope.** This project covers local application delivery and automated integration checks. The recorded scans showed one critical finding each in the backend and database images. See the [security review](#security-review) before considering external use.

## Project brief and attribution

A storefront release needs to preserve orders, keep the database private and catch dependency conflicts before rollout. I adapted [Freelancer project 40522033, Docker Specialist for Application Deployment](https://www.freelancer.com/projects/docker/docker-specialist-for-application) as an independent portfolio exercise. No paid client was involved.

Matheus Franco wrote the original [e-commerce application](https://github.com/matheusf8/e-commerce), released under the MIT licence. My work covers the Docker builds, networking, dependency remediation, runtime checks and CI workflow. See [source provenance](docs/source-provenance.md) and [LICENSE](LICENSE).

## Request flow

```mermaid
flowchart TD
    browser["Browser on the Docker host"] -->|"127.0.0.1:8080"| nginx["Frontend · Nginx · UID 101"]
    nginx -->|"Static requests"| assets["Compiled Vite assets in the frontend image"]
    nginx -->|"/api requests"| api["Backend · FastAPI · backend:8000 · UID 10001"]
    api -->|"SQL"| db[("PostgreSQL 15 · db:5432")]
    db --> volume[("Persistent Docker volume")]
```

Nginx serves the storefront and answers `/health` itself. Requests under `/api/` keep their path when Nginx forwards them to FastAPI on the `application` network. The backend also joins the internal `database` network, where it connects to PostgreSQL as `ecommerce_user`. Neither the API nor PostgreSQL publishes a host port.

Both application services use read only root filesystems, writable temporary storage at `/tmp`, dropped Linux capabilities and `no-new-privileges`. Compose limits CPU and memory for all three services.

The frontend build uses Node.js 24 to compile the site. The final image serves the resulting files with unprivileged Nginx. The backend build installs Python dependencies in a virtual environment and copies it into a Python 3.11 slim runtime. The compiler and development headers stay in the build stage.

## Run locally

Use Bash on Linux or Ubuntu under WSL2. Install Git, OpenSSL, curl and Docker with the Compose plugin. Start Docker and enable WSL integration if using Docker Desktop. Building requires internet access. Trivy is optional for the separate security review.

### 1. Check out the application

Start in a parent directory with no existing `docker-application-engineering` folder. Clone the default branch and run the stack locally on port 8080.

```bash
git clone https://github.com/raphaelesowe/docker-application-engineering.git &&
cd docker-application-engineering
```

Run the remaining blocks from the repository root. Stop if a command fails. Check that the Docker daemon responds and that Compose supports the wait timeout.

```bash
test -f compose.yaml && test -f frontend/Dockerfile && test -f backend/Dockerfile &&
test -s database/init/01-app-role.sql && test -s backend/start.sh &&
docker info >/dev/null &&
docker compose version &&
docker compose up --help | grep -F -- '--wait-timeout'
```

### 2. Create local credentials

Use a clean Docker environment for first setup. This stack uses the Compose project name `retailstore-portfolio`, local image tags and host port 8080. Cloning into another directory on the same Docker host can reuse existing resources. If you already run this project, keep the original credentials with the original database. Use a separate Docker environment for a clean reproduction test.

The [example file](.env.example) lists the three required names. The root `.env` needs three values. On a fresh clone, run this block once. It generates random values and refuses to overwrite an existing file. Do not copy empty placeholders into `.env`. Keep real credentials out of Git and terminal screenshots.

```bash
(
  set -euC
  umask 077
  test -f compose.yaml
  set +x
  if [ -e .env ] || [ -L .env ]; then
    echo 'Existing .env left unchanged. Check it before continuing.' >&2
    exit 1
  fi
  git check-ignore -q .env || {
    echo 'Stop. The root .env must be ignored and untracked.' >&2
    exit 1
  }
  admin_password=$(openssl rand -hex 24)
  app_password=$(openssl rand -hex 24)
  secret_key=$(openssl rand -hex 32)
  {
    printf 'POSTGRES_ADMIN_PASSWORD=%s\n' "$admin_password"
    printf 'APP_DB_PASSWORD=%s\n' "$app_password"
    printf 'SECRET_KEY=%s\n' "$secret_key"
  } > .env
)
```

### 3. Build and start

Use a new Bash session if you need to preserve previously exported credentials. The first command clears shell overrides for these three variables. The service list should include `frontend`, `backend` and `db`.

```bash
unset POSTGRES_ADMIN_PASSWORD APP_DB_PASSWORD SECRET_KEY &&
docker compose config --quiet &&
docker compose config --services
```

Once the service names match, build both application images and start the stack.

```bash
docker compose pull db &&
docker compose build &&
docker compose up -d --no-build --wait --wait-timeout 180 &&
docker compose ps
```

On an empty `postgres-data` volume, PostgreSQL runs [the application role script](database/init/01-app-role.sql). The database health check connects as `ecommerce_user`. [The backend startup script](backend/start.sh) checks connectivity, applies Alembic migrations and starts Uvicorn. Nginx waits for the backend health check.

Expect three healthy services. Open [the storefront](http://127.0.0.1:8080) and check that the page loads. Open [Catalog](http://127.0.0.1:8080/catalog) to see six demonstration products on a fresh installation. After migrations, the backend inserts the six products only if the products table is empty. It creates no accounts. Deleting every product causes the next backend start to repopulate the catalogue. Product images load from Unsplash. If startup fails, see [troubleshooting](#troubleshooting-and-rollback). The base image tags and indirect dependencies can change over time, so later builds may differ in size and scan results.

## Verify the running stack

The following checks cover the frontend, the API route through Nginx, Python dependencies and the two application users. The JSON check runs inside the backend container, so the host does not need Python.

```bash
(
  set -eo pipefail
  base=http://127.0.0.1:8080
  curl -fsS --max-time 15 "$base/" >/dev/null
  health=$(curl -fsS --max-time 15 "$base/health")
  test "$health" = ok
  curl -fsS --max-time 15 "$base/api/products" |
    docker compose exec -T backend python -c 'import json,sys; sys.exit(0 if json.load(sys.stdin)["items"] else "Empty catalogue")'
  docker compose exec -T backend python -m pip check
  test "$(docker compose exec -T frontend id -u)" = 101
  test "$(docker compose exec -T backend id -u)" = 10001
  echo 'Smoke checks passed'
)
```

A pass confirms that the products endpoint returns JSON with at least one product. It does not test checkout or payment processing.

### Optional persistence check

Use a disposable local stack with all three services healthy. The following check briefly stops the stack. It compares the PostgreSQL cluster identifier before and after database container recreation. The check inserts no test orders. The query uses the database administrator inside the database container.

```bash
(
  set -eu
  cluster_id() {
    docker compose exec -T db sh -ec '
      export PGPASSWORD="$POSTGRES_PASSWORD"
      exec psql -X -w -h 127.0.0.1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
        -v ON_ERROR_STOP=1 -Atc "SELECT system_identifier FROM pg_control_system();"
    '
  }
  old_container=$(docker compose ps -q db)
  test -n "$old_container"
  before=$(cluster_id)
  [[ "$before" =~ ^-?[0-9]+$ ]]
  docker compose down
  docker compose up -d --no-build --wait --wait-timeout 180
  new_container=$(docker compose ps -q db)
  test -n "$new_container"
  test "$old_container" != "$new_container"
  after=$(cluster_id)
  test "$before" = "$after" || { echo 'Database cluster changed' >&2; exit 1; }
  echo 'New database container, same PostgreSQL cluster'
)
```

Repeat the smoke checks. The same cluster identifier indicates that PostgreSQL reused the initialised database. This check does not verify individual order contents or prove that a backup can be restored.

Stop the local stack with `docker compose down`. Omit `-v` to keep `postgres-data`. The CI workflow uses `-v` only on its disposable runner.

## Continuous integration

[Docker CI](.github/workflows/docker-ci.yml) runs on pushes to `main` and `feature/application-development`, and on pull requests targeting `main`. GitHub Actions generates temporary credentials, validates Compose, builds both application images, starts the stack and checks dependencies, frontend health and the API response through Nginx. On a fresh database, CI requires six products with distinct IDs. Cleanup removes the disposable test environment.

[Workflow history](https://github.com/raphaelesowe/docker-application-engineering/actions/workflows/docker-ci.yml). Trivy scans were run separately from this workflow.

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

The first backend rebuild increased findings despite a smaller image. After upgrading FastAPI, Pydantic, AnyIO and python-jose and rebuilding, Python findings fell from 16 to 11. Debian findings fell from 66 to 55. The combined total fell from 82 to 66. The remaining critical findings were CVE-2026-85394 in python-jose and CVE-2025-68121 in a Go binary in the PostgreSQL image. Review both before external deployment. Trivy also warned about OS support data for the upstream frontend and PostgreSQL image.

The local project scan reported zero secret findings in its scope and two DS-0002 warnings. The running frontend inherited UID 101 from its base image. The separate development Dockerfile remains unverified. See the [security register](docs/security-findings.md#git-history-review) for the separate Gitleaks scan.

The table records earlier builds. Scan the current images separately with Trivy. Results can change with image updates and advisory data.

```bash
(
  set -e
  for image in ecommerce-frontend:1.0.1 ecommerce-backend:1.0.2 postgres:15-alpine
  do
    trivy image --image-src docker --scanners vuln --severity HIGH,CRITICAL "$image"
  done
)
```

## Troubleshooting and rollback

If the database fails its health check after changing `.env`, check that the original credentials match the existing volume. The initialisation script runs only on an empty data directory. Restore the matching credentials before retrying. Do not delete a volume to resolve a login failure.

If port 8080 is occupied, identify the existing listener before starting a second stack. If startup times out, use `docker compose ps -a` and `docker compose logs --tail 80 frontend backend db`. Review logs locally and redact credentials before sharing. If the frontend responds but product requests fail, query the backend from Nginx to isolate proxy issues.

```bash
docker compose exec -T frontend wget -qO- http://backend:8000/health
```

**Rollback plan.** A fresh clone builds frontend 1.0.1 and backend 1.0.2. Before switching to an older backend, set `SEED_DB` to `false` to prevent legacy account creation. An older image must already be available for a rollback. Use a disposable environment, check database migration compatibility and preserve the original configuration. For a compatible, previously approved version, change the backend tag in `compose.yaml`, recreate the backend with `docker compose up -d --no-build --no-deps --wait --wait-timeout 180 backend` and repeat the checks through Nginx. If Nginx still points to an old container address, restart the frontend with `docker compose restart frontend`. Restore the original tag and repeat the checks. Changing an image cannot undo database migrations. Version 1.0.0 had additional critical findings.

## Engineering records

[Architecture decision](docs/adr/001-platform-architecture.md) · [Validation](docs/validation.md) · [Security findings](docs/security-findings.md) · [Incident register](docs/incident-register.md) · [Source provenance](docs/source-provenance.md)
