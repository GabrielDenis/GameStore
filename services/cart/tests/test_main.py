from fastapi.testclient import TestClient
from main import app
from unittest.mock import patch, MagicMock
import json

client = TestClient(app)

def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"service": "CartService", "status": "online"}

@patch('main.r')
def test_add_to_cart(mock_redis):
    # Mock Redis operations
    mock_redis.rpush.return_value = 1
    mock_redis.lrange.return_value = [json.dumps({"title": "Test Game", "price": 10.0})]

    response = client.post("/cart/1?game_title=Test Game&price=10.0")
    
    assert response.status_code == 200
    assert response.json()["message"] == "Item added to cart"
    assert len(response.json()["cart"]["items"]) == 1

@patch('main.r')
def test_get_cart(mock_redis):
    mock_redis.lrange.return_value = [json.dumps({"title": "Test Game", "price": 10.0})]
    
    response = client.get("/cart/1")
    
    assert response.status_code == 200
    assert response.json()["user_id"] == 1
    assert response.json()["items"][0]["title"] == "Test Game"

@patch('main.r')
def test_clear_cart(mock_redis):
    mock_redis.delete.return_value = 1
    
    response = client.delete("/cart/1")
    
    assert response.status_code == 200
    assert response.json()["message"] == "Cart cleared"
