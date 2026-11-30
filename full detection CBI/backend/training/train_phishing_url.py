import pandas as pd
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

print("Training phishing_url model...")
try:
    df = pd.read_csv('datasets/url_data.csv')

    def extract_features(url):
        parsed = urlparse(url)
        domain = parsed.netloc
        return {
            "url_length": len(url),
            "num_dots": url.count("."),
            "num_hyphens": url.count("-"),
            "num_digits": sum(c.isdigit() for c in url),
            "has_ip": 1 if re.match(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$", domain) else 0,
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
    joblib.dump(model, '../models/phishing_url.joblib')
    joblib.dump(vectorizer, '../models/phishing_url_scaler.joblib')
    joblib.dump(list(feature_df.columns), '../models/phishing_url_features.joblib')

    print("Model, vectorizer, and feature list saved")
except Exception as e:
    print("Failed to train phishing_url: " + str(e))
    import traceback; traceback.print_exc()
