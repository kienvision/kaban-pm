#!/usr/bin/env bash
set -euo pipefail

IMAGE=kanban-pm

docker stop "$IMAGE"
echo "Stopped ${IMAGE}"
