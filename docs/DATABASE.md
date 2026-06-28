# Database

SQLite, created automatically on first use if the file does not exist. The
board is stored as a single JSON document per user (decision from the project
plan): simplest possible model for a single-board-per-user MVP, and the JSON
matches the frontend `BoardData` shape exactly, so no translation layer is
needed.

## Location

- SQLite file at `backend/data/app.db` (override with the `DATABASE_PATH` env
  var). The `data/` directory and the DB are created on first run.

## Schema

Two tables. `users` exists so multiple users are supported later; for the MVP
there is exactly one (`user`). Each user has at most one board.

```sql
CREATE TABLE users (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    username   TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE boards (
    user_id    INTEGER PRIMARY KEY REFERENCES users(id),
    data       TEXT NOT NULL,                 -- JSON: the full BoardData document
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
```

- `boards.user_id` is both primary key and foreign key, enforcing one board per
  user.
- `boards.data` holds the serialized board (see below). The whole document is
  read and rewritten as a unit; no per-card/column rows.

## Board JSON document

The `data` column stores exactly the shape the frontend already uses
(`frontend/src/lib/kanban.ts`): an ordered list of columns referencing cards by
id, plus a card lookup. Card order within a column is the order of `cardIds`.

```json
{
  "columns": [
    { "id": "col-backlog", "title": "Backlog", "cardIds": ["card-1", "card-2"] },
    { "id": "col-discovery", "title": "Discovery", "cardIds": ["card-3"] },
    { "id": "col-progress", "title": "In Progress", "cardIds": ["card-4"] },
    { "id": "col-review", "title": "Review", "cardIds": [] },
    { "id": "col-done", "title": "Done", "cardIds": ["card-5"] }
  ],
  "cards": {
    "card-1": { "id": "card-1", "title": "Align roadmap themes", "details": "..." },
    "card-2": { "id": "card-2", "title": "Gather customer signals", "details": "..." },
    "card-3": { "id": "card-3", "title": "Prototype analytics view", "details": "..." },
    "card-4": { "id": "card-4", "title": "Refine status language", "details": "..." },
    "card-5": { "id": "card-5", "title": "Ship marketing page", "details": "..." }
  }
}
```

Types (mirrored by Pydantic models on the backend in Part 6):

- `Card`: `{ id: string, title: string, details: string }`
- `Column`: `{ id: string, title: string, cardIds: string[] }`
- `BoardData`: `{ columns: Column[], cards: { [id]: Card } }`

## Create-if-missing and seeding

- On startup / first query, the DB file and tables are created if absent.
- The MVP user (`user`) is inserted if missing.
- On the first board read for a user with no board row, a default board is
  seeded (the five fixed columns with sample cards, matching the current demo)
  and returned.

## Access pattern (Part 6)

- `GET /api/board` -> read `boards.data` for the current user (seed default if
  none), return the JSON.
- `PUT /api/board` -> validate the incoming JSON against `BoardData`, overwrite
  `boards.data`, bump `updated_at`.

Validation happens at the API layer (Pydantic), so malformed payloads -
including AI-generated ones in Parts 9-10 - are rejected before they touch the
database.

## Why not normalized tables

A relational schema (boards / columns / cards with foreign keys and ordering
columns) is the textbook approach but adds tables, migrations, join queries, and
ordering bookkeeping for zero MVP benefit: there is one board per user, it is
always read and written whole, and the frontend already speaks this JSON shape.
If multi-board or cross-board querying is needed later, this can migrate to
normalized tables without changing the API contract.
