from fastapi import status
from jose import jwt
from app.config import settings
from app import schema
from tests.database import client, session
import pytest


@pytest.fixture()
def test_user(client):
    response = client.post(
        "/users/",
        json={
            "email": "test@example.com",
            "password": "password123",
        },
    )
    assert response.status_code == status.HTTP_201_CREATED
    return schema.UserOut(**response.json())


def test_root(client):
    response = client.get("/")
    assert response.json().get("message") == "Hello World!"
    assert response.status_code == status.HTTP_200_OK


def test_create_user(client):
    response = client.post(
        "/users/",
        json={
            "email": "test@example.com",
            "password": "password123",
        },
    )
    new_user = schema.UserOut(**response.json())
    assert new_user.email == "test@example.com"
    assert new_user.id is not None
    assert response.status_code == status.HTTP_201_CREATED
    assert response.json().get("email") == "test@example.com"
    assert response.json().get("id") is not None


# All tests should be independent and not rely on the order of execution
def test_login_user(client, test_user):
    response = client.post(
        "/login/",
        data={
            "username": test_user.email,
            "password": "password123",
        },
    )
    login_res = schema.Token(**response.json())
    payload = jwt.decode(
        login_res.access_token, settings.secret_key, algorithms=[settings.algorithm]
    )
    id: str = payload.get("user_id")
    assert response.status_code == status.HTTP_200_OK
    assert id == test_user.id
    assert login_res.token_type == "bearer"
