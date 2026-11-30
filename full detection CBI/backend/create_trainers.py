# -*- coding: utf-8 -*-
import os

template_tabular = """import pandas as pd
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score

print("Training {model_name} model...")
try:
    df = pd.read_csv('datasets/{dataset_name}_data.csv')
    
    X = df.drop(columns=["Class"])
    y = df["Class"]
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train_scaled, y_train)
    
    y_pred = model.predict(X_test_scaled)
    y_proba = model.predict_proba(X_test_scaled)[:, 1]
    
    print("=== Classification Report ===")
    print(classification_report(y_test, y_pred, target_names=["Safe", "Fraud"]))
    print("=== Confusion Matrix ===")
    print(confusion_matrix(y_test, y_pred))
    print("ROC-AUC Score: " + str(round(roc_auc_score(y_test, y_proba), 4)))
    
    os.makedirs('../models', exist_ok=True)
    joblib.dump(model, '../models/{model_name}.joblib')
    joblib.dump(scaler, '../models/{model_name}_scaler.joblib')
    joblib.dump(list(X.columns), '../models/{model_name}_features.joblib')
    
    print("Model, scaler, and feature list saved to models/ folder")
except Exception as e:
    print("Failed to train {model_name}: " + str(e))
    import traceback; traceback.print_exc()
"""

template_text = """import pandas as pd
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score

print("Training {model_name} model...")
try:
    df = pd.read_csv('datasets/{dataset_name}_data.csv')
    
    if '{dataset_name}' == 'email':
        X = df['body']
    else:
        X = df['text']
        
    y = df['label']
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=1000, stop_words="english")
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)
    
    model = LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)
    model.fit(X_train_vec, y_train)
    
    y_pred = model.predict(X_test_vec)
    y_proba = model.predict_proba(X_test_vec)[:, 1]
    
    print("=== Classification Report ===")
    print(classification_report(y_test, y_pred, target_names=["Safe", "Fraud"]))
    print("=== Confusion Matrix ===")
    print(confusion_matrix(y_test, y_pred))
    print("ROC-AUC Score: " + str(round(roc_auc_score(y_test, y_proba), 4)))
    
    feature_names = vectorizer.get_feature_names_out()
    coefs = model.coef_[0]
    top_words = sorted(zip(coefs, feature_names), reverse=True)[:10]
    print("\\nTop words indicating Fraud:")
    for coef, word in top_words:
        print("  " + word + ": " + str(round(coef, 2)))
    
    os.makedirs('../models', exist_ok=True)
    joblib.dump(model, '../models/{model_name}.joblib')
    joblib.dump(vectorizer, '../models/{model_name}_scaler.joblib')
    
    print("Model and vectorizer saved to models/ folder")
except Exception as e:
    print("Failed to train {model_name}: " + str(e))
    import traceback; traceback.print_exc()
"""

template_phishing = """import pandas as pd
import numpy as np
import re
import joblib
import os
from urllib.parse import urlparse
from scipy.sparse import hstack, csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score

print("Training {model_name} model...")
try:
    df = pd.read_csv('datasets/{dataset_name}_data.csv')

    def extract_features(url):
        parsed = urlparse(url)
        domain = parsed.netloc
        return {
            "url_length": len(url),
            "num_dots": url.count("."),
            "num_hyphens": url.count("-"),
            "num_digits": sum(c.isdigit() for c in url),
            "has_ip": 1 if re.match(r"^\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}$", domain) else 0,
            "is_https": 1 if url.startswith("https") else 0,
            "num_subdomains": domain.count("."),
            "suspicious_tld": 1 if any(url.endswith(t) or (t + "/") in url for t in [".tk", ".xyz", ".top", ".club", ".info", ".ru", ".cn"]) else 0,
            "has_at_symbol": 1 if "@" in url else 0,
            "path_length": len(parsed.path),
        }

    feature_df = pd.DataFrame([extract_features(u) for u in df["url"]])

    vectorizer = TfidfVectorizer(analyzer="char", ngram_range=(2, 4), max_features=500)
    X_text = vectorizer.fit_transform(df["url"])

    X_combined = hstack([csr_matrix(feature_df.values), X_text])
    y = df["label"]

    X_train, X_test, y_train, y_test = train_test_split(
        X_combined, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(n_estimators=200, max_depth=15, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]
    print("=== Classification Report ===")
    print(classification_report(y_test, y_pred, target_names=["Safe", "Phishing"]))
    print("=== Confusion Matrix ===")
    print(confusion_matrix(y_test, y_pred))
    print("ROC-AUC Score: " + str(round(roc_auc_score(y_test, y_proba), 4)))

    os.makedirs('../models', exist_ok=True)
    joblib.dump(model, '../models/{model_name}.joblib')
    joblib.dump(vectorizer, '../models/{model_name}_scaler.joblib')
    joblib.dump(list(feature_df.columns), '../models/{model_name}_features.joblib')

    print("Model, vectorizer, and feature list saved")
except Exception as e:
    print("Failed to train {model_name}: " + str(e))
    import traceback; traceback.print_exc()
"""

template_fake_news = """import pandas as pd
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score

print("Training {model_name} model...")
try:
    df = pd.read_csv('datasets/{dataset_name}_data.csv')
    
    if 'title' in df.columns and 'text' in df.columns:
        X = df['title'] + " " + df['text']
    else:
        X = df['text']
        
    y = df['label']
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=1500, stop_words="english")
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)
    
    base_model = SGDClassifier(loss='hinge', penalty=None, max_iter=1000, random_state=42)
    model = CalibratedClassifierCV(base_model, cv=3)
    model.fit(X_train_vec, y_train)
    
    y_pred = model.predict(X_test_vec)
    y_proba = model.predict_proba(X_test_vec)[:, 1]
    
    print("=== Classification Report ===")
    print(classification_report(y_test, y_pred, target_names=["Real", "Fake"]))
    print("=== Confusion Matrix ===")
    print(confusion_matrix(y_test, y_pred))
    print("ROC-AUC Score: " + str(round(roc_auc_score(y_test, y_proba), 4)))
    
    os.makedirs('../models', exist_ok=True)
    joblib.dump(model, '../models/{model_name}.joblib')
    joblib.dump(vectorizer, '../models/{model_name}_scaler.joblib')
    
    print("Model and vectorizer saved to models/ folder")
except Exception as e:
    print("Failed to train {model_name}: " + str(e))
    import traceback; traceback.print_exc()
"""

models = {
    "train_phishing_url.py": ("phishing_url", "url", "phishing"),
    "train_fake_news.py": ("fake_news", "news", "fakenews"),
    "train_email_phishing.py": ("email_phishing", "email", "text"),
    "train_credit_card_fraud.py": ("credit_card", "cc", "tabular"),
    "train_otp_scam.py": ("otp_scam", "otp", "text"),
    "train_job_portal.py": ("job_portal", "job", "text"),
    "train_loan_app.py": ("loan_app", "loan", "text"),
    "train_social_media_scam.py": ("social_media", "social", "text"),
    "train_login_page.py": ("login_page", "login", "text"),
    "train_shopping_site.py": ("shopping_site", "shopping", "text"),
    "train_document_fraud.py": ("document_fraud", "document", "text"),
    "train_pdf_scam.py": ("pdf_scam", "pdf", "text"),
    "train_zip_scam.py": ("zip_scam", "zip", "text"),
    "train_qr_code.py": ("qr_code", "qr", "text"),
    "train_banking_transaction.py": ("banking", "banking", "tabular"),
    "train_payment_fraud.py": ("payment", "payment", "tabular"),
    "train_ai_image.py": ("ai_image", "ai_image", "text"),
    "train_image_malware.py": ("image_malware", "image_malware", "text"),
}

os.makedirs('training', exist_ok=True)
train_all_scripts = []

for filename, (model_name, dataset_name, m_type) in models.items():
    if m_type == "tabular":
        content = template_tabular
    elif m_type == "phishing":
        content = template_phishing
    elif m_type == "fakenews":
        content = template_fake_news
    else:
        content = template_text
    content = content.replace("{model_name}", model_name).replace("{dataset_name}", dataset_name)
    with open(f"training/{filename}", "w", encoding="utf-8") as f:
        f.write(content)
    train_all_scripts.append(f'    "{filename}",\n')

# update train_all.py
train_all_content = f'''import os
import subprocess
import sys

scripts = [
    "generate_datasets.py",
{"".join(train_all_scripts)}]

os.chdir(os.path.dirname(os.path.abspath(__file__)))

for script in scripts:
    print(f"Running {{script}}...")
    try:
        subprocess.run([sys.executable, f"training/{{script}}"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error running {{script}}: {{e}}")
        sys.exit(1)

print("All training scripts completed successfully.")
'''
with open("train_all.py", "w", encoding="utf-8") as f:
    f.write(train_all_content)
    
print("Created all training scripts.")
