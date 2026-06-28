import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.auth import router as auth_router
from app.board import router as board_router

# Directory served at /. Prefer the built Next.js export when present (local
# dev/tests), otherwise the placeholder/static dir. In Docker the export is
# copied into backend/static. Overridable via STATIC_DIR.
EXPORT_DIR = Path(__file__).parent.parent.parent / "frontend" / "out"
FALLBACK_DIR = Path(__file__).parent.parent / "static"
STATIC_DIR = Path(
    os.environ.get("STATIC_DIR", EXPORT_DIR if EXPORT_DIR.exists() else FALLBACK_DIR)
)

SESSION_SECRET = os.environ.get("SESSION_SECRET", "dev-insecure-secret")

app = FastAPI(title="Kanban PM MVP")
app.add_middleware(SessionMiddleware, secret_key=SESSION_SECRET, same_site="lax")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(auth_router)
app.include_router(board_router)

# Serve the static frontend at /. Registered after the API routes so /api/* wins.
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
