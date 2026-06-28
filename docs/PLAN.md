# Project Plan: Kanban PM MVP

Detailed, checklist-driven plan for the Project Management MVP. Each part lists substeps, tests, and success criteria. Parts are executed in order; the user approves this plan before Part 2 begins, and signs off the database approach in Part 5.

## Key decisions (confirmed)

- Database: store the whole board as a single JSON document per user, in a SQLite row. Matches the frontend `BoardData` shape; no normalized tables for the MVP.
- Card editing: add a card-edit UI (title + details). The demo currently lacks it; required by "cards can be edited" and the AI editing feature.
- Auth: backend sets a signed, HTTP-only session cookie on login. Protected API routes validate it. Credentials hardcoded to `user` / `password`.
- Model/AI: OpenRouter, model `openai/gpt-oss-120b:free`, key from `.env` (`OPENROUTER_API_KEY`). Use Structured Outputs (JSON schema); fall back to JSON-in-prompt if the free model rejects schema enforcement (verified in Part 8).

## Stack summary

- Frontend: Next.js 16 (App Router) + React 19, statically exported (`output: 'export'`) to `out/`.
- Backend: Python FastAPI, `uv` package manager, serves the static frontend at `/` and the API under `/api`.
- Storage: SQLite file (created on first run if missing).
- Packaging: single Docker container. Start/stop scripts in `scripts/` for Mac, PC, Linux.

## Conventions

- Simplicity first: no extra features, no speculative abstraction, no unnecessary defensive code.
- Root-cause every bug with evidence before fixing.
- No emojis. Keep READMEs minimal.
- Colors per AGENTS.md color scheme.

---

## Part 1: Plan (this document)

- [ ] Enrich this plan with detailed substeps, tests, and success criteria per part
- [ ] Create `frontend/AGENTS.md` describing the existing frontend code
- [ ] Reconcile open questions (DB model, card editing, auth) with the user
- [ ] Get user approval of this plan

Tests / success criteria:
- User confirms the plan and decisions above. No code is written until approval.

---

## Part 2: Scaffolding (Docker + FastAPI + scripts)

Goal: a runnable container that serves a placeholder static page at `/` and answers an API health call, proving the local Docker + FastAPI loop works end to end.

- [ ] `backend/`: FastAPI app (`uv`-managed) with `pyproject.toml`, app entry, and dependencies (fastapi, uvicorn)
- [ ] `GET /api/health` returns `{"status": "ok"}`
- [ ] Serve a static `index.html` "hello world" at `/` from a `static/` directory
- [ ] `Dockerfile` (uv-based) building one image that runs uvicorn; document exposed port
- [ ] `.dockerignore`
- [ ] `scripts/start.sh`, `scripts/stop.sh` (Mac/Linux) and `scripts/start.ps1`, `scripts/stop.ps1` (PC) - build/run/stop the container
- [ ] Backend test: `GET /api/health` returns 200 with expected body (pytest + httpx/TestClient)
- [ ] Update `backend/AGENTS.md` and `scripts/AGENTS.md`

Tests / success criteria:
- `pytest` passes for the health route.
- Running the start script builds and runs the container; `http://localhost:<port>/` shows the hello-world page and `http://localhost:<port>/api/health` returns ok.
- Stop script stops/removes the container cleanly.

---

## Part 3: Add the frontend (static build, served by FastAPI)

Goal: the real demo Kanban board renders at `/`, served as a static export from FastAPI.

- [x] Set `output: 'export'` in `frontend/next.config.ts`; confirm export produces `out/`
- [x] Build the frontend and have the Docker build copy `out/` into the image; FastAPI serves it at `/` (API stays under `/api`, served dir set via `STATIC_DIR`)
- [x] Multi-stage Dockerfile: node stage builds the frontend, python stage runs FastAPI and serves the static assets
- [x] Keep existing frontend unit + e2e tests green; add a backend test that `/` serves the built `index.html`
- [x] Add an integration check (script or test) that the served page contains the Kanban board markup

Notes: backend serves `STATIC_DIR` (env override, default `backend/static`); the Docker build copies the export there. Bumped `@playwright/test` to `^1.61.1` so its browser build matches the locally cached Chromium (the 1.58 build stalled on download); does not affect the app or Docker.

Tests / success criteria:
- `npm run test:unit` and `npm run test:e2e` pass.
- Backend test confirms `/` returns the exported HTML and static assets resolve.
- In the running container, the demo board (5 columns, sample cards, drag/drop) works at `/`.

---

## Part 4: Fake user sign-in

Goal: visiting `/` requires login with `user` / `password`; logout returns to the login screen. Session via HTTP-only cookie.

- [x] Backend: `POST /api/login` validates hardcoded creds, sets a signed HTTP-only session cookie; `POST /api/logout` clears it; `GET /api/me` reports auth state
- [x] Backend dependency that protects routes (returns 401 when unauthenticated)
- [x] Frontend: login page/form; unauthenticated users see login, authenticated users see the board; logout control
- [x] Frontend auth check on load (calls `/api/me`)
- [x] Tests: backend unit tests for login success/failure, logout, `/me`, and protected-route 401; frontend unit test for login form; e2e: login -> board visible -> logout -> login screen

Notes: session via Starlette `SessionMiddleware` (signed, HTTP-only cookie; `itsdangerous`). Auth lives in `backend/app/auth.py` (`require_user` dependency ready for the Part 6 board routes). Frontend gating in `AppShell`; client in `lib/api.ts`. Playwright now runs against the integrated stack (FastAPI serving the export + API on :8000) instead of `next dev`.

Tests / success criteria:
- Wrong credentials are rejected; correct credentials grant access.
- Reload while logged in keeps the session (cookie); logout ends it.
- All unit + e2e tests pass.

---

## Part 5: Database modeling (schema + sign-off)

Goal: define and document the SQLite-as-JSON storage approach and get user sign-off.

- [x] Define schema: `users(id, username, ...)` and `boards(user_id, data_json, updated_at)` where `data_json` is the serialized `BoardData` (columns + cards)
- [x] Document a sample board JSON document matching the frontend `BoardData` shape
- [x] Write `docs/DATABASE.md`: tables, the JSON document structure, seeding/default board behavior, and create-if-missing behavior
- [x] User signs off on `docs/DATABASE.md`

Tests / success criteria:
- `docs/DATABASE.md` exists, documents the JSON-blob-per-user model, and the user approves it before Part 6. (Approved 2026-06-28.)

---

## Part 6: Backend API (read/update board)

Goal: API to read and modify a user's board, with the DB created on first use.

- [x] DB layer: connect to SQLite, create tables if missing, seed a default board for the user on first read
- [x] `GET /api/board` returns the current user's board JSON (auth-protected)
- [x] `PUT /api/board` replaces the board JSON (auth-protected, validated against the board shape)
- [x] Pydantic models mirroring `BoardData` for validation
- [x] Backend unit tests: create-if-missing, default seed, get, update round-trip, validation rejects malformed payloads, auth required

Tests / success criteria:
- Fresh start with no DB file creates the DB and a default board.
- `pytest` covers get/update/validation/auth; all pass.

Notes: `backend/app/db.py` (sqlite3, create-if-missing, seed via `app/seed.py`), models in `app/models.py`, routes in `app/board.py`. DB at `backend/data/app.db` (override `DATABASE_PATH`; gitignored). 15 backend tests pass.

---

## Part 7: Frontend uses the backend (persistence)

Goal: the board reads from and writes to the backend, so changes persist across reloads.

- [ ] Frontend loads the board from `GET /api/board` on mount (replacing `initialData` as the source of truth)
- [ ] All mutations (move, rename column, add/edit/delete card) persist via `PUT /api/board`
- [ ] Add the card-edit UI (title + details) and persist it
- [ ] Loading and error states kept minimal
- [ ] Tests: frontend unit tests for the API client and edit flow; e2e: make changes, reload, changes persist

Tests / success criteria:
- Changes survive a page reload (served from the container).
- Card editing works and persists.
- Unit + e2e tests pass.

---

## Part 8: AI connectivity (OpenRouter smoke test)

Goal: prove the backend can call OpenRouter with the configured model.

- [ ] Backend OpenRouter client using `OPENROUTER_API_KEY` and model `openai/gpt-oss-120b:free`
- [ ] `POST /api/ai/ping` (or a test/script) sends "what is 2+2" and returns the model's answer
- [ ] Verify whether the model honors Structured Outputs (JSON schema); record findings and choose schema vs JSON-prompt fallback for Part 9
- [ ] Test: connectivity test asserting a sensible response (guarded so it can be skipped without a key in CI)

Tests / success criteria:
- The 2+2 call returns a correct answer from the model.
- Structured-output capability is confirmed/recorded.

---

## Part 9: AI over the board (structured outputs)

Goal: the AI receives the board JSON + the user's question + conversation history, and responds with Structured Outputs containing a chat reply and an optional board update.

- [ ] Define the structured response schema: `{ reply: string, board_update?: BoardData }` (or a documented delta form)
- [ ] `POST /api/chat`: takes message + history, sends board JSON + context to the model, returns the structured result; if `board_update` is present, validate and persist it
- [ ] Reuse Part 6 validation so AI updates cannot corrupt the board
- [ ] Backend tests: structured parsing, persistence of an AI update, rejection of invalid AI updates, history handling (mock the model)

Tests / success criteria:
- Given a board and a request like "add a card X to Backlog", the endpoint returns a reply and a valid persisted board update.
- Invalid AI output is rejected without corrupting stored data.
- Tests pass with the model mocked.

---

## Part 10: AI chat sidebar (UI)

Goal: a polished chat sidebar; AI-driven board updates refresh the UI automatically.

- [ ] Sidebar chat widget (color scheme, send/receive, conversation history) wired to `/api/chat`
- [ ] When the response includes a board update, refetch/refresh the board so the UI reflects it without manual reload
- [ ] Minimal loading/error states
- [ ] Tests: frontend unit tests for the chat component and refresh-on-update; e2e: ask the AI to add/move a card and assert the board updates (model mocked or stubbed at the API boundary)

Tests / success criteria:
- User can chat in the sidebar; an AI board change appears on the board automatically.
- Unit + e2e tests pass; the full app runs in the container.

---

## Definition of done (overall)

- One `docker run` (via start script) serves the full app at `/`: login, persistent Kanban with drag/drop and card editing, and a working AI chat sidebar that can modify the board.
- Backend unit tests and frontend unit + e2e tests all pass.
- DB is created on first run; no manual setup beyond the `.env` key and the start script.
