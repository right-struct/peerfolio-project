import jwt
from argon2 import PasswordHasher
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.main import SECRET_KEY
from app.models import User


def signup(client, email="one@example.com", name="One"):
    return client.post("/api/auth/register", json={"name": name, "email": email, "password": "password123"})


def signin(client, email="one@example.com"):
    return client.post("/api/auth/login", json={"email": email, "password": "password123"}).json()["access_token"]


def headers(token):
    return {"Authorization": f"Bearer {token}"}


def project(title="Student portfolio"):
    return {"title": title, "description": "A portfolio project for class", "project_url": "https://example.org", "category": "web"}


def test_registration_duplicate_and_argon2(client, engine):
    user = signup(client)
    assert user.status_code == 201
    assert signup(client).status_code == 409
    with Session(engine) as db:
        hashed = db.scalar(select(User)).password_hash
    assert hashed != "password123" and PasswordHasher().verify(hashed, "password123")


def test_login_jwt_and_invalid_password(client):
    signup(client)
    token = signin(client)
    assert jwt.decode(token, SECRET_KEY, algorithms=["HS256"])["sub"] == "1"
    assert client.post("/api/auth/login", json={"email": "one@example.com", "password": "badbad"}).status_code == 401


def test_protected_request_requires_valid_token(client):
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/auth/me", headers=headers("invalid")).status_code == 401
    expired = jwt.encode({"sub": "1", "exp": 1}, SECRET_KEY, algorithm="HS256")
    assert client.get("/api/auth/me", headers=headers(expired)).status_code == 401


def test_project_crud_and_database_persistence(client, engine):
    signup(client); auth = headers(signin(client))
    created = client.post("/api/projects", json=project(), headers=auth)
    assert created.status_code == 201
    pid = created.json()["id"]
    assert client.get(f"/api/projects/{pid}").json()["project_url"] == "https://example.org"
    assert client.patch(f"/api/projects/{pid}", json=project("Updated project"), headers=auth).status_code == 200
    with Session(engine) as db:
        assert db.get(__import__("app.models", fromlist=["Project"]).Project, pid).title == "Updated project"
    assert client.delete(f"/api/projects/{pid}", headers=auth).status_code == 204


def test_cross_user_project_and_comment_permissions(client):
    signup(client); owner = headers(signin(client))
    pid = client.post("/api/projects", json=project(), headers=owner).json()["id"]
    signup(client, "two@example.com", "Two"); other = headers(signin(client, "two@example.com"))
    fid = client.post(f"/api/projects/{pid}/feedback", json={"content": "Consider improving contrast"}, headers=owner).json()["id"]
    assert client.patch(f"/api/projects/{pid}", json=project("Someone else"), headers=other).status_code == 403
    assert client.delete(f"/api/projects/{pid}", headers=other).status_code == 403
    assert client.patch(f"/api/feedback/{fid}", json={"content": "Hijacked comment"}, headers=other).status_code == 403
    assert client.delete(f"/api/feedback/{fid}", headers=other).status_code == 403


def test_project_validation_and_addressed_owner_rule(client):
    signup(client); owner = headers(signin(client))
    assert client.post("/api/projects", json=project(" "), headers=owner).status_code == 422
    bad = project(); bad["project_url"] = "javascript:alert(1)"
    assert client.post("/api/projects", json=bad, headers=owner).status_code == 422
    pid = client.post("/api/projects", json=project(), headers=owner).json()["id"]
    signup(client, "two@example.com", "Two"); other = headers(signin(client, "two@example.com"))
    fid = client.post(f"/api/projects/{pid}/feedback", json={"content": "Consider improving contrast"}, headers=other).json()["id"]
    assert client.patch(f"/api/feedback/{fid}/addressed", headers=other).status_code == 403
    assert client.patch(f"/api/feedback/{fid}/addressed", headers=owner).json()["is_addressed"] is True
