#!/usr/bin/env bash
# Stop and remove the app containers (Linux/Mac).
set -euo pipefail
cd "$(dirname "$0")/.."
docker compose down
echo "Stopped."
