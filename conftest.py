import os
import pytest

from sqlalchemy.engine import make_url
from sqlmodel import SQLModel, Session, create_engine
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = os.environ["TEST_DATABASE_URL"]

from app.main import app
from app.database import engine, get_session


@pytest.fixture
def client():
    assert engine.url.database == "appdb_test"

    SQLModel.metadata.drop_all(engine)
    SQLModel.metadata.create_all(engine)

    def override_get_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        SQLModel.metadata.drop_all(engine)