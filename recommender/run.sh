#!/usr/bin/env bash
# One command local demo: ./run.sh          (add --test to run the test suite first)
set -euo pipefail
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
if [ ! -d .venv ]; then "$PY" -m venv .venv; fi
. .venv/bin/activate
pip install -q -r requirements-dev.txt
if [ -f .env ]; then set -a; . ./.env; set +a; fi
if [ "${1:-}" = "--test" ]; then python -m pytest -q tests; fi
echo "Buka http://127.0.0.1:${PORT:-8000}"
exec python -m uvicorn app.main:app --host 127.0.0.1 --port "${PORT:-8000}"
