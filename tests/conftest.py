import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from pmb import api, models


@pytest.fixture()
def db_engine(tmp_path):
    # use a temporary file-backed SQLite DB so it is visible across threads
    db_file = tmp_path / "test_pmb.db"
    engine = create_engine(f"sqlite:///{db_file}", connect_args={"check_same_thread": False, "uri": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # create all tables
    models.Base.metadata.create_all(bind=engine)

    yield TestingSessionLocal


@pytest.fixture()
def client(db_engine):
    # override dependency to use the testing session factory
    def override_get_db():
        db = db_engine()
        try:
            yield db
        finally:
            db.close()

    api.app.dependency_overrides[api.get_db] = override_get_db
    client = TestClient(api.app)
    yield client
    api.app.dependency_overrides.clear()


@pytest.fixture()
def db(db_engine):
    session = db_engine()
    try:
        yield session
    finally:
        session.close()
