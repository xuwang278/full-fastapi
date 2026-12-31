from fastapi.testclient import TestClient
from fastapi import status

from app.main import app

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.json().get("message") == "Hello World!"
    assert response.status_code == status.HTTP_200_OK
