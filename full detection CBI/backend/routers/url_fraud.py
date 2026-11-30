from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import joblib
import os
import re
import pandas as pd
from urllib.parse import urlparse
from scipy.sparse import hstack, csr_matrix
from datetime import datetime
from database import get_db

router = APIRouter()

MODEL_PATH = "models/phishing_url.joblib"
SCALER_PATH = "models/phishing_url_scaler.joblib"
FEATURES_PATH = "models/phishing_url_features.joblib"
model = None
vectorizer = None
feature_names = None

@router.on_event("startup")
async def load_model():
    global model, vectorizer, feature_names
    if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH) and os.path.exists(FEATURES_PATH):
        model = joblib.load(MODEL_PATH)
        vectorizer = joblib.load(SCALER_PATH)
        feature_names = joblib.load(FEATURES_PATH)
    else:
        print(f"Warning: Components for phishing_url not found.")

def extract_features(url):
    parsed = urlparse(url)
    domain = parsed.netloc
    return {{
        "url_length": len(url),
        "num_dots": url.count("."),
        "num_hyphens": url.count("-"),
        "num_digits": sum(c.isdigit() for c in url),
        "has_ip": 1 if re.match(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$", domain) else 0,
        "is_https": 1 if url.startswith("https") else 0,
        "num_subdomains": domain.count("."),
        "suspicious_tld": 1 if any(url.endswith(t) or f"{t}/" in url for t in [".tk", ".xyz", ".top", ".club", ".info", ".ru", ".cn"]) else 0,
        "has_at_symbol": 1 if "@" in url else 0,
        "path_length": len(parsed.path),
    }}

class Request(BaseModel):
    data: str

@router.post("/url-fraud")
async def analyze(req: Request):
    if model is None or vectorizer is None or feature_names is None:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    try:
        url = req.data
        feats = pd.DataFrame([extract_features(url)])[feature_names]
        text_feats = vectorizer.transform([url])
        X = hstack([csr_matrix(feats.values), text_feats])
        
        prediction = model.predict(X)[0]
        probability = model.predict_proba(X)[0][1]
        
        verdict = "Fraud" if prediction == 1 else "Safe"
        confidence = float(probability) if prediction == 1 else float(1 - probability)
        
        result = {{
            "verdict": verdict,
            "confidence": confidence,
            "reasons": ["Detected advanced phishing patterns" if verdict == "Fraud" else "No suspicious URL patterns found"]
        }}
        
        db = get_db()
        if db is not None:
            await db["scan_history"].insert_one({{
                "module_name": "Fraud Link Detection",
                "input_data": req.data[:100],
                "verdict": verdict,
                "confidence": confidence,
                "reasons": result["reasons"],
                "timestamp": datetime.utcnow()
            }})
            
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
