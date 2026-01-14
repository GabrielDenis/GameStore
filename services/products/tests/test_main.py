from fastapi.testclient import TestClient
from main import app
from unittest.mock import patch

client = TestClient(app)

def test_health_check():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"service": "ProductService", "Status": "online"}

@patch('main.requests.get')
@patch('main.cache')
def test_search_games_no_cache(mock_cache, mock_get):
    # Mock Cache Miss
    mock_cache.get.return_value = None
    
    # Mock API Response
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = [{"external": "Batman", "cheapest": "5.00"}]

    response = client.get("/games?title=Batman")
    
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["external"] == "Batman"

@patch('main.cache')
def test_search_games_cache_hit(mock_cache):
    # Mock Cache Hit
    mock_cache.get.return_value = '[{"external": "Cached Batman", "cheapest": "4.00"}]'
    
    response = client.get("/games?title=Batman")
    
    assert response.status_code == 200
    assert response.json()[0]["external"] == "Cached Batman"
