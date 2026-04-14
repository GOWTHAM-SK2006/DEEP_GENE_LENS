import json
import os
import joblib
import numpy as np
from backend.app.services.analysis import base_counts, gc_percent

class MLModelManager:
    _instance = None
    _model = None
    _vectorizer = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def load_model(self):
        if self._model is None or self._vectorizer is None:
            model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", "bin", "dna_model.joblib")
            vect_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models", "bin", "dna_vectorizer.joblib")
            
            if os.path.exists(model_path) and os.path.exists(vect_path):
                print(f"Loading ML Model from {model_path}...")
                self._model = joblib.load(model_path)
                self._vectorizer = joblib.load(vect_path)
            else:
                print("ML Model binaries not found. Falling back to toy mapping.")
        return self._model, self._vectorizer

def get_kmers(sequence, k=6):
    return [sequence[x:x+k].lower() for x in range(len(sequence) - k + 1)]

def load_rules():
    rules_path = os.path.join(os.path.dirname(__file__), "rules.json")
    if not os.path.exists(rules_path):
        return {"rules": [], "default_disclaimer": "Rules configuration missing."}
    with open(rules_path, "r") as f:
        return json.load(f)

def predict_disease_from_dna(seq: str) -> tuple[str, float, str]:
    """
    Unified Prediction Engine:
    Initializes and uses the ML Random Forest model if available.
    Falls back to the Extensible Mapping System (rules.json) if binaries are missing.
    """
    seq = (seq or "").upper()
    
    # 1. Attempt ML Inference
    manager = MLModelManager.get_instance()
    model, vectorizer = manager.load_model()
    
    if model and vectorizer:
        try:
            # Preprocess: K-mer word representation
            words = " ".join(get_kmers(seq))
            # Vectorize
            X = vectorizer.transform([words])
            # Predict
            prob = model.predict_proba(X)
            class_idx = np.argmax(prob)
            confidence = float(np.max(prob))
            
            # Map Classes (Gene Families)
            class_map = {
                0: 'G protein coupled receptors',
                1: 'Tyrosine kinase',
                2: 'Tyrosine phosphatase',
                3: 'Ion channel',
                4: 'Transcription factor',
                5: 'RNA binding protein',
                6: 'Secretory protein'
            }
            disease = class_map.get(class_idx, "Unknown Genomic Category")
            return f"Genomic Profile: {disease}", confidence, "clinical-ml-rf-v1"
        except Exception as e:
            print(f"ML Inference failed: {e}. Falling back to rules.")

    # 2. Fallback to Rules-based Mapping (Extensible System)
    data = load_rules()
    rules = data.get("rules", [])
    hits = []
    total_score = 0.0
    
    for rule in rules:
        pattern = rule.get("pattern", "").upper()
        if pattern and pattern in seq:
            hits.append(rule)
            total_score += rule.get("confidence", 0.1)

    final_confidence = min(0.95, total_score) if hits else 0.05
    if not hits:
        result = "No significant risk markers detected in the analyzed sequence"
    elif len(hits) == 1:
        result = hits[0].get("disease", "Unknown Signal")
    else:
        diseases = [h.get("disease", "Unknown") for h in hits[:2]]
        result = f"Multi-signal risk detected: {', '.join(diseases)}"
        if len(hits) > 2:
            result += f" and {len(hits) - 2} other markers"

    return result, float(final_confidence), "toy-v3-mapping"
