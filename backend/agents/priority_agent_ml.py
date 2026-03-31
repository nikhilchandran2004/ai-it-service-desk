"""
ML-Based Priority Classification Agent
Uses Random Forest classifier trained on IT ticket urgency patterns
Combines text features with sentiment and urgency indicators
"""

import joblib
import os
import numpy as np
from typing import Dict
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
import logging

logger = logging.getLogger(__name__)


class MLPriorityAgent:
    """
    ML-based priority classification using Random Forest
    Trained on IT ticket patterns with urgency indicators
    """
    
    PRIORITY_LEVELS = ["Low", "Medium", "High", "Critical"]
    
    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.model_loaded = False
        self._load_or_create_model()
    
    def _load_or_create_model(self):
        """Load existing model or create a new one"""
        model_path = os.getenv("MODEL_PATH", "backend/ml_models/saved")
        priority_model_file = os.path.join(model_path, "priority_classifier.joblib")
        priority_vectorizer_file = os.path.join(model_path, "priority_vectorizer.joblib")
        
        if os.path.exists(priority_model_file) and os.path.exists(priority_vectorizer_file):
            try:
                self.model = joblib.load(priority_model_file)
                self.vectorizer = joblib.load(priority_vectorizer_file)
                self.model_loaded = True
                logger.info("✅ Priority ML model loaded successfully")
            except Exception as e:
                logger.error(f"❌ Failed to load priority model: {e}")
                self._create_default_model()
        else:
            logger.info("📦 Creating default priority model...")
            self._create_default_model()
    
    def _create_default_model(self):
        """Create a default trained model with synthetic data"""
        try:
            # Training data with urgency patterns
            training_data = [
                # Critical priority
                ("urgent need help immediately production down", "Critical"),
                ("critical issue all users affected cannot work", "Critical"),
                ("emergency system crash losing money now", "Critical"),
                ("asap server down business impact critical", "Critical"),
                ("production outage immediate attention required", "Critical"),
                
                # High priority
                ("urgent problem need fix today deadline", "High"),
                ("important issue blocking my work asap", "High"),
                ("high priority cannot access system", "High"),
                ("need urgent help meeting in 2 hours", "High"),
                ("urgent vpn not working presentation today", "High"),
                
                # Medium priority
                ("problem with software need help soon", "Medium"),
                ("issue with printer not urgent", "Medium"),
                ("need assistance with email setup", "Medium"),
                ("having trouble with application", "Medium"),
                ("computer running slow need fix", "Medium"),
                
                # Low priority
                ("question about software feature", "Low"),
                ("how do i change my password", "Low"),
                ("request for new software installation", "Low"),
                ("need help when you have time", "Low"),
                ("minor issue with display settings", "Low"),
            ]
            
            texts = [text for text, _ in training_data]
            labels = [label for _, label in training_data]
            
            # Create and train vectorizer
            self.vectorizer = TfidfVectorizer(max_features=100, ngram_range=(1, 2))
            X = self.vectorizer.fit_transform(texts)
            
            # Create and train model
            self.model = RandomForestClassifier(n_estimators=100, random_state=42)
            self.model.fit(X, labels)
            
            # Save model
            model_path = os.getenv("MODEL_PATH", "backend/ml_models/saved")
            os.makedirs(model_path, exist_ok=True)
            
            joblib.dump(self.model, os.path.join(model_path, "priority_classifier.joblib"))
            joblib.dump(self.vectorizer, os.path.join(model_path, "priority_vectorizer.joblib"))
            
            self.model_loaded = True
            logger.info("✅ Default priority model created and saved")
            
        except Exception as e:
            logger.error(f"❌ Failed to create default model: {e}")
            self.model_loaded = False
    
    def _extract_features(self, text: str, sentiment_score: float = 0.0) -> Dict:
        """Extract features for priority classification"""
        text_lower = text.lower()
        
        # Urgency keywords
        urgent_keywords = ["urgent", "asap", "immediately", "critical", "emergency", "now"]
        urgent_count = sum(1 for kw in urgent_keywords if kw in text_lower)
        
        # Business impact keywords
        business_keywords = ["production", "outage", "down", "all users", "business impact", "losing money"]
        business_count = sum(1 for kw in business_keywords if kw in text_lower)
        
        # Time-sensitive keywords
        time_keywords = ["deadline", "meeting", "presentation", "today", "hours"]
        time_count = sum(1 for kw in time_keywords if kw in text_lower)
        
        # Blocking keywords
        blocking_keywords = ["cannot work", "blocking", "stuck", "unable to"]
        blocking_count = sum(1 for kw in blocking_keywords if kw in text_lower)
        
        return {
            "urgent_count": urgent_count,
            "business_count": business_count,
            "time_count": time_count,
            "blocking_count": blocking_count,
            "sentiment_score": sentiment_score,
            "has_caps": any(word.isupper() for word in text.split() if len(word) > 2),
            "exclamation_count": text.count('!')
        }
    
    def _calculate_priority_score(self, features: Dict) -> float:
        """Calculate priority score from features"""
        score = 0.0
        
        # Urgency indicators (highest weight)
        score += features["urgent_count"] * 0.3
        score += features["business_count"] * 0.25
        score += features["blocking_count"] * 0.2
        score += features["time_count"] * 0.15
        
        # Sentiment (negative sentiment increases priority)
        if features["sentiment_score"] < -0.3:
            score += 0.2
        elif features["sentiment_score"] < 0:
            score += 0.1
        
        # Emotional indicators
        if features["has_caps"]:
            score += 0.1
        if features["exclamation_count"] > 2:
            score += 0.1
        
        return score
    
    def _score_to_priority(self, score: float) -> str:
        """Convert score to priority level"""
        if score >= 0.8:
            return "Critical"
        elif score >= 0.5:
            return "High"
        elif score >= 0.2:
            return "Medium"
        else:
            return "Low"
    
    def run(self, ticket_text: str, sentiment_score: float = 0.0, urgency_level: str = "Medium") -> Dict:
        """
        Classify ticket priority using ML model
        
        Args:
            ticket_text: The ticket description
            sentiment_score: Sentiment score from sentiment agent
            urgency_level: Urgency level from sentiment agent
            
        Returns:
            Dictionary with priority classification results
        """
        if not self.model_loaded:
            logger.warning("⚠️ Priority ML model not loaded, using fallback")
            return self._fallback_priority(ticket_text, sentiment_score, urgency_level)
        
        try:
            # Extract features
            features = self._extract_features(ticket_text, sentiment_score)
            
            # ML prediction
            text_features = self.vectorizer.transform([ticket_text])
            ml_prediction = self.model.predict(text_features)[0]
            ml_probabilities = self.model.predict_proba(text_features)[0]
            ml_confidence = float(np.max(ml_probabilities))
            
            # Rule-based score
            rule_score = self._calculate_priority_score(features)
            rule_priority = self._score_to_priority(rule_score)
            
            # Combine ML and rule-based (weighted average)
            # If ML is confident, use it; otherwise blend with rules
            if ml_confidence > 0.7:
                final_priority = ml_prediction
                method = "ML_PRIMARY"
            else:
                # Blend: if they agree, use that; if not, use higher priority
                priority_order = {"Low": 0, "Medium": 1, "High": 2, "Critical": 3}
                ml_level = priority_order.get(ml_prediction, 1)
                rule_level = priority_order.get(rule_priority, 1)
                final_level = max(ml_level, rule_level)
                final_priority = list(priority_order.keys())[final_level]
                method = "ML_RULE_HYBRID"
            
            # Override to Critical if sentiment agent already marked as High urgency + negative sentiment
            if urgency_level == "High" and sentiment_score < -0.5:
                final_priority = "Critical"
                method = "SENTIMENT_OVERRIDE"
            
            return {
                "priority": final_priority,
                "confidence": round(ml_confidence, 3),
                "ml_prediction": ml_prediction,
                "rule_prediction": rule_priority,
                "classification_method": method,
                "features": features,
                "model_info": {
                    "name": "Random Forest",
                    "type": "ML Classifier",
                    "method": "Trained ML Model",
                    "features_used": ["TF-IDF", "Urgency Keywords", "Sentiment Score"]
                },
                "priority_score": round(rule_score, 3)
            }
            
        except Exception as e:
            logger.error(f"Error in ML priority classification: {e}")
            return self._fallback_priority(ticket_text, sentiment_score, urgency_level)
    
    def _fallback_priority(self, text: str, sentiment_score: float, urgency_level: str) -> Dict:
        """Fallback to rule-based priority if ML fails"""
        features = self._extract_features(text, sentiment_score)
        score = self._calculate_priority_score(features)
        priority = self._score_to_priority(score)
        
        # Use urgency level from sentiment agent as backup
        if urgency_level == "High" and priority in ["Low", "Medium"]:
            priority = "High"
        
        return {
            "priority": priority,
            "confidence": 0.6,
            "ml_prediction": "N/A",
            "rule_prediction": priority,
            "classification_method": "RULE_FALLBACK",
            "features": features,
            "model_info": {
                "name": "Rule-Based",
                "type": "Keyword Matching",
                "method": "Fallback (ML model unavailable)"
            },
            "priority_score": round(score, 3)
        }


# Made with Bob