from fastapi import APIRouter, HTTPException
from database import get_db

router = APIRouter()

@router.get("/analytics")
async def get_analytics():
    db = get_db()
    if db is None:
        raise HTTPException(status_code=500, detail="Database not connected")
    
    collection = db["scan_history"]
    
    total_scans = await collection.count_documents({})
    fraud_caught = await collection.count_documents({"verdict": "Fraud"})
    
    pipeline = [
        {"$group": {"_id": "$module_name", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 1}
    ]
    most_flagged_cursor = collection.aggregate(pipeline)
    most_flagged_list = await most_flagged_cursor.to_list(length=1)
    most_flagged_module = most_flagged_list[0]["_id"] if most_flagged_list else "N/A"
    
    # We will expand these later as needed for the dashboard charts
    return {
        "total_scans": total_scans,
        "fraud_caught": fraud_caught,
        "most_flagged_module": most_flagged_module,
        "scans_over_time": [],
        "fraud_vs_safe": [],
        "fraud_distribution": []
    }
