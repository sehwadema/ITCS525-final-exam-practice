import os

import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session

# Tests always use an isolated, in-memory SQLite database. This must be set
# before importing application modules, which create the database engine.
os.environ["DATABASE_URL"] = "sqlite://"

from app.main import app
from app.database import engine, get_session


@pytest.fixture
def client():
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