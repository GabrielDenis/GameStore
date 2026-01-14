from pydantic import BaseModel
from typing import List
import datetime

class OrderItemSchema(BaseModel):
    product_title: str
    price: float
    quantity: int

    class Config:
        from_attributes = True

class OrderSchema(BaseModel):
    id: int
    user_id: int
    total_price: float
    status: str
    created_at: datetime.datetime
    items: List[OrderItemSchema] = []

    class Config:
        from_attributes = True

class OrderCreate(BaseModel):
    user_id: int
    email: str = "gabrielemidenis@gmail.com"