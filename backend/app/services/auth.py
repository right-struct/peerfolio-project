from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import User
from app.schemas import RegisterInput

hasher = PasswordHasher()


def register_user(db: Session, body: RegisterInput, admin_email: str):
    email = str(body.email).strip().lower()
    if admin_email and email.casefold() == admin_email:
        raise HTTPException(409, "Email is reserved")
    user = User(name=body.name, email=email, password_hash=hasher.hash(body.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Email already exists")
    db.refresh(user)
    return user


def login_user(db: Session, email: str, password: str, secret_key: str, lifetime: timedelta):
    user = db.scalar(select(User).where(func.lower(User.email) == str(email).strip().lower()))
    try:
        valid = user is not None and hasher.verify(user.password_hash, password)
    except (VerifyMismatchError, ValueError):
        valid = False
    if not valid:
        raise HTTPException(401, "Email or password incorrect")
    token = jwt.encode({"sub": str(user.id), "exp": datetime.now(timezone.utc) + lifetime}, secret_key, algorithm="HS256")
    return {"access_token": token, "token_type": "bearer"}
