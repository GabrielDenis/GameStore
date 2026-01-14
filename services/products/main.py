from fastapi import FastAPI, HTTPException
import requests
import redis
import json
import os

app = FastAPI()

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
CHEAPSHARK_URL = "https://www.cheapshark.com/api/1.0/games"

try:
    cache = redis.Redis(host=REDIS_HOST, port=6379, db=0, decode_responses=True)
except redis.ConnectionError:
    cache = None

@app.get("/")
def health_check():
    return {"service": "ProductService", "Status": "online"}

@app.get("/games")
def search_games(title: str, limit: int = 60):
    cache_key = f"search:{title.lower()}:{limit}"

    if cache:
        cached_data = cache.get(cache_key)
        if cached_data:
            return json.loads(cached_data)

    try:
        response = requests.get(CHEAPSHARK_URL, params={"title": title, "limit": limit})
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail="External API unreachable")

    if cache:
        cache.setex(cache_key, 3600, json.dumps(data))

    return data