"""Shared test fixtures: in-memory database, test client, and helper functions."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models.user import RoleEnum
from app.middleware.auth import hash_password

# ── In-memory SQLite for tests ──────────────────────────────────────────

TEST_DATABASE_URL = "sqlite://"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_database():
    """Create all tables before each test, drop them after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    """Return a TestClient wired to the in-memory database."""
    return TestClient(app)


@pytest.fixture
def db_session():
    """Return a raw database session for direct model manipulation."""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── Helper: create a user and return auth headers ───────────────────────


def create_user_and_get_headers(
    client: TestClient,
    email: str = "test@example.com",
    password: str = "testpassword123",
    full_name: str = "Test User",
    role: str = "viewer",
) -> dict:
    """Register a user via the API and return Authorization headers."""
    client.post(
        "/api/auth/register",
        json={
            "email": email,
            "password": password,
            "full_name": full_name,
            "role": role,
        },
    )
    resp = client.post(
        "/api/auth/login",
        json={"email": email, "password": password},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers(client):
    """Auth headers for an admin user."""
    return create_user_and_get_headers(
        client, email="admin@test.com", role="admin", full_name="Admin Test"
    )


@pytest.fixture
def analyst_headers(client):
    """Auth headers for an analyst user."""
    return create_user_and_get_headers(
        client, email="analyst@test.com", role="analyst", full_name="Analyst Test"
    )


@pytest.fixture
def viewer_headers(client):
    """Auth headers for a viewer user."""
    return create_user_and_get_headers(
        client, email="viewer@test.com", role="viewer", full_name="Viewer Test"
    )
