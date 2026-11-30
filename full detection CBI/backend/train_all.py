import os
import subprocess
import sys

scripts = [
    "generate_datasets.py",
    "train_phishing_url.py",
    "train_fake_news.py",
    "train_email_phishing.py",
    "train_credit_card_fraud.py",
    "train_otp_scam.py",
    "train_job_portal.py",
    "train_loan_app.py",
    "train_social_media_scam.py",
    "train_login_page.py",
    "train_shopping_site.py",
    "train_document_fraud.py",
    "train_pdf_scam.py",
    "train_zip_scam.py",
    "train_qr_code.py",
    "train_banking_transaction.py",
    "train_payment_fraud.py",
    "train_ai_image.py",
    "train_image_malware.py",
]

os.chdir(os.path.dirname(os.path.abspath(__file__)))

for script in scripts:
    print(f"Running {script}...")
    try:
        subprocess.run([sys.executable, f"training/{script}"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error running {script}: {e}")
        sys.exit(1)

print("All training scripts completed successfully.")
