import pandas as pd
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score

print("Training fake_news model...")
try:
    df = pd.read_csv('datasets/news_data.csv')
    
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
    joblib.dump(model, '../models/fake_news.joblib')
    joblib.dump(vectorizer, '../models/fake_news_scaler.joblib')
    
    print("Model and vectorizer saved to models/ folder")
except Exception as e:
    print("Failed to train fake_news: " + str(e))
    import traceback; traceback.print_exc()
