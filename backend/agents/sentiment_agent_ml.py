"""
ML-Based Sentiment Analysis Agent
Uses pre-trained DistilBERT model for accurate sentiment analysis
Specialized for IT support ticket sentiment detection
"""

import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import numpy as np
from typing import Dict, Tuple
import logging

logger = logging.getLogger(__name__)


class MLSentimentAgent:
    """
    Advanced sentiment analysis using pre-trained transformer model
    Uses distilbert-base-uncased-finetuned-sst-2-english for sentiment
    """
    
    def __init__(self):
        self.model_name = "distilbert-base-uncased-finetuned-sst-2-english"
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        try:
            logger.info(f"Loading DistilBERT sentiment model on {self.device}...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
            self.model.to(self.device)
            self.model.eval()
            self.model_loaded = True
            logger.info("✅ DistilBERT sentiment model loaded successfully")
        except Exception as e:
            logger.error(f"❌ Failed to load DistilBERT model: {e}")
            self.model_loaded = False
    
    def _analyze_with_transformer(self, text: str) -> Tuple[float, float]:
        """
        Analyze sentiment using DistilBERT transformer model
        Returns: (sentiment_score, confidence)
        """
        try:
            # Tokenize input
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True
            ).to(self.device)
            
            # Get predictions
            with torch.no_grad():
                outputs = self.model(**inputs)
                logits = outputs.logits
                probabilities = torch.softmax(logits, dim=1)
            
            # DistilBERT SST-2 model: 0=negative, 1=positive
            negative_prob = probabilities[0][0].item()
            positive_prob = probabilities[0][1].item()
            
            # Convert to -1 to +1 scale
            sentiment_score = (positive_prob - negative_prob)
            confidence = max(positive_prob, negative_prob)
            
            return sentiment_score, confidence
            
        except Exception as e:
            logger.error(f"Error in transformer analysis: {e}")
            return 0.0, 0.5
    
    def _detect_urgency_keywords(self, text: str) -> int:
        """Detect urgency keywords for priority calculation"""
        urgent_keywords = [
            "urgent", "asap", "immediately", "critical", "emergency",
            "cannot work", "blocking", "down", "outage", "production",
            "all users affected", "business impact", "losing money",
            "deadline", "meeting in", "presentation", "now", "today"
        ]
        text_lower = text.lower()
        return sum(1 for kw in urgent_keywords if kw in text_lower)
    
    def _detect_frustration_indicators(self, text: str) -> int:
        """Detect frustration indicators"""
        frustration_keywords = [
            "ridiculous", "unacceptable", "terrible", "awful", "horrible",
            "frustrated", "angry", "furious", "disappointed", "disgusted",
            "third time", "again", "still not", "still broken", "keeps happening",
            "waste of time", "useless", "pathetic", "incompetent"
        ]
        text_lower = text.lower()
        count = sum(1 for kw in frustration_keywords if kw in text_lower)
        
        # Check for caps lock (frustration indicator)
        words = text.split()
        if len(words) > 3:
            caps_words = sum(1 for word in words if word.isupper() and len(word) > 2)
            if caps_words / len(words) > 0.3:
                count += 2
        
        # Check for excessive exclamation marks
        if text.count('!') > 2:
            count += 1
        
        return count
    
    def _get_sentiment_level(self, score: float, frustration_count: int) -> str:
        """
        Convert score to human-readable level with frustration adjustment
        NOTE: IT support tickets are inherently problem-focused, so DistilBERT
        tends to score them as negative. We adjust thresholds accordingly.
        """
        # Strong frustration indicators override ML score
        if frustration_count >= 2:
            return "Frustrated"
        elif frustration_count >= 1:
            # One frustration indicator - user is showing some frustration
            return "Concerned"
        else:
            # No frustration keywords - this is a normal IT request
            # Even though ML score is negative (due to problem description)
            return "Polite"
    
    def _get_urgency_level(self, text: str, sentiment_score: float, urgency_count: int) -> str:
        """
        Determine urgency level using keyword detection
        NOTE: We rely primarily on urgency keywords, not ML sentiment,
        because IT tickets naturally describe problems (negative sentiment)
        """
        # High urgency: Multiple urgent keywords or critical business impact
        if urgency_count >= 3:
            return "High"
        # Medium urgency: Some urgent keywords present
        elif urgency_count >= 1:
            return "Medium"
        # Low urgency: No urgent keywords - standard request
        else:
            return "Low"
    
    def _should_escalate(self, sentiment_score: float, urgency: str, frustration_count: int) -> bool:
        """Determine if ticket should be escalated"""
        if sentiment_score < -0.6 or frustration_count >= 4:
            return True
        if urgency == "High" and sentiment_score < -0.3:
            return True
        return False
    
    def run(self, ticket_text: str, category: str = "") -> Dict:
        """
        Analyze sentiment using ML model
        
        Args:
            ticket_text: The ticket description
            category: Optional category for context
            
        Returns:
            Dictionary with sentiment analysis results
        """
        if not self.model_loaded:
            logger.warning("⚠️ ML model not loaded, using fallback")
            return self._fallback_analysis(ticket_text)
        
        try:
            # ML-based sentiment analysis
            sentiment_score, ml_confidence = self._analyze_with_transformer(ticket_text)
            
            # Detect urgency and frustration keywords
            urgency_count = self._detect_urgency_keywords(ticket_text)
            frustration_count = self._detect_frustration_indicators(ticket_text)
            
            # Determine levels
            sentiment_level = self._get_sentiment_level(sentiment_score, frustration_count)
            urgency_level = self._get_urgency_level(ticket_text, sentiment_score, urgency_count)
            should_escalate = self._should_escalate(sentiment_score, urgency_level, frustration_count)
            
            # Generate emoji
            emoji_map = {
                "Frustrated": "😡",
                "Concerned": "😟",
                "Neutral": "😐",
                "Polite": "😊"
            }
            sentiment_emoji = emoji_map.get(sentiment_level, "😐")
            
            # Generate recommendation
            if sentiment_level == "Frustrated":
                recommendation = "⚠️ PRIORITY: User is frustrated. Respond quickly with empathy."
            elif sentiment_level == "Concerned":
                recommendation = "⚡ User is concerned. Provide clear timeline and solution."
            elif urgency_level == "High":
                recommendation = "🚨 High urgency detected. Address immediately."
            else:
                recommendation = "✅ Standard response time acceptable."
            
            return {
                "sentiment_score": round(sentiment_score, 3),
                "sentiment_level": sentiment_level,
                "sentiment_emoji": sentiment_emoji,
                "urgency_level": urgency_level,
                "should_escalate": should_escalate,
                "recommendation": recommendation,
                "analysis_details": {
                    "ml_confidence": round(ml_confidence, 3),
                    "urgency_keywords": urgency_count,
                    "frustration_indicators": frustration_count,
                    "model_used": "DistilBERT-SST2",
                    "analysis_method": "ML_TRANSFORMER"
                },
                "confidence": round(ml_confidence, 2),
                "model_info": {
                    "name": "DistilBERT",
                    "type": "Transformer",
                    "method": "Pre-trained ML Model"
                }
            }
            
        except Exception as e:
            logger.error(f"Error in ML sentiment analysis: {e}")
            return self._fallback_analysis(ticket_text)
    
    def _fallback_analysis(self, text: str) -> Dict:
        """Fallback to keyword-based analysis if ML fails"""
        urgency_count = self._detect_urgency_keywords(text)
        frustration_count = self._detect_frustration_indicators(text)
        
        # Simple scoring
        score = -0.2 * frustration_count + 0.1
        sentiment_level = self._get_sentiment_level(score, frustration_count)
        urgency_level = "High" if urgency_count >= 2 else "Medium" if urgency_count >= 1 else "Low"
        
        return {
            "sentiment_score": round(score, 3),
            "sentiment_level": sentiment_level,
            "sentiment_emoji": "😐",
            "urgency_level": urgency_level,
            "should_escalate": frustration_count >= 3,
            "recommendation": "Standard processing",
            "analysis_details": {
                "urgency_keywords": urgency_count,
                "frustration_indicators": frustration_count,
                "model_used": "Keyword-Fallback",
                "analysis_method": "KEYWORD_FALLBACK"
            },
            "confidence": 0.6,
            "model_info": {
                "name": "Keyword-Based",
                "type": "Rule-Based",
                "method": "Fallback (ML model unavailable)"
            }
        }


# Made with Bob