# Project Management MVP

A single-board Kanban app with an AI assistant. FastAPI serves a static Next.js frontend,
persists boards to SQLite, and talks to an LLM via OpenRouter. Runs in one Docker container.

## Requirements

- Docker and Docker Compose
- An OpenRouter API key in `.env` at the project root:

  ```
  OPENROUTER_API_KEY=sk-or-...
  ```

## Run

```bash
./scripts/start.sh      # Linux/Mac  (Windows: scripts\start.ps1)
```

Open http://localhost:8000 and sign in with `user` / `password`.

```bash
./scripts/stop.sh       # Windows: scripts\stop.ps1
```

## Features

- Sign in / out (hardcoded credentials for the MVP)
- Kanban board: rename columns, drag cards between columns, add/edit/remove cards
- Board persists per user in SQLite (survives restarts)
- AI sidebar: ask it to create, edit, or move cards; the board refreshes automatically

## Tech

- Frontend: Next.js (static export), served at `/`
- Backend: FastAPI (`uv`), SQLite, session-cookie auth
- AI: OpenRouter, model `openai/gpt-oss-120b`

## Development

See `AGENTS.md`, `frontend/AGENTS.md`, and `backend/AGENTS.md` for structure, and
`docs/PLAN.md` / `docs/DATABASE.md` for design notes.

```bash
cd backend && uv run pytest        # backend tests
cd frontend && npm run test:unit   # frontend unit tests
cd frontend && npm run test:e2e    # e2e (needs the app running on :8000)
```
