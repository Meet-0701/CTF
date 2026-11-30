from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import joblib
import os
import json
import pandas as pd
from datetime import datetime
from database import get_db

router = APIRouter()

MODEL_PATH = "models/credit_card.joblib"
SCALER_PATH = "models/credit_card_scaler.joblib"
FEATURES_PATH = "models/credit_card_features.joblib"
model = None
scaler = None
feature_order = None

@router.on_event("startup")
async def load_model():
    global model, scaler, feature_order
    if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH) and os.path.exists(FEATURES_PATH):
        model = joblib.load(MODEL_PATH)
        scaler = joblib.load(SCALER_PATH)
        feature_order = joblib.load(FEATURES_PATH)
    else:
        print(f"Warning: Model, scaler, or features for credit_card not found.")

class Request(BaseModel):
    data: str

@router.post("/credit-card")
async def analyze(req: Request):
    if model is None or scaler is None or feature_order is None:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    try:
        # Assuming frontend passes a JSON string for tabular data
        new_transaction = json.loads(req.data)
        X_new = pd.DataFrame([new_transaction])[feature_order]
        X_new_scaled = scaler.transform(X_new)
        
        prediction = model.predict(X_new_scaled)[0]
        probability = model.predict_proba(X_new_scaled)[0][1]
        
        verdict = "Fraud" if prediction == 1 else "Safe"
        confidence = float(probability) if prediction == 1 else float(1 - probability)
        
        result = {{
            "verdict": verdict,
            "confidence": confidence,
            "reasons": ["Anomaly detected in transaction pattern" if verdict == "Fraud" else "Transaction appears normal"]
        }}
        
        db = get_db()
        if db is not None:
            await db["scan_history"].insert_one({{
                "module_name": "Credit Card Fraud Detection",
                "input_data": req.data[:100],
                "verdict": verdict,
                "confidence": confidence,
                "reasons": result["reasons"],
                "timestamp": datetime.utcnow()
            }})
            
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
