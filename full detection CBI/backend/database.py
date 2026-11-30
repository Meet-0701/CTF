import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
DB_NAME = os.getenv("DB_NAME", "fraud_detection_platform")

client = None
db = None

async def connect_to_mongo():
    global client, db
    if MONGODB_URI:
        client = AsyncIOMotorClient(MONGODB_URI)
        db = client[DB_NAME]
        print("Connected to MongoDB Atlas")
    else:
        print("WARNING: MONGODB_URI not found. Please set it in .env")

async def close_mongo_connection():
    global client
    if client:
        client.close()
        print("Closed MongoDB connection")

def get_db():
    return db
