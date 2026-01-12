from fastapi import FastAPI, BackgroundTasks, HTTPException
from pydantic import BaseModel
import time

app = FastAPI()

class EmailRequest(BaseModel):
    email: str
    message: str