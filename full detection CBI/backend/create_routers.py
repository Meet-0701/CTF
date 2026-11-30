import os

template_text = """from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import joblib
import os
from datetime import datetime
from database import get_db

router = APIRouter()

MODEL_PATH = "models/{model_name}.joblib"
SCALER_PATH = "models/{model_name}_scaler.joblib"
model = None
vectorizer = None

@router.on_event("startup")
async def load_model():
    global model, vectorizer
    if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
        model = joblib.load(MODEL_PATH)
        vectorizer = joblib.load(SCALER_PATH)
    else:
        print(f"Warning: Model or vectorizer for {model_name} not found.")

class Request(BaseModel):
    data: str

@router.post("/{endpoint}")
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
                "module_name": "{module_name}",
                "input_data": req.data[:100],
                "verdict": verdict,
                "confidence": confidence,
                "reasons": result["reasons"],
                "timestamp": datetime.utcnow()
            }})
            
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
"""

template_tabular = """from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import joblib
import os
import json
import pandas as pd
from datetime import datetime
from database import get_db

router = APIRouter()

MODEL_PATH = "models/{model_name}.joblib"
SCALER_PATH = "models/{model_name}_scaler.joblib"
FEATURES_PATH = "models/{model_name}_features.joblib"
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
        print(f"Warning: Model, scaler, or features for {model_name} not found.")

class Request(BaseModel):
    data: str

@router.post("/{endpoint}")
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
                "module_name": "{module_name}",
                "input_data": req.data[:100],
                "verdict": verdict,
                "confidence": confidence,
                "reasons": result["reasons"],
                "timestamp": datetime.utcnow()
            }})
            
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
"""

template_phishing_router = """from fastapi import APIRouter, HTTPException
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

MODEL_PATH = "models/{model_name}.joblib"
SCALER_PATH = "models/{model_name}_scaler.joblib"
FEATURES_PATH = "models/{model_name}_features.joblib"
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
        print(f"Warning: Components for {model_name} not found.")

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

@router.post("/{endpoint}")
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
                "module_name": "{module_name}",
                "input_data": req.data[:100],
                "verdict": verdict,
                "confidence": confidence,
                "reasons": result["reasons"],
                "timestamp": datetime.utcnow()
            }})
            
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
"""

routers = {
    "url_fraud.py": ("phishing_url", "url-fraud", "Fraud Link Detection", "phishing"),
    "fake_news.py": ("fake_news", "fake-news", "Fake News Detection", "text"),
    "email_phishing.py": ("email_phishing", "email-phishing", "AI Email Phishing Detection", "text"),
    "credit_card.py": ("credit_card", "credit-card", "Credit Card Fraud Detection", "tabular"),
    "otp_scam.py": ("otp_scam", "otp-scam", "OTP Scam Detection", "text"),
    "job_portal.py": ("job_portal", "job-portal", "Fake Job Portal Detection", "text"),
    "loan_app.py": ("loan_app", "loan-app", "Fake Loan App Detection", "text"),
    "social_media_scam.py": ("social_media", "social-media", "Social Media Scam Detection", "text"),
    "login_page.py": ("login_page", "login-page", "Fake Login Page Detection", "text"),
    "shopping_site.py": ("shopping_site", "shopping-site", "Fake Shopping Website Detector", "text"),
    "document_fraud.py": ("document_fraud", "document-fraud", "Fake Document Detection", "text"),
    "pdf_scan.py": ("pdf_scam", "pdf-scan", "PDF Scam Detection", "text"),
    "zip_scan.py": ("zip_scam", "zip-scan", "ZIP File Scam Detection", "text"),
    "qr_code.py": ("qr_code", "qr-code", "Fake QR Code Detection", "text"),
    "banking_transaction.py": ("banking", "banking-transaction", "Banking Transaction Fraud Detection", "tabular"),
    "payment_fraud.py": ("payment", "payment-fraud", "Online Payment Fraud Detection", "tabular"),
    "ai_image_detector.py": ("ai_image", "ai-image", "AI-Generated Image Detection", "text"),
    "image_malware_scan.py": ("image_malware", "image-malware", "Malware-in-Image Detection", "text"),
}

os.makedirs("routers", exist_ok=True)
router_imports = []
app_includes = []

for filename, (model_name, endpoint, module_name, m_type) in routers.items():
    if m_type == "tabular":
        content = template_tabular
    elif m_type == "phishing":
        content = template_phishing_router
    else:
        content = template_text
    content = content.replace("{model_name}", model_name).replace("{endpoint}", endpoint).replace("{module_name}", module_name)
    with open(f"routers/{filename}", "w", encoding="utf-8") as f:
        f.write(content)
    module = filename[:-3]
    router_imports.append(f"from routers import {module}")
    app_includes.append(f"app.include_router({module}.router, prefix='/api')")

password_content = """from fastapi import APIRouter
from pydantic import BaseModel
from datetime import datetime
from database import get_db

router = APIRouter()

class Request(BaseModel):
    data: str

@router.post("/password-strength")
async def analyze(req: Request):
    pwd = req.data
    length = len(pwd)
    score = 0
    if length > 8: score += 1
    if any(c.isupper() for c in pwd): score += 1
    if any(c.islower() for c in pwd): score += 1
    if any(c.isdigit() for c in pwd): score += 1
    if any(not c.isalnum() for c in pwd): score += 1
    
    if score < 3:
        verdict = "Fraud"
    elif score < 5:
        verdict = "Suspicious"
    else:
        verdict = "Safe"
        
    confidence = score / 5.0
    
    result = {
        "verdict": verdict,
        "confidence": confidence,
        "reasons": [f"Password length: {length}", f"Complexity score: {score}/5"]
    }
    
    db = get_db()
    if db is not None:
        await db["scan_history"].insert_one({
            "module_name": "Password Strength Checker",
            "input_data": "*" * length,
            "verdict": verdict,
            "confidence": confidence,
            "reasons": result["reasons"],
            "timestamp": datetime.utcnow()
        })
        
    return result
"""
with open("routers/password_strength.py", "w", encoding="utf-8") as f:
    f.write(password_content)

router_imports.append("from routers import password_strength")
app_includes.append("app.include_router(password_strength.router, prefix='/api')")

main_content = f"""from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import connect_to_mongo, close_mongo_connection
from routers import analytics
{chr(10).join(router_imports)}

app = FastAPI(title="Multi-Fraud Detection Platform")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_db_client():
    await connect_to_mongo()

@app.on_event("shutdown")
async def shutdown_db_client():
    await close_mongo_connection()

@app.get("/")
def read_root():
    return {{"message": "Welcome to the AI-Powered Multi-Fraud Detection Platform API"}}

app.include_router(analytics.router, prefix="/api")
{chr(10).join(app_includes)}
"""
with open("main.py", "w", encoding="utf-8") as f:
    f.write(main_content)

print("Created all routers and updated main.py")
