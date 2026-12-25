"""API tests run against a real MongoDB, by default the one from docker-compose.test.yml."""

import os
import uuid
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from pymongo import MongoClient

from app.core.config import Settings
from app.core.rate_limit import login_limit, subscribe_limit
from app.main import create_app

URI = os.environ.get("TEST_MONGODB_URI", "mongodb://127.0.0.1:27018")
ADMIN = {"email": "admin@example.com", "password": "correct-horse-battery"}


@pytest.fixture
def settings(tmp_path) -> Settings:
    return Settings(
        _env_file=None,
        mongodb_uri=URI,
        mongodb_database=f"test_{uuid.uuid4().hex[:12]}",
        jwt_secret="t" * 40,
        admin_email=ADMIN["email"],
        admin_password=ADMIN["password"],
        github_username=None,
        github_token=None,
        media_dir=tmp_path / "media",
    )


@pytest.fixture
def client(settings) -> Iterator[TestClient]:
    login_limit.hits.clear()
    subscribe_limit.hits.clear()
    with TestClient(create_app(settings)) as test_client:
        yield test_client
    with MongoClient(URI) as mongo:
        mongo.drop_database(settings.mongodb_database)


@pytest.fixture
def admin(client) -> TestClient:
    token = client.post("/api/v1/auth/login", json=ADMIN).json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"
    return client
