# E-commerce storefront with Docker Compose and GitHub Actions

I adapted [Matheus Franco’s ecommerce application](https://github.com/matheusf8/e-commerce) to run a React storefront, a FastAPI service and PostgreSQL with one [Compose file](compose.yaml) locally and in GitHub Actions.

My first CI check accepted an empty catalogue. I spotted the gap when I opened the storefront after a fresh clone on WSL2. The API had returned valid JSON, but there was nothing to browse. The backend now adds six products when the table is empty. [Docker CI](.github/workflows/docker-ci.yml) checks that all six have distinct IDs on a fresh database.

[Release v1.0.0](https://github.com/raphaelesowe/docker-application-engineering/releases/tag/v1.0.0) tags the repository at `19acf13`, including the catalogue fix. The images have separate versions. Compose builds frontend `1.0.1` and backend `1.0.2` locally and pulls `postgres:15-alpine`.

[Passing CI run](https://github.com/raphaelesowe/docker-application-engineering/actions/runs/51175025200) · [Test results](docs/validation.md)

## Run locally

Open Bash on Linux or Ubuntu under WSL2. Install Git, OpenSSL, curl and Docker with the Compose plugin. Start Docker. If you use Docker Desktop, enable integration with your WSL distribution. You need internet access for the build and a free port 8080.

### 1. Clone the repository

```bash
git clone https://github.com/raphaelesowe/docker-application-engineering.git &&
cd docker-application-engineering
```

Run the remaining commands from this directory in the same Bash session. Stop if a command fails.

### 2. Generate local credentials once

This creates a private `.env` with the three values listed in [.env.example](.env.example). Keep the file with the database it initialised. A second clone on the same Docker host can reuse the `retailstore-portfolio_postgres-data` volume. If you already have that volume, reuse its credentials instead of generating new ones.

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

### 3. Build and start the stack

```bash
unset COMPOSE_FILE COMPOSE_PROJECT_NAME POSTGRES_ADMIN_PASSWORD APP_DB_PASSWORD SECRET_KEY &&
docker compose config --quiet &&
docker compose pull db &&
docker compose build &&
docker compose up -d --no-build --wait --wait-timeout 180 &&
docker compose ps
```

All three services should be healthy. Open the [storefront](http://127.0.0.1:8080) and select [Catalog](http://127.0.0.1:8080/catalog). A new database should show six products. Images load from Unsplash.

The [seed script](backend/seed_db.py) creates no accounts. It skips a populated catalogue. If you delete every product, the next backend start restores the six examples.

### 4. Check the application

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

The local check accepts an existing catalogue with at least one product. CI checks for exactly six because it starts with a fresh database. Neither check exercises payments.

Run `docker compose down` to stop and remove the containers while retaining the database. Use `docker compose up -d --wait --wait-timeout 180` to start again. **Adding `-v` to `down` deletes the database volume.**

## How requests reach the database

```mermaid
flowchart TD
    browser["Browser on the Docker host"] -->|"127.0.0.1:8080"| nginx["Frontend · Nginx · UID 101"]
    nginx -->|"Static requests"| assets["Compiled Vite assets in the frontend image"]
    nginx -->|"/api requests"| api["Backend · FastAPI · backend:8000 · UID 10001"]
    api -->|"SQL"| db[("PostgreSQL 15 · db:5432")]
    db --> volume[("Persistent Docker volume")]
```

Only Nginx publishes a host port. It forwards requests under `/api/` to FastAPI, the only service on both the application network and the internal database network. Nginx answers `/health` directly, so the products request is the useful check when the homepage loads but the catalogue fails. It exercises the proxy, API and database together.

Both application images use multi-stage builds to keep Node.js and the Python build tools out of their respective runtime images. Compose limits CPU and memory for all three services. The frontend and backend run without root privileges, drop all Linux capabilities and set `no-new-privileges`. Their root filesystems are read-only, with writable space in `/tmp`. The backend checks its database connection and runs Alembic migrations before starting Uvicorn.

## What I verified

| Check | Result |
| --- | --- |
| Catalogue | All six product IDs survived recreation of the application containers. |
| PostgreSQL | Replacing the database container changed its container ID and preserved the cluster identifier. This tests volume reuse. Backup restoration remains untested. |
| Frontend image | Trivy reported 64 high or critical findings in the upstream development image and 9 in the Nginx runtime image (1.0.1). Critical findings fell from 4 to 0. |
| Backend disk usage | Docker reported 642 MB upstream and 392 MB for backend 1.0.1, a 39% reduction. |

## Security review

On 22 December 2026, Trivy reported **71 high and 1 critical findings** in a local build of backend 1.0.2 from the release source. Trivy ran separately from CI. The [scan record](docs/security-findings.md#release-build) identifies the build and lists any critical findings.

The frontend comparison reflects a change in what ships. The Nginx image serves compiled files and omits the Node.js development environment. The scan counts describe those images and do not measure the security of the JavaScript running in the browser.

[Security findings](docs/security-findings.md) · [Troubleshooting, persistence and rollback](docs/operations.md) · [Architecture decision](docs/adr/001-platform-architecture.md) · [Incident register](docs/incident-register.md)

## Credits

The original application is distributed under the [MIT licence](LICENSE). I adapted the [deployment brief](https://www.freelancer.com/projects/docker/docker-specialist-for-application) as an independent project. My work covers the image builds, networking, database setup, catalogue seeding, dependency updates and CI. See [source provenance](docs/source-provenance.md).
