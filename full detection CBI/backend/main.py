from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import connect_to_mongo, close_mongo_connection
from routers import analytics
from routers import url_fraud
from routers import fake_news
from routers import email_phishing
from routers import credit_card
from routers import otp_scam
from routers import job_portal
from routers import loan_app
from routers import social_media_scam
from routers import login_page
from routers import shopping_site
from routers import document_fraud
from routers import pdf_scan
from routers import zip_scan
from routers import qr_code
from routers import banking_transaction
from routers import payment_fraud
from routers import ai_image_detector
from routers import image_malware_scan
from routers import password_strength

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
    return {"message": "Welcome to the AI-Powered Multi-Fraud Detection Platform API"}

app.include_router(analytics.router, prefix="/api")
app.include_router(url_fraud.router, prefix='/api')
app.include_router(fake_news.router, prefix='/api')
app.include_router(email_phishing.router, prefix='/api')
app.include_router(credit_card.router, prefix='/api')
app.include_router(otp_scam.router, prefix='/api')
app.include_router(job_portal.router, prefix='/api')
app.include_router(loan_app.router, prefix='/api')
app.include_router(social_media_scam.router, prefix='/api')
app.include_router(login_page.router, prefix='/api')
app.include_router(shopping_site.router, prefix='/api')
app.include_router(document_fraud.router, prefix='/api')
app.include_router(pdf_scan.router, prefix='/api')
app.include_router(zip_scan.router, prefix='/api')
app.include_router(qr_code.router, prefix='/api')
app.include_router(banking_transaction.router, prefix='/api')
app.include_router(payment_fraud.router, prefix='/api')
app.include_router(ai_image_detector.router, prefix='/api')
app.include_router(image_malware_scan.router, prefix='/api')
app.include_router(password_strength.router, prefix='/api')
