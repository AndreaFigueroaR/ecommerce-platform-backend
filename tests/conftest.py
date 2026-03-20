import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings
from app.core.database import Base, get_db

test_settings = Settings(_env_file=".env.test")
test_engine = create_engine(test_settings.DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Create tables at the start of the test session and drop them at the end."""
    from app.core import database

    database.engine = test_engine

    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def db_session():
    """Provides a DB session and truncates all tables after the test ends."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.rollback()
        for table in reversed(Base.metadata.sorted_tables):
            db.execute(text(f"TRUNCATE TABLE {table.name} RESTART IDENTITY CASCADE"))
        db.commit()
        db.close()


@pytest.fixture(scope="function")
def client(db_session):
    """FastAPI TestClient that uses the test DB session."""
    from app.main import app

    def override_get_db():
        try:
            yield db_session
            db_session.commit()
        except Exception as e:
            db_session.rollback()
            raise e

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
