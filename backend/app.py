from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from extended_engine import generate_full_report

app = FastAPI(title="Astrology Numerology API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PredictionRequest(BaseModel):
    name: str
    dob: str
    mobile: str
    time_of_birth: Optional[str] = None
    today: Optional[str] = None

@app.get("/")
def home():
    return {"message": "Astrology Numerology API running"}

@app.post("/predict")
def predict(data: PredictionRequest):
    return generate_full_report(
        name=data.name,
        dob=data.dob,
        mobile=data.mobile,
        time_of_birth=data.time_of_birth,
        today_str=data.today,
    )