import os
import pytest
from fastapi.testclient import TestClient
from api.main import app

@pytest.fixture(scope="session", autouse=True)
def set_env():
    os.environ.setdefault("BASIC_AUTH_USER", "admin")
    os.environ.setdefault("BASIC_AUTH_PASS", "admin123")
    os.environ.setdefault("MONGO_URL", "mongodb://localhost:27017")
    os.environ.setdefault("MONGO_DB", "backend_test_test")
    os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
    os.environ.setdefault("CELERY_TASK_ALWAYS_EAGER", "true")
    yield

@pytest.fixture
def client():
    return TestClient(app)

def auth():
    return ("admin", "admin123")
