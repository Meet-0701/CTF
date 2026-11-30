import pandas as pd
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score

print("Training credit_card model...")
try:
    df = pd.read_csv('datasets/cc_data.csv')
    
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
    joblib.dump(model, '../models/credit_card.joblib')
    joblib.dump(scaler, '../models/credit_card_scaler.joblib')
    joblib.dump(list(X.columns), '../models/credit_card_features.joblib')
    
    print("Model, scaler, and feature list saved to models/ folder")
except Exception as e:
    print("Failed to train credit_card: " + str(e))
    import traceback; traceback.print_exc()
