from fastapi.testclient import TestClient
from fastapi import status
import pytest
from app.main import app
from app import schema
from app.database import get_db, Base
from app.config import settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = (
    f"postgresql+psycopg2://{settings.database_username}:{settings.database_password}"
    f"@{settings.database_hostname}:{settings.database_port}/{settings.database_name}_test"
)


engine = create_engine(SQLALCHEMY_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture
def session():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client(session):
    def override_get_db():
        try:
            yield session
        finally:
            session.close()

    # The create_user endpoint uses db: Session = Depends(get_db).
    # During tests, FastAPI uses override_get_db instead, which uses
    # TestingSessionLocal to connect to the database whose name ends in "_test".
    # app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_db] = override_get_db

    yield TestClient(app)
    # can also run some code after the test finishes
    # leave this empty to see data in the test database


def test_root(client):
    response = client.get("/")
    assert response.json().get("message") == "Hello World!"
    assert response.status_code == status.HTTP_200_OK


def test_create_user(client):
    response = client.post(
        "/users/",
        json={
            "email": "test@example.com",
            "password": "password123",
        },
    )
    new_user = schema.UserOut(**response.json())
    assert new_user.email == "test@example.com"
    assert new_user.id is not None
    assert response.status_code == status.HTTP_201_CREATED
    assert response.json().get("email") == "test@example.com"
    assert response.json().get("id") is not None
