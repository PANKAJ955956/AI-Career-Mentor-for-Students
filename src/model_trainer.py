import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report
import joblib

# Ensure data directory exists
os.makedirs("data", exist_ok=True)

def train_placement_model(df):
    print("Training Placement Prediction Model...")
    
    # Feature Engineering
    X = pd.DataFrame()
    X['CGPA'] = df['CGPA']
    X['Skill_Count'] = df['Skills'].apply(lambda x: len([s.strip() for s in str(x).split(',') if s.strip()]))
    X['Certification_Count'] = df['Certifications'].apply(
        lambda x: 0 if str(x).strip().lower() in ['none', ''] else len([c.strip() for c in str(x).split(',') if c.strip()])
    )
    X['Project_Count'] = df['Projects'].apply(
        lambda x: 0 if str(x).strip().lower() in ['none', ''] else len([p.strip() for p in str(x).split(',') if p.strip()])
    )
    X['Internship'] = df['Internship']
    
    y = df['Placed']
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Model
    model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
    model.fit(X_train, y_train)
    
    # Evaluate
    preds = model.predict(X_test)
    accuracy = accuracy_score(y_test, preds)
    print(f"Placement Model Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, preds))
    
    # Save model
    model_path = os.path.join("data", "placement_model.joblib")
    joblib.dump(model, model_path)
    print(f"Saved placement model to: {model_path}")
    
    return model

def train_career_model(df):
    print("\nTraining Career Recommendation Model...")
    
    # We will predict 'Interested_Role' based on the 'Skills' text
    X_skills = df['Skills']
    y_role = df['Interested_Role']
    
    # Vectorize the skills text
    vectorizer = TfidfVectorizer(token_pattern=r'(?u)\b\w+\b|\b\w+\+\+\b|\b\w+\#\b')  # Custom regex to capture C++, C#
    X_vec = vectorizer.fit_transform(X_skills)
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(X_vec, y_role, test_size=0.2, random_state=42, stratify=y_role)
    
    # Model
    model = RandomForestClassifier(n_estimators=100, max_depth=12, random_state=42)
    model.fit(X_train, y_train)
    
    # Evaluate
    preds = model.predict(X_test)
    accuracy = accuracy_score(y_test, preds)
    print(f"Career Recommendation Model Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, preds))
    
    # Save model and vectorizer
    model_path = os.path.join("data", "career_model.joblib")
    vectorizer_path = os.path.join("data", "career_vectorizer.joblib")
    
    joblib.dump(model, model_path)
    joblib.dump(vectorizer, vectorizer_path)
    print(f"Saved career model to: {model_path}")
    print(f"Saved career vectorizer to: {vectorizer_path}")
    
    return model, vectorizer

def main():
    csv_path = os.path.join("data", "student_careers.csv")
    if not os.path.exists(csv_path):
        print(f"Error: Dataset {csv_path} not found. Please run dataset_generator.py first.")
        return
        
    df = pd.read_csv(csv_path)
    train_placement_model(df)
    train_career_model(df)
    print("\nAll models trained and saved successfully!")

if __name__ == "__main__":
    main()
