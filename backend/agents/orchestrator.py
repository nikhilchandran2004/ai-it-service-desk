"""
Multi-Agent Orchestrator
Manages sequential processing across all IT ticket processing agents
UPGRADED: Uses ML-based sentiment and priority classification
"""

import uuid
import os
from typing import Optional, Dict, Any
import logging

from backend.agents.classification_agent import ClassificationAgent
from backend.agents.tagging_agent import TaggingAgent
from backend.agents.retrieval_agent import RetrievalAgent
from backend.agents.resolution_agent import ResolutionAgent
from backend.agents.response_agent import ResponseAgent

# Import ML-based agents (with fallback to keyword-based)
try:
    from backend.agents.sentiment_agent_ml import MLSentimentAgent
    from backend.agents.priority_agent_ml import MLPriorityAgent
    USE_ML_AGENTS = True
except ImportError:
    from backend.agents.sentiment_agent import SentimentAgent
    USE_ML_AGENTS = False

logger = logging.getLogger(__name__)


class TicketOrchestrator:
    def __init__(self):
        self.classification_agent = ClassificationAgent()
        
        # Use ML-based agents if available
        if USE_ML_AGENTS:
            logger.info("🤖 Using ML-based sentiment and priority agents")
            self.sentiment_agent = MLSentimentAgent()
            self.priority_agent = MLPriorityAgent()
        else:
            logger.warning("⚠️ ML agents not available, using keyword-based fallback")
            from backend.agents.sentiment_agent import SentimentAgent
            self.sentiment_agent = SentimentAgent()
            self.priority_agent = None
        
        self.tagging_agent = TaggingAgent()
        self.retrieval_agent = RetrievalAgent()
        self.resolution_agent = ResolutionAgent()
        self.response_agent = ResponseAgent()
        self.use_ml = USE_ML_AGENTS

    def process_ticket(
        self,
        ticket_text: str,
        user_role: str = "user",
        ticket_id: Optional[str] = None,
        user_email: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process a ticket through the complete agent pipeline
        UPGRADED: Uses ML-based sentiment and priority classification
        
        Args:
            ticket_text: The ticket description
            user_role: User's role (user, manager, admin)
            ticket_id: Optional ticket ID
            user_email: Optional user email
            
        Returns:
            Dictionary with complete ticket analysis results
        """
        try:
            # Generate ticket ID if not provided
            if not ticket_id:
                ticket_id = str(uuid.uuid4())
            
            logger.info(f"🎫 Processing ticket {ticket_id} with {'ML' if self.use_ml else 'keyword-based'} agents")
            
            # Step 1: Classification
            classification_result = self.classification_agent.run(ticket_text)
            category = classification_result["category"]
            category_confidence = classification_result["confidence"]
            
            # Step 2: ML-Based Sentiment Analysis
            sentiment_result = self.sentiment_agent.run(
                ticket_text=ticket_text,
                category=category
            )
            sentiment_level = sentiment_result["sentiment_level"]
            sentiment_score = sentiment_result["sentiment_score"]
            sentiment_emoji = sentiment_result["sentiment_emoji"]
            urgency_level = sentiment_result["urgency_level"]
            should_escalate = sentiment_result["should_escalate"]
            sentiment_recommendation = sentiment_result["recommendation"]
            sentiment_model_info = sentiment_result.get("model_info", {})
            
            # Step 2.5: ML-Based Priority Classification (NEW!)
            if self.priority_agent:
                priority_result = self.priority_agent.run(
                    ticket_text=ticket_text,
                    sentiment_score=sentiment_score,
                    urgency_level=urgency_level
                )
                final_priority = priority_result["priority"]
                priority_confidence = priority_result["confidence"]
                priority_model_info = priority_result.get("model_info", {})
                priority_method = priority_result.get("classification_method", "ML")
            else:
                # Fallback: use urgency level as priority
                final_priority = urgency_level
                priority_confidence = 0.7
                priority_model_info = {"name": "Urgency-Based", "type": "Fallback"}
                priority_method = "URGENCY_FALLBACK"
            
            # Step 3: Auto-Tagging and Metadata Extraction
            tagging_result = self.tagging_agent.run(
                ticket_text=ticket_text,
                category=category
            )
            metadata = tagging_result["metadata"]
            tags = tagging_result["tags"]
            metadata_summary = tagging_result["summary"]
            
            # Step 4: Retrieve Similar Incidents (enhanced with tags)
            similar_incidents = self.retrieval_agent.run(
                ticket_text=ticket_text,
                category=category,
                k=5
            )
            
            # Step 5: Generate Resolution (using ML priority)
            resolution_result = self.resolution_agent.run(
                ticket_text=ticket_text,
                category=category,
                priority=final_priority,  # Use ML-based priority
                similar_incidents=similar_incidents
            )
            suggested_resolution = resolution_result["resolution"]
            root_cause = resolution_result.get("root_cause", "Under investigation")
            
            # Step 6: Generate User Response (sentiment-aware)
            response_result = self.response_agent.run(
                ticket_text=ticket_text,
                resolution=suggested_resolution,
                priority=final_priority,
                category=category
            )
            draft_response = response_result["response"]
            
            # Return complete results with ML model information
            return {
                "ticket_id": ticket_id,
                "category": category,
                "confidence_score": round(category_confidence, 2),
                
                # ML-Based Sentiment Analysis
                "sentiment_level": sentiment_level,
                "sentiment_score": sentiment_score,
                "sentiment_emoji": sentiment_emoji,
                "urgency_level": urgency_level,
                "sentiment_recommendation": sentiment_recommendation,
                "sentiment_model_info": sentiment_model_info,
                
                # ML-Based Priority Classification
                "priority": final_priority,
                "priority_confidence": round(priority_confidence, 2),
                "priority_model_info": priority_model_info,
                "priority_method": priority_method,
                
                # Auto-Tagging
                "metadata": metadata,
                "tags": tags,
                "metadata_summary": metadata_summary,
                
                # Similar tickets and resolution
                "similar_incidents": similar_incidents,
                "similar_tickets_count": len(similar_incidents),
                "suggested_resolution": suggested_resolution,
                "draft_response": draft_response,
                "root_cause": root_cause,
                
                # System information
                "ml_agents_used": self.use_ml,
                "analysis_method": "ML_BASED" if self.use_ml else "KEYWORD_BASED",
                
                # Legacy fields (for backward compatibility)
                "sla_breach_risk": final_priority,
                
                "processing_complete": True,
                "error": None
            }
            
        except Exception as e:
            return {
                "ticket_id": ticket_id or "unknown",
                "category": "Unknown",
                "confidence_score": 0.0,
                
                # Default sentiment values
                "sentiment_level": "Neutral",
                "sentiment_score": 0.0,
                "sentiment_emoji": "😐",
                "urgency_level": "Medium",
                "sentiment_recommendation": "Standard processing",
                
                # Default metadata
                "metadata": {},
                "tags": [],
                "metadata_summary": "No metadata extracted",
                
                "similar_incidents": [],
                "suggested_resolution": "Error processing ticket. Please contact support.",
                "escalation_decision": "Escalate to L2",
                "draft_response": f"We encountered an error processing your ticket: {str(e)}",
                "root_cause": "Processing error",
                
                # Legacy fields
                "priority": "Medium",
                "sla_breach_risk": "Unknown",
                
                "processing_complete": False,
                "error": str(e)
            }

# Made with Bob
