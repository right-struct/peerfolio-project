"""HTTP routes and authentication dependencies for Peerfolio."""
import os
from datetime import timedelta
from typing import Annotated

import jwt
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import FeedbackInput, LoginInput, ProjectInput, RegisterInput
from app.services import admin as admin_service, feedback as feedback_service, projects as project_service
from app.services.auth import login_user, register_user

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "").strip()
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "").strip().casefold()
if not SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY must be set in the environment.")
TOKEN_LIFETIME = timedelta(hours=2)
bearer = HTTPBearer(auto_error=False)
router = APIRouter()
Db = Annotated[Session, Depends(get_db)]


def serialize_user(user: User):
    return {"id": user.id, "name": user.name, "email": user.email,
            "is_admin": bool(ADMIN_EMAIL and user.email.casefold() == ADMIN_EMAIL)}


def current_user(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)], db: Db):
    if credentials is None:
        raise HTTPException(401, "Missing bearer token", headers={"WWW-Authenticate": "Bearer"})
    try:
        user_id = int(jwt.decode(credentials.credentials, SECRET_KEY, algorithms=["HS256"])["sub"])
    except (jwt.PyJWTError, KeyError, TypeError, ValueError):
        raise HTTPException(401, "Invalid or expired token", headers={"WWW-Authenticate": "Bearer"})
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(401, "Invalid user", headers={"WWW-Authenticate": "Bearer"})
    return user


CurrentUser = Annotated[User, Depends(current_user)]


def admin_user(user: CurrentUser) -> User:
    if not ADMIN_EMAIL or user.email.strip().casefold() != ADMIN_EMAIL:
        raise HTTPException(403, "Administrator access required")
    return user


AdminUser = Annotated[User, Depends(admin_user)]


@router.post("/api/auth/register", status_code=201)
def register(body: RegisterInput, db: Db):
    return serialize_user(register_user(db, body, ADMIN_EMAIL))


@router.post("/api/auth/login")
def login(body: LoginInput, db: Db):
    return login_user(db, body.email, body.password, SECRET_KEY, TOKEN_LIFETIME)


@router.get("/api/auth/me")
def me(user: CurrentUser):
    return serialize_user(user)


@router.get("/api/projects")
def list_projects(db: Db, search: str | None = None, category: str | None = None):
    return [project_service.serialize_project(db, p) for p in project_service.list_projects(db, search, category)]


@router.get("/api/projects/my")
def my_projects(user: CurrentUser, db: Db):
    return [project_service.serialize_project(db, p) for p in project_service.list_projects(db, owner_id=user.id)]


@router.get("/api/projects/{project_id}")
def get_project(project_id: int, db: Db):
    return project_service.serialize_project(db, project_service.get_project(db, project_id))


@router.post("/api/projects", status_code=201)
def create_project(body: ProjectInput, user: CurrentUser, db: Db):
    return project_service.serialize_project(db, project_service.create_project(db, body, user))


@router.patch("/api/projects/{project_id}")
def update_project(project_id: int, body: ProjectInput, user: CurrentUser, db: Db):
    return project_service.serialize_project(db, project_service.update_project(db, project_id, body, user))


@router.delete("/api/projects/{project_id}", status_code=204)
def delete_project(project_id: int, user: CurrentUser, db: Db):
    project_service.delete_project(db, project_id, user)
    return Response(status_code=204)


@router.get("/api/projects/{project_id}/feedback")
def list_feedback(project_id: int, db: Db):
    return [feedback_service.serialize_feedback(x) for x in feedback_service.list_feedback(db, project_id)]


@router.post("/api/projects/{project_id}/feedback", status_code=201)
def create_feedback(project_id: int, body: FeedbackInput, user: CurrentUser, db: Db):
    item = feedback_service.create_feedback(db, project_id, body.content, user)
    return feedback_service.serialize_feedback(item)


@router.patch("/api/feedback/{feedback_id}")
def update_feedback(feedback_id: int, body: FeedbackInput, user: CurrentUser, db: Db):
    return feedback_service.serialize_feedback(feedback_service.update_feedback(db, feedback_id, body.content, user))


@router.delete("/api/feedback/{feedback_id}", status_code=204)
def delete_feedback(feedback_id: int, user: CurrentUser, db: Db):
    feedback_service.delete_feedback(db, feedback_id, user)
    return Response(status_code=204)


@router.patch("/api/feedback/{feedback_id}/addressed")
def mark_addressed(feedback_id: int, user: CurrentUser, db: Db):
    return feedback_service.serialize_feedback(feedback_service.address_feedback(db, feedback_id, user))


@router.get("/api/admin/stats")
def admin_stats(user: AdminUser, db: Db):
    return admin_service.stats(db)


@router.get("/api/admin/users")
def admin_users(user: AdminUser, db: Db, search: str | None = None):
    return admin_service.users(db, search)


@router.get("/api/admin/users/{user_id}/projects")
def admin_user_projects(user_id: int, user: AdminUser, db: Db):
    return admin_service.user_projects(db, user_id)


@router.get("/api/admin/projects")
def admin_projects(user: AdminUser, db: Db, search: str | None = None, category: str | None = None):
    return admin_service.projects(db, search, category)


@router.delete("/api/admin/projects/{project_id}", status_code=204)
def admin_delete_project(project_id: int, user: AdminUser, db: Db):
    admin_service.remove_project(db, project_id)
    return Response(status_code=204)


@router.get("/api/admin/feedback")
def admin_feedback(user: AdminUser, db: Db):
    return admin_service.feedback_items(db)


@router.delete("/api/admin/feedback/{feedback_id}", status_code=204)
def admin_delete_feedback(feedback_id: int, user: AdminUser, db: Db):
    admin_service.remove_feedback(db, feedback_id)
    return Response(status_code=204)
