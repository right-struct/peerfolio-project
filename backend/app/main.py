"""FastAPI application factory and router wiring."""

import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.database import get_db
from app.routers.api import ADMIN_EMAIL, SECRET_KEY, AdminUser, CurrentUser, router

logger = logging.getLogger(__name__)
app = FastAPI(title="Peerfolio API", version="1.0")
app.include_router(router)


def admin_user(user):
    from fastapi import HTTPException
    if not ADMIN_EMAIL or user.email.strip().casefold() != ADMIN_EMAIL:
        raise HTTPException(403, "Administrator access required")
    return user


@app.exception_handler(Exception)
async def internal_error_handler(request: Request, exc: Exception):
    logger.exception("Unhandled API error", exc_info=exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
