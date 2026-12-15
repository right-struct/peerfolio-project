"""Peerfolio API: authentication, projects, and feedback."""

import os
from pathlib import Path
from datetime import datetime, timedelta, timezone
from typing import Annotated
from urllib.parse import urlsplit

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.staticfiles import StaticFiles
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, EmailStr, Field, field_validator
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Feedback, Project, ProjectCategory, User

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "").strip()
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "").strip().casefold()
if not SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY must be set in the environment.")
TOKEN_LIFETIME = timedelta(hours=2)
hasher = PasswordHasher()
bearer = HTTPBearer(auto_error=False)
app = FastAPI(title="Peerfolio API", version="1.0")
Db = Annotated[Session, Depends(get_db)]


class RegisterInput(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=6, max_length=256)

    @field_validator("name")
    @classmethod
    def trim_name(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Name cannot be blank")
        return value


class LoginInput(BaseModel):
    email: EmailStr
    password: str


class ProjectInput(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1, max_length=2000)
    project_url: str = Field(min_length=1, max_length=2048)
    category: ProjectCategory

    @field_validator("title", "description")
    @classmethod
    def trim_and_validate_text(cls, value, info):
        value = value.strip()
        minimum = 3 if info.field_name == "title" else 10
        if len(value) < minimum:
            raise ValueError(f"Must contain at least {minimum} characters")
        return value

    @field_validator("project_url")
    @classmethod
    def validate_url(cls, value):
        value = value.strip()
        parts = urlsplit(value)
        if parts.scheme not in {"http", "https"} or not parts.netloc:
            raise ValueError("URL must be a valid HTTP(S) URL")
        return value


class FeedbackInput(BaseModel):
    content: str = Field(min_length=1, max_length=1000)

    @field_validator("content")
    @classmethod
    def trim_content(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Feedback cannot be blank")
        return value


def serialize_user(user: User):
    return {"id": user.id, "name": user.name, "email": user.email}


def serialize_project(db: Session, project: Project):
    count = db.scalar(select(func.count()).select_from(Feedback).where(Feedback.project_id == project.id))
    return {"id": project.id, "owner_id": project.owner_id, "author_name": project.owner.name,
            "title": project.title, "description": project.description, "project_url": project.project_url,
            "category": project.category, "feedback_count": count,
            "created_at": project.created_at, "updated_at": project.updated_at}


def serialize_feedback(item: Feedback):
    return {"id": item.id, "project_id": item.project_id, "author_id": item.author_id,
            "author_name": item.author.name, "content": item.content, "is_addressed": item.is_addressed,
            "created_at": item.created_at, "updated_at": item.updated_at}


def current_user(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)], db: Db):
    if credentials is None:
        raise HTTPException(401, "Missing bearer token", headers={"WWW-Authenticate": "Bearer"})
    try:
        claims = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=["HS256"])
        user_id = int(claims["sub"])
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


def project_or_404(db: Session, project_id: int):
    project = db.get(Project, project_id)
    if project is None:
        raise HTTPException(404, "Project not found")
    return project


@app.post("/api/auth/register", status_code=201)
def register(body: RegisterInput, db: Db):
    email = str(body.email).strip().lower()
    if ADMIN_EMAIL and email.casefold() == ADMIN_EMAIL:
        raise HTTPException(409, "Email is reserved")
    user = User(name=body.name, email=email, password_hash=hasher.hash(body.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Email already exists")
    db.refresh(user)
    return serialize_user(user)


@app.post("/api/auth/login")
def login(body: LoginInput, db: Db):
    user = db.scalar(select(User).where(func.lower(User.email) == str(body.email).strip().lower()))
    try:
        verified = user is not None and hasher.verify(user.password_hash, body.password)
    except (VerifyMismatchError, ValueError):
        verified = False
    if not verified:
        raise HTTPException(401, "Email or password incorrect")
    token = jwt.encode({"sub": str(user.id), "exp": datetime.now(timezone.utc) + TOKEN_LIFETIME}, SECRET_KEY, algorithm="HS256")
    return {"access_token": token, "token_type": "bearer"}


@app.get("/api/auth/me")
def me(user: CurrentUser):
    return serialize_user(user)


@app.get("/api/projects")
def list_projects(db: Db, search: str | None = None, category: str | None = None):
    query = select(Project).order_by(Project.created_at.desc())
    if search:
        term = f"%{search.strip()}%"
        query = query.where(Project.title.ilike(term) | Project.description.ilike(term))
    if category:
        query = query.where(Project.category == category)
    return [serialize_project(db, project) for project in db.scalars(query).all()]


@app.get("/api/projects/my")
def my_projects(user: CurrentUser, db: Db):
    query = select(Project).where(Project.owner_id == user.id).order_by(Project.created_at.desc())
    return [serialize_project(db, project) for project in db.scalars(query).all()]


@app.get("/api/projects/{project_id}")
def get_project(project_id: int, db: Db):
    return serialize_project(db, project_or_404(db, project_id))


@app.post("/api/projects", status_code=201)
def create_project(body: ProjectInput, user: CurrentUser, db: Db):
    project = Project(**body.model_dump(), owner_id=user.id)
    db.add(project); db.commit(); db.refresh(project)
    return serialize_project(db, project)


@app.patch("/api/projects/{project_id}")
def update_project(project_id: int, body: ProjectInput, user: CurrentUser, db: Db):
    project = project_or_404(db, project_id)
    if project.owner_id != user.id:
        raise HTTPException(403, "You do not own this project")
    for field, value in body.model_dump().items():
        setattr(project, field, value)
    db.commit(); db.refresh(project)
    return serialize_project(db, project)


@app.delete("/api/projects/{project_id}", status_code=204)
def delete_project(project_id: int, user: CurrentUser, db: Db):
    project = project_or_404(db, project_id)
    if project.owner_id != user.id:
        raise HTTPException(403, "You do not own this project")
    db.delete(project); db.commit()
    return Response(status_code=204)


@app.get("/api/projects/{project_id}/feedback")
def list_feedback(project_id: int, db: Db):
    project_or_404(db, project_id)
    query = select(Feedback).where(Feedback.project_id == project_id).order_by(Feedback.created_at)
    return [serialize_feedback(item) for item in db.scalars(query).all()]


@app.post("/api/projects/{project_id}/feedback", status_code=201)
def create_feedback(project_id: int, body: FeedbackInput, user: CurrentUser, db: Db):
    project_or_404(db, project_id)
    item = Feedback(project_id=project_id, author_id=user.id, content=body.content)
    db.add(item); db.commit(); db.refresh(item)
    return serialize_feedback(item)


@app.patch("/api/feedback/{feedback_id}")
def update_feedback(feedback_id: int, body: FeedbackInput, user: CurrentUser, db: Db):
    item = db.get(Feedback, feedback_id)
    if item is None:
        raise HTTPException(404, "Feedback not found")
    if item.author_id != user.id:
        raise HTTPException(403, "You do not own this feedback")
    item.content = body.content; db.commit(); db.refresh(item)
    return serialize_feedback(item)


@app.delete("/api/feedback/{feedback_id}", status_code=204)
def delete_feedback(feedback_id: int, user: CurrentUser, db: Db):
    item = db.get(Feedback, feedback_id)
    if item is None:
        raise HTTPException(404, "Feedback not found")
    if item.author_id != user.id:
        raise HTTPException(403, "You do not own this feedback")
    db.delete(item); db.commit()
    return Response(status_code=204)


@app.patch("/api/feedback/{feedback_id}/addressed")
def mark_addressed(feedback_id: int, user: CurrentUser, db: Db):
    item = db.get(Feedback, feedback_id)
    if item is None:
        raise HTTPException(404, "Feedback not found")
    if item.project.owner_id != user.id:
        raise HTTPException(403, "Only the project owner can address feedback")
    item.is_addressed = True; db.commit(); db.refresh(item)
    return serialize_feedback(item)


@app.get("/api/admin/stats")
def admin_stats(user: AdminUser, db: Db):
    return {"users": db.scalar(select(func.count()).select_from(User)), "projects": db.scalar(select(func.count()).select_from(Project)), "feedback": db.scalar(select(func.count()).select_from(Feedback))}


@app.get("/api/admin/users")
def admin_users(user: AdminUser, db: Db, search: str | None = None):
    query = select(User).order_by(User.created_at.desc())
    if search:
        term = f"%{search.strip()}%"
        query = query.where(User.email.ilike(term) | User.name.ilike(term))
    return [{"id": item.id, "name": item.name, "email": item.email,
             "project_count": db.scalar(select(func.count()).select_from(Project).where(Project.owner_id == item.id))}
            for item in db.scalars(query).all()]


@app.get("/api/admin/users/{user_id}/projects")
def admin_user_projects(user_id: int, user: AdminUser, db: Db):
    if db.get(User, user_id) is None:
        raise HTTPException(404, "User not found")
    projects = db.scalars(select(Project).where(Project.owner_id == user_id).order_by(Project.created_at.desc())).all()
    return [serialize_project(db, item) for item in projects]


@app.get("/api/admin/projects")
def admin_projects(user: AdminUser, db: Db, search: str | None = None, category: str | None = None):
    query = select(Project).order_by(Project.created_at.desc())
    if search:
        query = query.where(Project.title.ilike(f"%{search.strip()}%"))
    if category:
        query = query.where(Project.category == category)
    return [serialize_project(db, item) for item in db.scalars(query).all()]


@app.delete("/api/admin/projects/{project_id}", status_code=204)
def admin_delete_project(project_id: int, user: AdminUser, db: Db):
    db.delete(project_or_404(db, project_id)); db.commit()
    return Response(status_code=204)


@app.get("/api/admin/feedback")
def admin_feedback(user: AdminUser, db: Db):
    items = db.scalars(select(Feedback).order_by(Feedback.created_at.desc())).all()
    return [{**serialize_feedback(item), "project_title": item.project.title} for item in items]


@app.delete("/api/admin/feedback/{feedback_id}", status_code=204)
def admin_delete_feedback(feedback_id: int, user: AdminUser, db: Db):
    item = db.get(Feedback, feedback_id)
    if item is None: raise HTTPException(404, "Feedback not found")
    db.delete(item); db.commit()
    return Response(status_code=204)


# Keep the frontend and API on one origin so relative /api calls and sessionStorage JWTs work.
FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
