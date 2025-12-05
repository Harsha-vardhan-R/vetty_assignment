from unittest.mock import patch, AsyncMock
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def get_auth_token():
    response = client.post(
        "/auth/token",
        data={"username": "admin", "password": "admin123"}
    )
    return response.json()["access_token"]

@patch("app.api.cg_api.coingecko_.get_all_coins", new_callable=AsyncMock)
def test_list_coins(mock_get_coins):
    mock_get_coins.return_value = {
        "coins": [{"id": "bitcoin", "symbol": "btc", "name": "Bitcoin"}],
        "page": 1,
        "per_page": 10,
        "total": 1,
        "total_pages": 1
    }
    
    token = get_auth_token()
    response = client.get(
        "/api/?page_num=1&per_page=10",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "coins" in data
    assert data["page"] == 1

@patch("app.api.cg_api.coingecko_.get_coin_by_id", new_callable=AsyncMock)
def test_get_coin(mock_get_coin):
    mock_get_coin.return_value = {
        "id": "bitcoin",
        "symbol": "btc",
        "name": "Bitcoin",
        "market_data": {"inr": 5000000}
    }
    
    token = get_auth_token()
    response = client.get(
        "/api/bitcoin",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == "bitcoin"
    assert "market_data" in data

