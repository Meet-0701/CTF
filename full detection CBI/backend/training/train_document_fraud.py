import pandas as pd
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score

print("Training document_fraud model...")
try:
    df = pd.read_csv('datasets/document_data.csv')
    
    if 'document' == 'email':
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
    print("\nTop words indicating Fraud:")
    for coef, word in top_words:
        print("  " + word + ": " + str(round(coef, 2)))
    
    os.makedirs('../models', exist_ok=True)
    joblib.dump(model, '../models/document_fraud.joblib')
    joblib.dump(vectorizer, '../models/document_fraud_scaler.joblib')
    
    print("Model and vectorizer saved to models/ folder")
except Exception as e:
    print("Failed to train document_fraud: " + str(e))
    import traceback; traceback.print_exc()
