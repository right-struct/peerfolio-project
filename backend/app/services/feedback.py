from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Feedback, Project, User


def get_feedback(db: Session, feedback_id: int):
    item = db.get(Feedback, feedback_id)
    if item is None:
        raise HTTPException(404, "Feedback not found")
    return item


def list_feedback(db: Session, project_id: int):
    from app.services.projects import get_project
    get_project(db, project_id)
    return db.scalars(select(Feedback).where(Feedback.project_id == project_id).order_by(Feedback.created_at)).all()


def create_feedback(db: Session, project_id: int, content: str, author: User):
    from app.services.projects import get_project
    get_project(db, project_id)
    item = Feedback(project_id=project_id, author_id=author.id, content=content)
    db.add(item); db.commit(); db.refresh(item)
    return item


def update_feedback(db: Session, feedback_id: int, content: str, author: User):
    item = get_feedback(db, feedback_id)
    if item.author_id != author.id:
        raise HTTPException(403, "You do not own this feedback")
    item.content = content; db.commit(); db.refresh(item)
    return item


def delete_feedback(db: Session, feedback_id: int, author: User):
    item = get_feedback(db, feedback_id)
    if item.author_id != author.id:
        raise HTTPException(403, "You do not own this feedback")
    db.delete(item); db.commit()


def address_feedback(db: Session, feedback_id: int, owner: User):
    item = get_feedback(db, feedback_id)
    if item.project.owner_id != owner.id:
        raise HTTPException(403, "Only the project owner can address feedback")
    item.is_addressed = True; db.commit(); db.refresh(item)
    return item


def serialize_feedback(item: Feedback):
    return {"id": item.id, "project_id": item.project_id, "author_id": item.author_id,
            "author_name": item.author.name, "content": item.content, "is_addressed": item.is_addressed,
            "created_at": item.created_at, "updated_at": item.updated_at}
