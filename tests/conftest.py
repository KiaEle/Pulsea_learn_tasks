import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db, enable_foreign_keys
from app.main import app
from app.services import init_plans


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    event.listen(engine, "connect", enable_foreign_keys)

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False
    )

    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        init_plans(db)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    test_client = TestClient(app)

    try:
        yield test_client
    finally:
        test_client.close()
        app.dependency_overrides.pop(get_db, None)
        engine.dispose()