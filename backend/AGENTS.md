# Backend

Python FastAPI app, managed by `uv`. Serves the app's JSON API under `/api/*` and the
static frontend at `/`. Packaged into the single Docker image (see root `Dockerfile`).

## Layout

- `pyproject.toml` / `uv.lock` - project metadata and pinned deps (managed by uv)
- `app/main.py` - FastAPI app: health, auth routes, `SessionMiddleware`, and a
  `StaticFiles` mount serving `static/`
- `app/auth.py` - hardcoded MVP credentials, session secret, and the `require_auth`
  dependency (raises 401 when there is no session user)
- `app/db.py` - SQLite access: `init_db`, `get_or_create_user`, `get_or_create_board`,
  `save_board`. Path from `DATABASE_PATH` (default `data/pm.db`); tables created if absent
- `app/board.py` - `SEED_BOARD` (mirrors frontend `initialData`) and `apply_operations`,
  which applies AI card create/edit/move ops to a board (skips invalid ops; never touches
  columns)
- `app/schemas.py` - Pydantic models: `BoardData`/`Column`/`Card`, plus the AI chat models
  `Operation`, `ChatResponse`, `ChatMessage`, `ChatRequest`
- `app/ai.py` - OpenRouter client (`openai` SDK, model `openai/gpt-oss-120b`); `chat()`
  returns a structured `ChatResponse` via strict json_schema; `AIError`. Reads
  `OPENROUTER_API_KEY` (from `.env`, loaded by compose).
  gpt-oss is a reasoning model, so the call sets `max_tokens=2000` and low reasoning
  effort (otherwise reasoning tokens exhaust the budget and content comes back empty), and
  `provider.require_parameters` so only providers that honor the schema are used. It still
  occasionally returns prose instead of JSON, so `chat()` retries a few times and raises a
  clear `AIError` if none parse.
- `static/` - the built Next.js export served at `/` (gitignored; produced by the Docker
  frontend build stage, or `npm run build` copied in for local runs)
- `tests/` - pytest suite using FastAPI `TestClient`

## Endpoints

- `GET /api/health` -> `{"status": "ok"}`
- `POST /api/login` `{username, password}` -> sets session cookie, or 401
- `POST /api/logout` -> clears session
- `GET /api/me` -> `{user}` when authed, else 401 (protected via `require_auth`)
- `GET /api/board` -> the session user's board JSON (seeded on first access)
- `PUT /api/board` -> replaces the board (validated `BoardData`); returns the saved board
- `POST /api/chat` `{message, history}` -> `{reply, board_updated, board}`. Sends the board
  + history to the AI, applies any returned card ops, persists if changed (502 on AI error)
- `GET /` -> serves the built `static/index.html`

Board and AI routes require auth.

Auth uses a signed session cookie (`SessionMiddleware`). Secret from `SESSION_SECRET`
(defaults to a dev value). Persistence: SQLite via `app/db.py`; the DB is created on first
run. API routes are declared before the `/` static mount so they win. The DB is initialized
in the app lifespan; tests set `DATABASE_PATH` to a temp file and call `init_db` directly.

## Commands

```bash
uv sync                    # install deps (add --no-dev for runtime only)
uv run uvicorn app.main:app --reload   # dev server on :8000
uv run pytest -q           # tests
```

Run inside Docker via the root `scripts/start.sh` (or `start.ps1`).
