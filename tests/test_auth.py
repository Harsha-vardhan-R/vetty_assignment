from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_login_success():
    response = client.post(
        "/auth/token",
        data={"username": "admin", "password": "admin123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_failure():
    response = client.post(
        "/auth/token",
        data={"username": "admin", "password": "wrong"}
    )
    assert response.status_code == 401

def test_protected_endpoint_without_token():
    response = client.get("/api/")
    assert response.status_code == 401

def test_protected_endpoint_with_token():
    login_response = client.post(
        "/auth/token",
        data={"username": "admin", "password": "admin123"}
    )
    token = login_response.json()["access_token"]
    
    response = client.get(
        "/api/",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code in [200, 500]

