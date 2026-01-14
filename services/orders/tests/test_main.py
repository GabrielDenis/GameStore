from fastapi.testclient import TestClient
from main import app, get_db
from unittest.mock import patch, MagicMock
from models import Order

client = TestClient(app)

# Mock DB Dependency
def override_get_db():
    db = MagicMock()
    # Mock creating an order returning an object with ID
    mock_order = Order(id=1, user_id=1, total_price=50.0, status="PAID")
    db.add.return_value = None
    db.commit.return_value = None
    db.refresh.side_effect = lambda x: setattr(x, 'id', 1) 
    yield db

app.dependency_overrides[get_db] = override_get_db

@patch('main.requests.get')
@patch('main.requests.post')
@patch('main.requests.delete')
def test_create_order_success(mock_delete, mock_post, mock_get):
    # 1. Mock Cart Response
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {
        "items": [{"title": "Game 1", "price": 25.0}, {"title": "Game 2", "price": 25.0}]
    }

    # 2. Mock Payment Response
    mock_post.side_effect = [
        MagicMock(status_code=200, raise_for_status=lambda: None), # Payment
        MagicMock(status_code=200) # Notification
    ]

    payload = {"user_id": 1, "email": "test@test.com"}
    response = client.post("/orders", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "PAID"
    assert data["total_price"] == 50.0
    
    # Verify Payment Called
    assert mock_post.call_count >= 1

@patch('main.requests.get')
def test_create_order_empty_cart(mock_get):
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {"items": []}

    response = client.post("/orders", json={"user_id": 1})
    
    assert response.status_code == 400
    assert response.json()["detail"] == "Cart is empty"
