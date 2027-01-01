from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.oauth2 import create_access_token
from app import schema
from app.config import settings
from app.database import Base, get_db
from fastapi import status
from app.models import Post

SQLALCHEMY_DATABASE_URL = (
    f"postgresql+psycopg2://{settings.database_username}:{settings.database_password}"
    f"@{settings.database_hostname}:{settings.database_port}/{settings.database_name}_test"
)

engine = create_engine(SQLALCHEMY_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# By default, scope = "function", which means a new database session is created for each test function.
# scope="module" means the fixture is created once per module, i.e. use the same database session for the entire module (test_users.py).
# This helps to maintain the state of the database across multiple tests within the same module.
# scope = "session", which means a single database session is created for the entire test session, shared across all test modules (test_users.py, test_votes.py, etc.).
@pytest.fixture
def session():
    print("Session fixture ran!")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client(session):
    # app.main normally creates tables in the regular database during import.
    with patch.object(Base.metadata, "create_all"):
        from app.main import app

    print("Client fixture ran!")

    def override_get_db():
        try:
            yield session
        finally:
            session.close()

    # The create_user endpoint uses db: Session = Depends(get_db).
    # During tests, FastAPI uses override_get_db instead, which uses
    # TestingSessionLocal to connect to the database whose name ends in "_test".
    app.dependency_overrides[get_db] = override_get_db

    yield TestClient(app)
    # can also run some code after the test finishes
    # leave this empty to see data in the test database


@pytest.fixture()
def test_user(client):
    response = client.post(
        "/users/",
        json={
            "email": "test@example.com",
            "password": "password123",
        },
    )
    assert response.status_code == status.HTTP_201_CREATED
    return schema.UserOut(**response.json())


@pytest.fixture()
def test_user2(client):
    response = client.post(
        "/users/",
        json={
            "email": "test2@example.com",
            "password": "password123",
        },
    )
    assert response.status_code == status.HTTP_201_CREATED
    return schema.UserOut(**response.json())


@pytest.fixture
def token(test_user):
    return create_access_token({"user_id": test_user.id})


@pytest.fixture
def authorized_client(client, token):
    """Add Authorization header with Bearer token to the client."""
    client.headers.update({"Authorization": f"Bearer {token}"})
    return client


@pytest.fixture
def test_posts(test_user, test_user2, session):
    """Create test posts (belonging to test_user and test_user2) and store them in the testing database."""
    posts_data = [
        # Posts owned by test_user
        {"title": "Post 1", "content": "Content 1", "owner_id": test_user.id},
        {"title": "Post 2", "content": "Content 2", "owner_id": test_user.id},
        {"title": "Post 3", "content": "Content 3", "owner_id": test_user.id},
        # Posts owned by test_user2
        {
            "title": "Post 4",
            "content": "Content 4",
            "owner_id": test_user2.id,
        },
    ]
    posts = [Post(**post_data) for post_data in posts_data]
    session.add_all(posts)
    session.commit()
    return session.query(Post).all()
