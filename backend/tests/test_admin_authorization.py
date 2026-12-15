from types import SimpleNamespace
import os

import pytest
from fastapi import HTTPException

os.environ.setdefault("JWT_SECRET_KEY", "test-only-signing-secret-never-used-for-real-users")
from app import main


def test_configured_email_is_admin_case_insensitive(monkeypatch):
    monkeypatch.setattr(main, "ADMIN_EMAIL", "admin@example.com")
    user = SimpleNamespace(email=" Admin@Example.com ")
    assert main.admin_user(user) is user


def test_regular_user_gets_forbidden(monkeypatch):
    monkeypatch.setattr(main, "ADMIN_EMAIL", "admin@example.com")
    with pytest.raises(HTTPException) as error:
        main.admin_user(SimpleNamespace(email="member@example.com"))
    assert error.value.status_code == 403


def test_admin_denied_when_not_configured(monkeypatch):
    monkeypatch.setattr(main, "ADMIN_EMAIL", "")
    with pytest.raises(HTTPException) as error:
        main.admin_user(SimpleNamespace(email="admin@example.com"))
    assert error.value.status_code == 403
