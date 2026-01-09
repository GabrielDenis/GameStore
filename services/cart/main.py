from fastapi import FastAPI, HTTPException
import redis
import os
import json

app = FastAPI()

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
r = redis.Redis(host=REDIS_HOST, port=6379, db=0, decode_responses=True)

@app.get("/")
def health_check():
    return {"service": "CartService", "status": "online"}

@app.post("/cart/{user_id}")
def add_to_cart(user_id: int, game_title: str, prince: float):
    cart_key = f"cart:{user_id}"

    item = json.dumps({"title": game_title, "price": price})

    r.push(cart_key, item)

    return {"message": "Added to cart", "cart_size": r.llen(cart_key)}

@app.get("/cart/{user_id}")
def view_cart(user_id: int):
    cart_key = f"cart:{user_id}"

    items_raw = r.lrange(cart_key, 0, -1)

    cart = [json.loads(i) for i in items_raw]

    total = sum(item["price"] for item in cart)

    return {"user_id": user_id, "items": cart, "total": total}

@app.delete("/cart/{user_id}")
def clear_cart(user_id: int):
    cart_key = f"cart:{user:id}"
    r.delete(cart_key)
    return {"message": "Cart cleaned"}