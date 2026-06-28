# Backend

Python FastAPI app. Serves the API under `/api` and the static frontend at `/`. Managed with `uv`.

## Layout

- `pyproject.toml` - project metadata, dependencies, and pytest config (`uv` manages the env; `uv.lock` pins versions)
- `app/main.py` - FastAPI app: `SessionMiddleware`, `GET /api/health`, includes the auth and board routers, then mounts the static frontend at `/` (so `/api/*` wins). Serves `STATIC_DIR` (the built export when present, else `static/`).
- `app/auth.py` - cookie-session auth: `POST /api/login`, `POST /api/logout`, `GET /api/me`, and the `require_user` dependency (401 when unauthenticated). Credentials default to `user`/`password` (`APP_USERNAME`/`APP_PASSWORD`).
- `app/board.py` - `GET /api/board` and `PUT /api/board` (both `require_user`); PUT validates against the board models.
- `app/models.py` - Pydantic `Card`/`Column`/`BoardData` mirroring the frontend shape.
- `app/db.py` - SQLite layer (stdlib `sqlite3`): creates `users`/`boards` tables if missing, returns/seeds a default board, upserts on save. DB at `backend/data/app.db` (override `DATABASE_PATH`).
- `app/seed.py` - the default board document (mirrors the frontend demo data).
- `static/` - placeholder served at `/` until the frontend export is present.
- `tests/` - pytest suite using FastAPI `TestClient` (board tests use an isolated `DATABASE_PATH` per test)

## Commands

Run from `backend/`:

- `uv sync` - create/update the virtual env from the lockfile
- `uv run pytest` - run tests
- `uv run uvicorn app.main:app --reload` - run the dev server (default port 8000)

## Notes

- Python 3.11+.
- The container runs `uvicorn app.main:app` on `0.0.0.0:8000` (see root `Dockerfile`).