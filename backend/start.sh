#!/bin/bash

set -euo pipefail

: "${DATABASE_URL:?DATABASE_URL must be configured}"

echo "Checking PostgreSQL connectivity..."

python - <<'PY'
import os
import sys
import time

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import OperationalError

try:
    url = make_url(os.environ["DATABASE_URL"])

    if url.get_backend_name() != "postgresql":
        sys.exit("PostgreSQL is required.")

    engine = create_engine(
        url,
        connect_args={"connect_timeout": 3}
    )

except Exception as exc:
    sys.exit(f"Invalid database configuration: {type(exc).__name__}")

for attempt in range(1, 31):
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        print("Database is ready.")
        break

    except OperationalError:
        print(f"Database unavailable. Attempt {attempt}/30.")

        if attempt == 30:
            sys.exit("Database connection failed.")

        time.sleep(2)

    except Exception as exc:
        sys.exit(f"Database check failed: {type(exc).__name__}")

engine.dispose()
PY

echo "Running database migrations..."
alembic upgrade head

if [ "${SEED_DB:-false}" = "true" ]; then
    echo "Loading demonstration data..."
    python seed_db.py
else
    echo "Database seeding disabled."
fi

echo "Starting application server..."

exec uvicorn main:app --host 0.0.0.0 --port "${PORT:-8000}"