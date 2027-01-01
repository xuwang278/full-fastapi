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
