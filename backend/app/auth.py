import os

from fastapi import HTTPException, Request

# Hardcoded MVP credentials. The users table (later parts) will replace this.
USERNAME = "user"
PASSWORD = "password"

SESSION_SECRET = os.environ.get("SESSION_SECRET", "dev-secret-change-me")


def check_credentials(username: str, password: str) -> bool:
    return username == USERNAME and password == PASSWORD


def require_auth(request: Request) -> str:
    user = request.session.get("user")
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user
