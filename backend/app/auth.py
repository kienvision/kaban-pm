import os

from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel

# Hardcoded MVP credentials (overridable via env). The DB supports multiple
# users later; for now there is exactly one.
USERNAME = os.environ.get("APP_USERNAME", "user")
PASSWORD = os.environ.get("APP_PASSWORD", "password")

router = APIRouter(prefix="/api")


class Credentials(BaseModel):
    username: str
    password: str


@router.post("/login")
def login(creds: Credentials, request: Request) -> dict[str, str]:
    if creds.username != USERNAME or creds.password != PASSWORD:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
        )
    request.session["user"] = creds.username
    return {"user": creds.username}


@router.post("/logout")
def logout(request: Request) -> dict[str, bool]:
    request.session.clear()
    return {"ok": True}


@router.get("/me")
def me(request: Request) -> dict[str, str | None]:
    return {"user": request.session.get("user")}


def require_user(request: Request) -> str:
    """Dependency that gates protected routes; raises 401 when unauthenticated."""
    user = request.session.get("user")
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )
    return user
