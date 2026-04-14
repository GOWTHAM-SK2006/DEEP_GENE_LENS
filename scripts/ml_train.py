import pandas as pd
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

# Paths
INPUT_CLEAN = "data/processed/training_data.csv"
MODEL_DIR = "backend/app/models/bin"
MODEL_PATH = os.path.join(MODEL_DIR, "dna_model.joblib")
VECT_PATH = os.path.join(MODEL_DIR, "dna_vectorizer.joblib")

def train_genomic_model():
    print("Loading preprocessed genomic data...")
    if not os.path.exists(INPUT_CLEAN):
        print(f"Error: {INPUT_CLEAN} not found. Run dataset_prepare.py first.")
        return

    df = pd.read_csv(INPUT_CLEAN)
    
    # Clean data (ensure no NaN in words)
    df = df.dropna(subset=['words'])
    print(f"Loaded {len(df)} cleaned samples.")

    # 1. Prepare features (X) and labels (y)
    X_raw = df['words']
    y = df['class']
    
    # 2. Vectorization (CountVectorizer)
    print("Vectorizing K-mer representations...")
    cv = CountVectorizer(ngram_range=(4,4))
    X = cv.fit_transform(X_raw)
    
    # 3. Train/Test Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)
    
    # 4. Train Random Forest Classifier
    print(f"Training Random Forest model on {X_train.shape[0]} samples...")
    classifier = RandomForestClassifier(n_estimators=100, criterion='entropy', random_state=42)
    classifier.fit(X_train, y_train)
    
    # 5. Evaluate
    print("Evaluating model performance...")
    y_pred = classifier.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"\n✅ Training Complete!")
    print(f"Overall Accuracy: {accuracy * 100:.2f}%")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    # 6. Save Model Binaries
    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(classifier, MODEL_PATH)
    joblib.dump(cv, VECT_PATH)
    print(f"\nModel saved to: {MODEL_PATH}")
    print(f"Vectorizer saved to: {VECT_PATH}")

if __name__ == "__main__":
    train_genomic_model()
