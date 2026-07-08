from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.middleware.sessions import SessionMiddleware

from app.auth import SESSION_SECRET, check_credentials, require_auth

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(title="PM MVP")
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


app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
