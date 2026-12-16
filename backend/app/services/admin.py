from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Feedback, Project, User
from app.services.feedback import get_feedback, serialize_feedback
from app.services.projects import delete_project, get_project, list_projects, serialize_project


def stats(db: Session):
    return {"users": db.scalar(select(func.count()).select_from(User)),
            "projects": db.scalar(select(func.count()).select_from(Project)),
            "feedback": db.scalar(select(func.count()).select_from(Feedback))}


def users(db: Session, search=None):
    query = select(User).order_by(User.created_at.desc())
    if search:
        term = f"%{search.strip()}%"
        query = query.where(User.email.ilike(term) | User.name.ilike(term))
    return [{"id": user.id, "name": user.name, "email": user.email,
             "project_count": db.scalar(select(func.count()).select_from(Project).where(Project.owner_id == user.id))}
            for user in db.scalars(query).all()]


def user_projects(db: Session, user_id: int):
    if db.get(User, user_id) is None:
        raise HTTPException(404, "User not found")
    items = db.scalars(select(Project).where(Project.owner_id == user_id).order_by(Project.created_at.desc())).all()
    return [serialize_project(db, item) for item in items]


def projects(db: Session, search=None, category=None):
    return [serialize_project(db, item) for item in list_projects(db, search, category)]


def remove_project(db: Session, project_id: int):
    db.delete(get_project(db, project_id)); db.commit()


def feedback_items(db: Session):
    items = db.scalars(select(Feedback).order_by(Feedback.created_at.desc())).all()
    return [{**serialize_feedback(item), "project_title": item.project.title} for item in items]


def remove_feedback(db: Session, feedback_id: int):
    db.delete(get_feedback(db, feedback_id)); db.commit()
