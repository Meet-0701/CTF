from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import joblib
import os
from datetime import datetime
from database import get_db

router = APIRouter()

MODEL_PATH = "models/email_phishing.joblib"
SCALER_PATH = "models/email_phishing_scaler.joblib"
model = None
vectorizer = None

@router.on_event("startup")
async def load_model():
    global model, vectorizer
    if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
        model = joblib.load(MODEL_PATH)
        vectorizer = joblib.load(SCALER_PATH)
    else:
        print(f"Warning: Model or vectorizer for email_phishing not found.")

class Request(BaseModel):
    data: str

@router.post("/email-phishing")
async def analyze(req: Request):
    if model is None or vectorizer is None:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    try:
        X_new_scaled = vectorizer.transform([req.data])
        prediction = model.predict(X_new_scaled)[0]
        probability = model.predict_proba(X_new_scaled)[0][1]
        
        verdict = "Fraud" if prediction == 1 else "Safe"
        confidence = float(probability) if prediction == 1 else float(1 - probability)
        
        result = {{
            "verdict": verdict,
            "confidence": confidence,
            "reasons": ["High fraud probability detected" if verdict == "Fraud" else "No suspicious text patterns found"]
        }}
        
        db = get_db()
        if db is not None:
            await db["scan_history"].insert_one({{
                "module_name": "AI Email Phishing Detection",
                "input_data": req.data[:100],
                "verdict": verdict,
                "confidence": confidence,
                "reasons": result["reasons"],
                "timestamp": datetime.utcnow()
            }})
            
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
