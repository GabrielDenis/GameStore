from fastapi import FastAPI, BackgroundTasks, HTTPException
from pydantic import BaseModel
import os
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

app = FastAPI()

SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "test@example.com")

class EmailRequest(BaseModel):
    email: str
    message: str

def send_real_email(to_email: str, content: str):
    if not SENDGRID_API_KEY or "SG." not in SENDGRID_API_KEY:
        print("SENDGRID_API_KEY missing or invalid. Skipping send.")
        return

    message = Mail(
        from_email=SENDER_EMAIL,
        to_emails=to_email,
        subject='Update from GameStore',
        html_content=f"<strong>{content}</strong>"
    )

    try:
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        response = sg.send(message)
        print(f"Email sent to {to_email}. Status code:{response.status_code}")
    except Exception as e:
        print(f"Failed to send email via SendGrid: {str(e)}")

@app.post("/send-email")
def send_email(request: EmailRequest, background_tasks: BackgroundTasks):
    background_tasks.add_task(send_real_email, request.email, request.message)
    return {"status": "Email queued", "recipient": request.email}

@app.get("/")
def health_check():
    return {"service": "Notification Service", "status": "Online"}