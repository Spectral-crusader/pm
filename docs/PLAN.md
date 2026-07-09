# Project Management MVP - Plan

A local, Docker-packaged PM app: a FastAPI backend serves a statically-built Next.js
Kanban UI, persists boards to SQLite, gates access behind a hardcoded login, and exposes
an OpenRouter-powered AI chat sidebar that can create / edit / move cards.

## Key decisions (confirmed)

- Persistence: store each user's whole board as a single JSON blob in SQLite (no relational
  columns/cards tables). Schema still keyed by user so multi-user is possible later.
- Frontend: full static export (`output: 'export'`, no SSR). All dynamic behavior (auth,
  board CRUD, AI) goes through FastAPI routes. FastAPI serves the exported static site at `/`.
- Auth: FastAPI sets a server-side session cookie on login. Credentials hardcoded to
  `user` / `password` for the MVP; users table exists for the future.
- AI scope: the AI may create / edit / move cards only. It may NOT rename columns.
- Model: OpenRouter, `openai/gpt-oss-120b`. Key in `.env` (`OPENROUTER_API_KEY`).
- Board contract: the frontend `BoardData` shape (`{ columns, cards }` from
  `frontend/src/lib/kanban.ts`) is the JSON stored and exchanged with the backend.

## Conventions

- Python backend uses `uv`. Tests with `pytest`. Frontend tests with Vitest + Playwright.
- No emojis anywhere. Keep README minimal.
- Each part below ends only when its checklist is done and its success criteria pass.

---

## Part 1: Plan (this document) - DONE pending approval

- [x] Confirm open decisions with the user (persistence, static export, auth, AI scope)
- [x] Enrich this plan with per-part checklists, tests, and success criteria
- [x] Write `frontend/AGENTS.md` describing the existing frontend code
- [ ] User reviews and approves this plan

Success criteria: user signs off on the plan before any build work starts.

---

## Part 2: Scaffolding (Docker + FastAPI + scripts) - DONE

Stand up the backend and container so a "hello world" page and an API call work locally.

- [x] Create `backend/` FastAPI app managed by `uv` (`pyproject.toml`, `uv.lock`)
- [x] `GET /api/health` returns `{"status": "ok"}`
- [x] Serve a placeholder static `index.html` at `/` from a `static/` directory
- [x] `Dockerfile` builds a single image (Python + uv) that runs the FastAPI app
- [x] `docker-compose.yml` maps port 8000 and loads `.env`
- [x] `scripts/start.sh` / `stop.sh` (Linux/Mac) and `start.ps1` / `stop.ps1` (Windows)
- [x] Update `backend/AGENTS.md` and `scripts/AGENTS.md`

Tests:
- [x] `pytest` backend test hitting `/api/health` and `/` via FastAPI `TestClient` (2 passed)
- [x] Manual: container built; `curl /` returns the placeholder, `/api/health` returns ok;
  `scripts/stop` tears it down cleanly

Success criteria met: `scripts/start` boots the container; `/` serves hello-world HTML and
`/api/health` returns 200 JSON. `scripts/stop` tears it down cleanly.

---

## Part 3: Serve the real frontend - DONE

Statically build the existing Kanban demo and serve it from FastAPI.

- [x] Set Next.js to static export (`output: 'export'`); demo builds to `frontend/out`
- [x] Backend serves the exported assets at `/` from `backend/static` (StaticFiles html mode)
- [x] Multi-stage Dockerfile: node stage builds the export, copied into the image `static/`
- [x] Built static assets gitignored; `backend/static/.gitkeep` keeps the dir
- [x] Verify the demo Kanban renders at `/` (title, `_next` assets 200, e2e drag)

Tests:
- [x] Frontend unit/component tests pass (`npm run test:unit`) - 6 passed
- [x] Playwright e2e against the served build (container on :8000) - 3 passed
  (`npm run test:e2e:served`); board loads, card added, card dragged between columns
- [x] Backend test: `/` returns the built Kanban `index.html` (asserts "Kanban Studio")

Success criteria met: `/` in the container shows the working demo Kanban (still in-memory);
unit, backend, and e2e tests green.

---

## Part 4: Fake sign in - DONE

Gate the board behind a login with hardcoded credentials.

- [x] `POST /api/login` validates `user`/`password`, sets a signed session cookie
  (Starlette `SessionMiddleware`)
- [x] `POST /api/logout` clears the session
- [x] `GET /api/me` is the protected route: 200 `{user}` when authed, 401 otherwise
- [x] Frontend `App` auth gate: login screen at `/`, board when authed, `Log out` control
- [x] Unauthenticated protected calls return 401 (`require_auth` dependency, reused later
  by board/AI routes)

Tests:
- [x] Backend: valid login sets cookie + grants `/api/me`; invalid login 401; `/api/me`
  401 without cookie; logout clears session (6 passed)
- [x] Frontend component test for `LoginForm` (calls onSuccess on valid, error on bad creds)
- [x] Playwright: login screen shown first; bad creds rejected; sign in -> board -> log out
  -> back to login (6 passed against the container)

Success criteria met: first hit to `/` requires `user`/`password`; wrong creds are rejected;
logout returns to the login screen.

Note: e2e now runs against the full stack (backend serving the export). The Next dev server
alone has no backend, so `playwright.config.ts` targets the running app on :8000; start the
container before `npm run test:e2e`.

---

## Part 5: Database modeling (JSON blob) - DONE (approved)

Design and document the SQLite schema, then get sign-off.

- [x] Define schema: `users(id, username, password_hash)` and
  `boards(id, user_id, data JSON, updated_at)` - one board per user (`user_id` UNIQUE)
- [x] Document the approach and the `BoardData` JSON shape in `docs/DATABASE.md`
- [x] Note DB file location (`DATABASE_PATH`, default `data/pm.db`; Docker named volume) and
  that it is created on first run if absent
- [x] User reviewed and approved `docs/DATABASE.md`

Success criteria met: `docs/DATABASE.md` exists and is approved.

---

## Part 6: Backend board API - DONE

Read and write a user's board, creating the DB if needed.

- [x] On startup (lifespan), create the SQLite DB and tables if absent; board seeded per
  user on first access from `SEED_BOARD` (mirrors frontend `initialData`)
- [x] `GET /api/board` returns the signed-in user's board JSON
- [x] `PUT /api/board` replaces the board JSON (validated against the `BoardData` schema)
- [x] All board routes require a valid session (`require_auth`)
- [x] Docker named volume `pmdata:/app/data` + `DATABASE_PATH` for persistence

Tests (backend, thorough):
- [x] DB auto-created on first use
- [x] GET returns the seeded board (5 columns, card-1) for a fresh user
- [x] PUT persists and a subsequent GET returns the updated board
- [x] Invalid board payloads are rejected (422)
- [x] Board routes require auth (401 without session)
- 11 backend tests passed; container verified: seeded GET, PUT round-trip, 422 on invalid,
  and data survived a full `down`/`up` (volume persistence)

Success criteria met: board state round-trips through SQLite and survives container
recreation.

---

## Part 7: Wire frontend to backend - DONE

Make the board actually persistent.

- [x] On load, `KanbanBoard` fetches from `GET /api/board` (no longer seeds from `initialData`)
- [x] Persist mutations (move, rename, add, delete) via `PUT /api/board` (optimistic)
- [x] Loading state ("Loading board") and load/save error states (inline save-error banner)
- [x] Live app no longer relies on in-memory `initialData` (kept only as backend seed + tests)

Tests (thorough):
- [x] Frontend tests with a mocked API for load/save (getBoard/saveBoard) - 8 passed
- [x] Playwright against the real backend: add a card, reload, card persists - 7 passed
  (added `resetBoard` helper so runs are deterministic against the persistent DB)
- [x] Backend tests remain green - 11 passed

Success criteria met: edits made in the UI persist across reloads (and container restarts,
via the Part 6 volume).

---

## Part 8: AI connectivity - DONE

Prove the OpenRouter call works.

- [x] `app/ai.py` OpenRouter client via the `openai` SDK (base_url OpenRouter), reads
  `OPENROUTER_API_KEY`, uses `openai/gpt-oss-120b`
- [x] Temporary `POST /api/ai/ping` (auth-gated) that asks "what is 2+2" (removed/replaced
  by `/api/chat` in Part 9)
- [x] Confirmed a sensible response

Tests:
- [x] Connectivity: mocked ping returns answer containing "4"; live container call returned
  `{"answer":"4"}`
- [x] Missing key -> `AIError` -> endpoint 502 with a clear detail, not a crash
- 15 backend tests passed

Success criteria met: a live "2+2" call through OpenRouter returned "4".

---

## Part 9: AI over the board (structured outputs) - DONE

Extend the AI call to reason over the board and optionally update it.

- [x] `POST /api/chat` takes the user message + conversation history; backend attaches the
  current board JSON as context
- [x] Structured Outputs (json_schema, strict): response = `{ reply, operations[] }` where
  each op is create/edit/move only. Using an operation list makes column rename/add
  structurally impossible
- [x] `apply_operations` applies ops to the board; result validated against `BoardData`
  before persisting; invalid ops are skipped
- [x] Persist accepted updates via the Part 6 board layer; response returns the (updated)
  board and `board_updated` for the UI to refresh

Tests (thorough):
- [x] "Add a card to Backlog" -> valid op adds and persists the card
- [x] "Move card-1 to Done" -> valid move
- [x] A plain question -> reply with `board_updated: false`
- [x] Invalid ops (unknown card/column) skipped, board not corrupted
- [x] Columns cannot be renamed (no such op)
- [x] AI error (missing key) -> 502, no crash
- 18 backend tests passed. Live container calls confirmed: add card, move card, and a
  plain question - all behaved correctly with real `gpt-oss-120b` structured output

Success criteria met: the AI reliably returns structured replies and valid, persisted board
updates limited to card create/edit/move.

---

## Part 10: AI chat sidebar - DONE

Add the chat UI and auto-refresh on AI edits.

- [x] `ChatSidebar` widget (brand colors) with message history and input, in `KanbanBoard`
- [x] Send message to `/api/chat` via `sendChat`, render the reply
- [x] On `board_updated`, `onBoardChange` refreshes `KanbanBoard` state automatically
- [x] Loading ("Thinking...", disabled input) and error states

Tests:
- [x] Component tests: user/assistant messages render, disabled while pending, board
  refresh callback, error state - 12 unit tests passed
- [x] Playwright: ask the AI to add a card and see the board update without reload - live
  test passed; full e2e suite 8 passed
- Note: e2e runs serially (`workers: 1`) since the MVP shares one user/board. The drag test
  grabs cards near their top so tall (wrapped) cards stay within the viewport.

Success criteria met: a user can chat in the sidebar and watch the AI create/edit/move
cards on the live board automatically.

---

## Status: all parts complete

The MVP is functionally complete: Dockerized FastAPI + static Next.js, login, persistent
per-user Kanban (SQLite JSON blob), and an AI sidebar that creates/edits/moves cards with
automatic board refresh. Run with `scripts/start.sh`; open http://localhost:8000.

---

## Definition of done (MVP)

Running `scripts/start` boots one Docker container. Visiting `/` requires login; after
signing in the user sees a persistent Kanban board (drag/drop, rename columns, edit cards)
and an AI sidebar that can create/edit/move cards, with the board refreshing automatically.
Unit, integration, and e2e tests pass.
