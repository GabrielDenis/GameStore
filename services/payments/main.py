from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import stripe
import os

app = FastAPI()

stripe.api_key = os.getenv("STRIPE_API_KEY", "sk_test_123")
stripe.api_base = os.getenv("STRIPE_API_BASE", "http://stripe-mock:12111")

class PaymentRequest(BaseModel):
    order_id: int
    amount: float
    currency: str = "usd"
    token: str = "tok_visa"

@app.post("/pay")
def process_payment(payment: PaymentRequest):
        try:
            if payment.token == "tok_chargeDeclined":
                raise stripe.error.CardError("Your card was declined.", param="token", code="card_declined")

            charge = stripe.Charge.create(
                amount=int(payment.amount * 100),
                currency=payment.currency,
                source=payment.token,
                description=(f"Payment for Order {payment.order_id}")
            )

            return {
                "status": "approved",
                "transaction_id": charge.id,
                "order_id": payment.order_id,
                "provider": "Stripe"
            }
        except stripe.error.CardError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def health_check():
    return {"status": "Payment Service Online", "mode": "Stripe Mock"}       