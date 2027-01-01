import pytest
from fastapi.testclient import TestClient
from app.oauth2 import create_access_token
from app import schema
from fastapi import status


# By default, scope = "function", which means a new database session is created for each test function.
# scope="module" means the fixture is created once per module, i.e. use the same database session for the entire module (test_users.py).
# This helps to maintain the state of the database across multiple tests within the same module.
# scope = "session", which means a single database session is created for the entire test session, shared across all test modules (test_users.py, test_votes.py, etc.).
@pytest.fixture
def session():
    from tests.database import Base, engine, TestingSessionLocal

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
    from tests.database import app, get_db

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
    client.headers.update({"Authorization": f"Bearer {token}"})
    return client


@pytest.fixture
def test_posts(test_user, test_user2, session):
    from app.models import Post

    posts_data = [
        {"title": "Post 1", "content": "Content 1", "owner_id": test_user.id},
        {"title": "Post 2", "content": "Content 2", "owner_id": test_user.id},
        {"title": "Post 3", "content": "Content 3", "owner_id": test_user.id},
        {
            "title": "Post 4",
            "content": "Content 4",
            "owner_id": test_user2.id,
        },  # owned by test_user2
    ]
    posts = [Post(**post_data) for post_data in posts_data]
    session.add_all(posts)
    session.commit()
    return session.query(Post).all()
