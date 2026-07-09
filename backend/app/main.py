from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.middleware.sessions import SessionMiddleware

from app import ai, board as board_ops, db
from app.auth import SESSION_SECRET, check_credentials, require_auth
from app.schemas import BoardData, ChatRequest

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="PM MVP", lifespan=lifespan)
app.add_middleware(SessionMiddleware, secret_key=SESSION_SECRET, same_site="lax")


class Credentials(BaseModel):
    username: str
    password: str


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/login")
def login(credentials: Credentials, request: Request):
    if not check_credentials(credentials.username, credentials.password):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    request.session["user"] = credentials.username
    return {"user": credentials.username}


@app.post("/api/logout")
def logout(request: Request):
    request.session.clear()
    return {"ok": True}


@app.get("/api/me")
def me(user: str = Depends(require_auth)):
    return {"user": user}


@app.get("/api/board")
def get_board(user: str = Depends(require_auth)) -> BoardData:
    user_id = db.get_or_create_user(user)
    return db.get_or_create_board(user_id)


@app.put("/api/board")
def put_board(board: BoardData, user: str = Depends(require_auth)) -> BoardData:
    user_id = db.get_or_create_user(user)
    db.save_board(user_id, board.model_dump())
    return board


@app.post("/api/chat")
def chat(request: ChatRequest, user: str = Depends(require_auth)):
    user_id = db.get_or_create_user(user)
    board = db.get_or_create_board(user_id)
    try:
        result = ai.chat(
            board, [message.model_dump() for message in request.history], request.message
        )
    except ai.AIError as exc:
        raise HTTPException(status_code=502, detail=str(exc))

    next_board, changed = board_ops.apply_operations(board, result.operations)
    if changed:
        # Validate the AI-driven result before persisting so a bad update is rejected.
        board = BoardData.model_validate(next_board).model_dump()
        db.save_board(user_id, board)

    return {"reply": result.reply, "board_updated": changed, "board": board}


app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
