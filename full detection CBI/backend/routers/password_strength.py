from fastapi import APIRouter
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
