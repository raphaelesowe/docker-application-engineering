# Local operations

Run these commands in Bash from the repository root, using the same environment as the [setup instructions](../README.md#run-locally).

## Troubleshooting

If startup times out, run `docker compose ps -a` and `docker compose logs --tail 80 frontend backend db`. Redact credentials before sharing logs.

| Symptom | First check |
| --- | --- |
| Port 8080 is in use | Check `docker ps` for an existing port mapping. Stop the conflicting service only if it is yours to stop. |
| Database stays unhealthy after editing `.env` | Restore the original credentials. PostgreSQL runs the [role script](../database/init/01-app-role.sql) only on an empty data directory. Keep the volume. |
| Homepage loads but the catalogue fails | Compare the API response through Nginx with the backend health endpoint below. |
| Product names appear without pictures | Check browser access to Unsplash. |

```bash
curl -fsS http://127.0.0.1:8080/api/products
docker compose exec -T frontend wget -qO- http://backend:8000/health
```

## Verify volume reuse

This test stops the entire stack. Use a disposable environment. The database administrator reads the PostgreSQL cluster identifier before and after container replacement.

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

Repeat the [application checks](../README.md#4-check-the-application). The cluster identifier alone cannot verify individual order contents or restore a lost volume.

## Scan the images

Trivy is optional. Run it against the locally built tags after startup and compare the results with the [dated findings](security-findings.md). Base image tags, indirect dependencies and advisory data can change between builds.

```bash
(
  set -e
  for image in ecommerce-frontend:1.0.1 ecommerce-backend:1.0.2 postgres:15-alpine
  do
    trivy image --image-src docker --scanners vuln --severity HIGH,CRITICAL "$image"
  done
)
```

## Backend rollback plan

This procedure has not been exercised. Use a disposable stack. Confirm that the previous image exists locally and works with the current database schema. The [startup script](../backend/start.sh) runs migrations. Switching images cannot reverse them.

1. Record the current backend tag and `SEED_DB` value in `compose.yaml`. The release uses `1.0.2` and `"true"`.
2. Set `SEED_DB` to `"false"` before running an older image to avoid creating legacy accounts. Select a compatible backend tag. Avoid `ecommerce-backend:1.0.0` because of its additional critical findings. The repository release `v1.0.0` uses `ecommerce-backend:1.0.2`.
3. Run the commands below and repeat the application checks. Restarting Nginx refreshes the address it uses for the backend.
4. Restore **both** the original backend tag and `SEED_DB` setting. Run the same commands and checks again.

```bash
docker compose config --quiet &&
docker compose up -d --no-build --no-deps --wait --wait-timeout 180 backend &&
docker compose restart frontend &&
docker compose up -d --no-build --wait --wait-timeout 180
```
