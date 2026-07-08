#!/usr/bin/env bash
# Build and start the app (Linux/Mac). App served at http://localhost:8000
set -euo pipefail
cd "$(dirname "$0")/.."
docker compose up --build -d
echo "Started. Open http://localhost:8000"
