from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
import requests
import json
import models, schemas, database

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI()

import os

CART_SERVICE_URL = os.getenv("CART_SERVICE_URL", "http://cart:8000")
PAYMENT_SERVICE_URL = os.getenv("PAYMENT_SERVICE_URL", "http://payment:8000")
NOTIFICATION_SERVICE_URL = os.getenv("NOTIFICATION_SERVICE_URL", "http://notifications:8000") 

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/orders", response_model=schemas.OrderSchema)
def create_order(order_data: schemas.OrderCreate, db: Session = Depends(get_db)):
    user_id = order_data.user_id

    cart_response = requests.get(f"{CART_SERVICE_URL}/cart/{user_id}")
    if cart_response.status_code != 200:
        raise HTTPException(status_code=400, detail="Could not retrieve cart")

    cart_data = cart_response.json()
    items = cart_data.get("items", [])
    total_price = cart_data.get("total", 0.0)

    if not items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    payment_payload = {
        "order_id": user_id,
        "amount": total_price,
        "currency": "usd",
        "token": "tok_visa"
    }

    payment_response = requests.post(f"{PAYMENT_SERVICE_URL}/pay", json=payment_payload)

    if payment_response.status_code != 200:
        raise HTTPException(status_code=400, detail="Payment Failed: " + payment_response.text)

    db_order = models.Order(user_id=user_id, total_price=total_price)
    db.add(db_order)
    db.commit()
    db.refresh(db_order)

    for item in items:
        db_item = models.OrderItem(
            order_id=db_order.id,
            product_title=item["title"],
            price=item["price"],
            quantity=1
        )
        db.add(db_item)

    db.commit()
    db.refresh(db_order)

    try:
        request.post(
            f"{NOTIFICATION_SERVICE_URL}/send-email",
            json={
                "email": "gabrielemidenis@gmail.com",
                "message": f"Order #{db.order_id} Confirmed. Total: ${total_price}"
            }
        )
    except Exception as e:
        print(f"Failed to send notification: {e}")

    requests.delete(f"{CART_SERVICE_URL}/cart/{user_id}")
    
    return db_order