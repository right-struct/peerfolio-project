from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Feedback, Project, User
from app.schemas import ProjectInput


def get_project(db: Session, project_id: int) -> Project:
    project = db.get(Project, project_id)
    if project is None:
        raise HTTPException(404, "Project not found")
    return project


def list_projects(db: Session, search=None, category=None, owner_id=None):
    query = select(Project).order_by(Project.created_at.desc())
    if owner_id is not None:
        query = query.where(Project.owner_id == owner_id)
    if search:
        term = f"%{search.strip()}%"
        query = query.where(Project.title.ilike(term) | Project.description.ilike(term))
    if category:
        query = query.where(Project.category == category)
    return db.scalars(query).all()


def create_project(db: Session, body: ProjectInput, owner: User):
    project = Project(**body.model_dump(), owner_id=owner.id)
    db.add(project); db.commit(); db.refresh(project)
    return project


def update_project(db: Session, project_id: int, body: ProjectInput, owner: User):
    project = get_project(db, project_id)
    if project.owner_id != owner.id:
        raise HTTPException(403, "You do not own this project")
    for field, value in body.model_dump().items():
        setattr(project, field, value)
    db.commit(); db.refresh(project)
    return project


def delete_project(db: Session, project_id: int, owner: User):
    project = get_project(db, project_id)
    if project.owner_id != owner.id:
        raise HTTPException(403, "You do not own this project")
    db.delete(project); db.commit()


def serialize_project(db: Session, project: Project):
    count = db.scalar(select(func.count()).select_from(Feedback).where(Feedback.project_id == project.id))
    return {"id": project.id, "owner_id": project.owner_id, "author_name": project.owner.name,
            "title": project.title, "description": project.description, "project_url": project.project_url,
            "category": project.category, "feedback_count": count,
            "created_at": project.created_at, "updated_at": project.updated_at}
