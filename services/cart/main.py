from fastapi import FastAPI, HTTPException
import redis
import json
import os

app = FastAPI()

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
r = redis.Redis(host=REDIS_HOST, port=6379, db=1, decode_responses=True)

@app.get("/")
def health_check():
    return {"service": "CartService", "status": "online"}

@app.post("/cart/{user_id}")
def add_to_cart(user_id: int, game_title: str, price: float):
    item = {"title": game_title, "price": price}
    r.rpush(f"cart:{user_id}", json.dumps(item))
    return {"message": "Item added to cart", "cart": get_cart(user_id)}

@app.get("/cart/{user_id}")
def get_cart(user_id: int):
    items = r.lrange(f"cart:{user_id}", 0, -1)
    cart_items = [json.loads(i) for i in items]
    return {"user_id": user_id, "items": cart_items}

@app.delete("/cart/{user_id}")
def clear_cart(user_id: int):
    r.delete(f"cart:{user_id}")
    return {"message": "Cart cleared"}