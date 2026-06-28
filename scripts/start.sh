#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

IMAGE=kanban-pm
PORT="${PORT:-8000}"

docker build -t "$IMAGE" .
docker run -d --rm --name "$IMAGE" -p "${PORT}:8000" --env-file .env "$IMAGE"

echo "Kanban PM running at http://localhost:${PORT}"
