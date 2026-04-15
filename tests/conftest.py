import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.infrastructure.database.connection import get_db
from app.infrastructure.database.models import Base
from app.main import app

SQLITE_TEST_URL = "sqlite:///./test.db"

engine = create_engine(SQLITE_TEST_URL, connect_args={"check_same_thread": False})
TestSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)


@pytest.fixture(autouse=True)
def setup_db():
    """Create tables before each test, drop them after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db_session() -> Session:  # type: ignore[misc]
    session = TestSession()
    try:
        yield session  # type: ignore[misc]
    finally:
        session.close()


@pytest.fixture()
def client(db_session: Session) -> TestClient:
    def _override_get_db():  # type: ignore[misc]
        try:
            yield db_session  # type: ignore[misc]
        finally:
            pass

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as c:
        yield c  # type: ignore[misc]
    app.dependency_overrides.clear()
