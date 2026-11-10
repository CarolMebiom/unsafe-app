#!/bin/sh
set -eu

python -m backend.seed
exec uvicorn backend.main:app --host 0.0.0.0 --port "${DEMO_PORT:-8000}"
