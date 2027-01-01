import pytest
from fastapi.testclient import TestClient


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