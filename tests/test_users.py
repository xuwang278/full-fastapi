from fastapi import status
from app import schema
from tests.database import client, session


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
