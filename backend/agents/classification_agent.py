"""
Classification Agent
Uses trained Scikit-learn TF-IDF + SVM model
to classify IT ticket into category
"""

import joblib
import os
import numpy as np
from typing import Dict
import logging

logger = logging.getLogger(__name__)


class ClassificationAgent:
    CATEGORIES = ["Network", "Software", "Hardware", "Access", "Security"]

    def __init__(self):
        self.model = None
        self.vectorizer = None
        self._load_models()

    def _load_models(self):
        # Try multiple paths to find the model files
        possible_paths = [
            os.getenv("MODEL_PATH", ""),
            "backend/ml_models/saved",
            "ml_models/saved",
            "/app/ml_models/saved",
            os.path.join(os.path.dirname(__file__), "..", "ml_models", "saved")
        ]
        
        model_path = None
        for path in possible_paths:
            if path and os.path.exists(path):
                cat_model_file = os.path.join(path, "category_classifier.joblib")
                if os.path.exists(cat_model_file):
                    model_path = path
                    logger.info(f"Found model files in: {path}")
                    break
        
        if not model_path:
            logger.warning("Model files not found in any expected location")
            self.model = None
            self.vectorizer = None
            return
        
        cat_model_file = os.path.join(model_path, "category_classifier.joblib")
        cat_vectorizer_file = os.path.join(model_path, "category_vectorizer.joblib")

        try:
            if os.path.exists(cat_model_file) and os.path.exists(cat_vectorizer_file):
                self.model = joblib.load(cat_model_file)
                self.vectorizer = joblib.load(cat_vectorizer_file)
                logger.info("✅ Category SVM model loaded successfully")
                logger.info(f"   Model type: {type(self.model).__name__}")
            else:
                logger.warning("Model files not found, using keyword fallback")
                self.model = None
                self.vectorizer = None
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            self.model = None
            self.vectorizer = None

    def _rule_based_classify(self, text: str) -> Dict:
        """Fallback rule-based classifier when no trained model exists."""
        text_lower = text.lower()
        rules = {
            "Network": ["vpn", "wifi", "internet", "network", "connection", "bandwidth", "dns", "firewall", "ip", "ping"],
            "Software": ["software", "application", "app", "install", "update", "crash", "error", "bug", "license", "office"],
            "Hardware": ["laptop", "computer", "printer", "keyboard", "mouse", "monitor", "screen", "battery", "disk", "cpu"],
            "Access": ["password", "login", "access", "permission", "account", "locked", "reset", "credentials", "auth"],
            "Security": ["virus", "malware", "phishing", "hack", "breach", "security", "ransomware", "suspicious", "threat"],
        }

        scores = {}
        for category, keywords in rules.items():
            scores[category] = sum(1 for kw in keywords if kw in text_lower)

        best_category = max(scores, key=scores.get)
        total = sum(scores.values()) or 1
        confidence = scores[best_category] / total

        return {
            "category": best_category, 
            "confidence": min(confidence + 0.3, 0.95),
            "method": "keyword_fallback"
        }

    def run(self, ticket_text: str) -> Dict:
        if self.model and self.vectorizer:
            try:
                features = self.vectorizer.transform([ticket_text])
                prediction = self.model.predict(features)[0]
                probas = self.model.predict_proba(features)[0]
                confidence = float(np.max(probas))
                return {
                    "category": str(prediction), 
                    "confidence": confidence,
                    "method": "svm_model",
                    "model_type": type(self.model).__name__
                }
            except Exception as e:
                logger.error(f"Error in SVM prediction: {e}")
                pass

        return self._rule_based_classify(ticket_text)


# Made with Bob
