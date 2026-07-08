# Backend

Python FastAPI app, managed by `uv`. Serves the app's JSON API under `/api/*` and the
static frontend at `/`. Packaged into the single Docker image (see root `Dockerfile`).

## Layout

- `pyproject.toml` / `uv.lock` - project metadata and pinned deps (managed by uv)
- `app/main.py` - FastAPI app: health, auth routes, `SessionMiddleware`, and a
  `StaticFiles` mount serving `static/`
- `app/auth.py` - hardcoded MVP credentials, session secret, and the `require_auth`
  dependency (raises 401 when there is no session user)
- `static/` - the built Next.js export served at `/` (gitignored; produced by the Docker
  frontend build stage, or `npm run build` copied in for local runs)
- `tests/` - pytest suite using FastAPI `TestClient`

## Endpoints

- `GET /api/health` -> `{"status": "ok"}`
- `POST /api/login` `{username, password}` -> sets session cookie, or 401
- `POST /api/logout` -> clears session
- `GET /api/me` -> `{user}` when authed, else 401 (protected via `require_auth`)
- `GET /` -> serves the built `static/index.html`

Later parts add board CRUD (`/api/board`) and AI chat (`/api/chat`), both behind
`require_auth`.

Auth uses a signed session cookie (`SessionMiddleware`). Secret from `SESSION_SECRET`
(defaults to a dev value). API routes are declared before the `/` static mount so they win.

## Commands

```bash
uv sync                    # install deps (add --no-dev for runtime only)
uv run uvicorn app.main:app --reload   # dev server on :8000
uv run pytest -q           # tests
```

Run inside Docker via the root `scripts/start.sh` (or `start.ps1`).
