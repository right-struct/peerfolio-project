import os
from pathlib import Path

import pytest
from dotenv import load_dotenv
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker


@pytest.fixture(scope="session")
def engine():
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
    test_url = os.getenv("TEST_DATABASE_URL")
    primary_url = os.getenv("DATABASE_URL")
    if not test_url:
        pytest.fail("TEST_DATABASE_URL must point to a separate PostgreSQL test database")
    if not primary_url:
        pytest.fail("DATABASE_URL must be defined so test database separation can be verified")
    test_identity = make_url(test_url)
    primary_identity = make_url(primary_url)
    identity = lambda url: (url.host, url.port or 5432, url.database)
    if identity(test_identity) == identity(primary_identity):
        pytest.fail("TEST_DATABASE_URL resolves to the primary database identity")
    if test_identity.get_backend_name() != "postgresql":
        pytest.fail("TEST_DATABASE_URL must use PostgreSQL")
    test_url = test_identity.set(drivername="postgresql+psycopg").render_as_string(hide_password=False)
    print(f"Test PostgreSQL target: {(test_identity.host, test_identity.database)}")
    db_engine = create_engine(test_url, pool_pre_ping=True)
    cfg = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", test_url.replace("%", "%%"))
    command.upgrade(cfg, "head")
    yield db_engine
    db_engine.dispose()


@pytest.fixture(autouse=True)
def clean_db(engine):
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE feedback, projects, users RESTART IDENTITY CASCADE"))


@pytest.fixture
def client(engine):
    from app import main
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    def override():
        with factory() as session:
            yield session
    main.app.dependency_overrides[main.get_db] = override
    with TestClient(main.app) as c:
        yield c
    main.app.dependency_overrides.clear()
