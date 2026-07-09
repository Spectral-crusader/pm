# Database design

SQLite, storing each user's board as a single JSON blob. This matches the MVP need (one
board per user, whole-board reads and writes) while keeping a users table so multi-user is
possible later without a migration.

## Engine and location

- SQLite, one file. Created automatically on first run if it does not exist.
- Path from `DATABASE_PATH`, default `data/pm.db` (relative to `backend/`).
- In Docker the `data/` directory is a mounted named volume, so the DB survives container
  restarts and rebuilds. Locally it is a plain file, gitignored.

## Schema

```sql
CREATE TABLE users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);

CREATE TABLE boards (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL UNIQUE REFERENCES users(id),
    data       TEXT NOT NULL,          -- BoardData as JSON (see below)
    updated_at TEXT NOT NULL           -- ISO-8601 UTC timestamp
);
```

- `boards.user_id` is `UNIQUE`: one board per user for the MVP. Dropping that constraint
  later allows multiple boards per user.
- `data` holds the entire board as JSON. The app reads and writes the whole blob; it never
  queries inside it. This is why columns/cards are not their own tables.

## Board JSON shape (`boards.data`)

This is exactly the frontend `BoardData` type (`frontend/src/lib/kanban.ts`), so the same
JSON flows browser <-> API <-> DB with no translation.

```json
{
  "columns": [
    { "id": "col-backlog", "title": "Backlog", "cardIds": ["card-1", "card-2"] }
  ],
  "cards": {
    "card-1": { "id": "card-1", "title": "Align roadmap themes", "details": "..." }
  }
}
```

- `columns`: ordered list; each has `id`, `title`, and `cardIds` (card order within the
  column).
- `cards`: id -> `{ id, title, details }` lookup.

## Users and the MVP login

Auth stays hardcoded to `user` / `password` (Part 4); it does not read the DB. The DB uses
the username only as the key to a board:

- On first authenticated board request, get-or-create the `users` row for the session
  username, then get-or-create that user's `boards` row seeded from the demo board
  (`initialData`).
- `password_hash` exists for the future; for the seeded MVP user it holds a hash of the
  hardcoded password (unused by login today).

## Out of scope for the MVP

- No column/card tables, no per-card queries, no board history/versioning.
- No migrations framework; the two tables are created on startup if absent.
