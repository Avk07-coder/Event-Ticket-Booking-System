import os
import tempfile
os.environ["SECRET_KEY"] = "test-secret-key-that-is-long-enough-for-tests"
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "startup.db")  # never touch the dev database
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import pytest
from fastapi.testclient import TestClient
from app.database import Base, get_db
from app.main import app

@pytest.fixture()
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    def override_get_db():
        db = TestingSession()
        try: yield db
        finally: db.close()
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)

def register_and_login(client, email="customer@example.com", password="Password123"):
    client.post("/api/auth/register", json={"name":"Test Customer", "email":email, "password":password})
    response = client.post("/api/auth/login", json={"email":email, "password":password})
    return {"Authorization": f"Bearer {response.json()['access_token']}"}

def create_admin(client):
    from app.models import User
    from app.security import hash_password
    from app.database import get_db
    db_generator = app.dependency_overrides[get_db]()
    db = next(db_generator)
    db.add(User(name="Admin", email="admin@test.com", hashed_password=hash_password("AdminPassword123"), role="admin"))
    db.commit()
    db_generator.close()
    response = client.post("/api/auth/login", json={"email":"admin@test.com", "password":"AdminPassword123"})
    return {"Authorization": f"Bearer {response.json()['access_token']}"}
