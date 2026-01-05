
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from twilio.rest import Client
from dotenv import load_dotenv

load_dotenv()
app = FastAPI()

# 1. Enable CORS (Allowing requests from your frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Twilio Credentials
ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
FROM_NUMBER = os.getenv("TWILIO_FROM_NUMBER") 
# The URL that returns TwiML instructions when the user picks up
TWIML_URL = "https://twiolio-customer-support.onrender.com/voice/answer" 

class CallRequest(BaseModel):
    to_number: str

@app.post("/outbound-call")
async def make_outbound_call(request: CallRequest):
    if not ACCOUNT_SID or not AUTH_TOKEN:
        raise HTTPException(status_code=500, detail="Twilio credentials not configured.")

    try:
        client = Client(ACCOUNT_SID, AUTH_TOKEN)
        
        # Initiate the call
        call = client.calls.create(
            from_=FROM_NUMBER,
            to=request.to_number,
            url=TWIML_URL,
            method="POST"
        )
        
        return {
            "success": True, 
            "message": "Call initiated successfully", 
            "call_sid": call.sid
        }
    except Exception as e:
        print(f"Twilio Error: {e}")
        raise HTTPException(status_code=400, detail=str(e))