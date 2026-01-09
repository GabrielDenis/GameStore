from fastapi import FastAPI, HTTPException
import requests
import redis
import os
import json

app = FastAPI()

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")

try:
    cache = redis.Redis(host=REDIS_HOST, port=6379, db=0, decode_responses=True)
except Exception as e:
    print(f"Warning: Redis connection failed: {e}")
    cache = None

CHEAPSHARK_URL = "https://www.cheapshark.com/api/1.0/games"

@app.get("/")
def read_root():
    return {"service": "ProductService", "Status": "online"}

@app.get("/games")
def search_games(title: str):
    cache_key = f"search:{title.lower()}"

    if cache:
        cached_data = cache.get(cache_key)
        if cached_data:
            print(f"Cache hit for '{title}'")
            return json.loads(cached_data)

    print(f"Fetching '{title}' from CheapShark")
    try:
        response = requests.get(CHEAPSHARK_URL, params={"title": title, "limit": 10})
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail="External API unreachable")

    if cache:
        cache.setex(cache_key, 60, json.dumps(data))

    return data