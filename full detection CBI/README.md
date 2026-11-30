# AI-Powered Multi-Fraud Detection Platform

A full-stack platform for detecting 19 different types of fraud using Machine Learning.

## Features
- **Frontend**: React, Vite, TailwindCSS, Recharts. Multi-page dashboard.
- **Backend**: Python FastAPI, 19 ML models (`scikit-learn`, `xgboost`).
- **Database**: MongoDB Atlas for scan history and analytics.

## Prerequisites

**1. System-level installs (required before anything else):**
- **Python 3.10+** and `pip`
- **Node.js v18+** (includes npm)
- **Tesseract OCR** (Required for Fake Document Detection)
  - Windows: Download installer from official Tesseract-OCR GitHub releases.
  - Mac: `brew install tesseract`
  - Linux: `sudo apt install tesseract-ocr`
- **ZBar** (Required for QR Code Detection)
  - Windows: Bundled DLL instructions in pyzbar docs.
  - Mac: `brew install zbar`
  - Linux: `sudo apt install libzbar0`

**2. MongoDB Atlas Setup:**
1. Create a free MongoDB Atlas cluster (M0 tier).
2. Whitelist IP `0.0.0.0/0` in Network Access.
3. Create a Database User.
4. Copy the connection string.
5. Create a `.env` file in the `backend/` directory using `backend/.env.template` as a guide.

## Installation & Setup

### Backend Setup
```bash
cd backend
python -m venv venv
# Activate the virtual environment
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Generate synthetic data and train all models (This might take a few minutes)
python training/train_all.py

# Run the FastAPI server
uvicorn main:app --reload --port 8000
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## Deployment
- **Backend**: Includes `Dockerfile` and `render.yaml` for deployment on Render.com. Ensure the `MONGODB_URI` environment variable is set.
- **Frontend**: Can be deployed on Vercel or Netlify.
