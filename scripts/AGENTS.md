# Scripts

Start and stop scripts for running the app locally in Docker.

- `start.sh` / `stop.sh` - Mac and Linux (bash)
- `start.ps1` / `stop.ps1` - Windows (PowerShell)

## Usage

From the repo root:

- Mac/Linux: `./scripts/start.sh` then `./scripts/stop.sh`
- Windows: `./scripts/start.ps1` then `./scripts/stop.ps1`

`start` builds the image `kanban-pm`, runs it detached, maps port 8000 (override with the `PORT` env var), and passes `.env` into the container. `stop` stops the container (run with `--rm`, so it is removed on stop).

The app is then at `http://localhost:8000` (`/` serves the frontend, `/api/health` the health check).