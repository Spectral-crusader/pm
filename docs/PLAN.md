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

## Part 5: Database modeling (JSON blob)

Design and document the SQLite schema, then get sign-off.

- [ ] Define schema: `users(id, username, password_hash)` and
  `boards(id, user_id, data JSON, updated_at)` - one board per user for the MVP
- [ ] Document the approach and the `BoardData` JSON shape in `docs/DATABASE.md`
- [ ] Note DB file location and that it is created on first run if absent
- [ ] User reviews and approves `docs/DATABASE.md`

Success criteria: `docs/DATABASE.md` exists and is approved before backend persistence work.

---

## Part 6: Backend board API

Read and write a user's board, creating the DB if needed.

- [ ] On startup, create the SQLite DB and tables if they do not exist; seed default board
- [ ] `GET /api/board` returns the signed-in user's board JSON
- [ ] `PUT /api/board` replaces the board JSON (validated against the `BoardData` shape)
- [ ] All board routes require a valid session

Tests (backend, thorough):
- [ ] DB auto-created on first run
- [ ] GET returns the seeded board for a fresh user
- [ ] PUT persists and a subsequent GET returns the updated board
- [ ] Invalid board payloads are rejected (422/400)
- [ ] Board routes require auth (401 without session)

Success criteria: board state round-trips through SQLite and survives a container restart.

---

## Part 7: Wire frontend to backend

Make the board actually persistent.

- [ ] On load, fetch the board from `GET /api/board` instead of `initialData`
- [ ] Persist mutations (move, rename, add, delete) via `PUT /api/board`
- [ ] Loading and error states while fetching/saving
- [ ] Remove reliance on in-memory `initialData` for the live app

Tests (thorough):
- [ ] Frontend tests with a mocked API for load/save flows
- [ ] Playwright end-to-end against the real backend: change board, reload, changes persist
- [ ] Backend integration tests remain green

Success criteria: edits made in the UI persist across reloads and container restarts.

---

## Part 8: AI connectivity

Prove the OpenRouter call works.

- [ ] Backend OpenRouter client reads `OPENROUTER_API_KEY`, uses `openai/gpt-oss-120b`
- [ ] Temporary `POST /api/ai/ping` (or a script) that asks "what is 2+2"
- [ ] Confirm a sensible response comes back

Tests:
- [ ] Connectivity check returns a non-empty answer containing "4"
- [ ] Missing/invalid key produces a clear error, not a crash

Success criteria: a live "2+2" call through OpenRouter returns a correct answer.

---

## Part 9: AI over the board (structured outputs)

Extend the AI call to reason over the board and optionally update it.

- [ ] `POST /api/chat` takes the user message + conversation history; backend attaches the
  current board JSON as context
- [ ] Use Structured Outputs: response = `{ reply: string, board_update?: BoardData }`
  (or a card-operation list) - card create/edit/move only, never column renames
- [ ] Validate any `board_update` against the `BoardData` shape before persisting
- [ ] Persist accepted updates via the Part 6 board layer

Tests (thorough):
- [ ] "Add a card X to Backlog" yields a valid `board_update` adding that card
- [ ] "Move card Y to Done" yields a valid move
- [ ] A plain question yields a reply with no `board_update`
- [ ] Malformed/invalid AI updates are rejected without corrupting the board
- [ ] Attempts to rename columns are ignored/blocked

Success criteria: the AI reliably returns structured replies and valid, persisted board
updates limited to card create/edit/move.

---

## Part 10: AI chat sidebar

Add the chat UI and auto-refresh on AI edits.

- [ ] Sidebar chat widget (brand color scheme) with message history and input
- [ ] Send message to `/api/chat`, render the reply
- [ ] When the response includes a board update, refresh the board UI automatically
- [ ] Loading/typing and error states

Tests:
- [ ] Component tests: send message, render reply, disabled state while pending
- [ ] Playwright: ask the AI to add/move a card and see the board update without reload

Success criteria: a user can chat in the sidebar and watch the AI create/edit/move cards
on the live board automatically.

---

## Definition of done (MVP)

Running `scripts/start` boots one Docker container. Visiting `/` requires login; after
signing in the user sees a persistent Kanban board (drag/drop, rename columns, edit cards)
and an AI sidebar that can create/edit/move cards, with the board refreshing automatically.
Unit, integration, and e2e tests pass.
