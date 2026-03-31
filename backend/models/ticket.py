"""
Ticket Model - IT support tickets with user association
"""

from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.database import Base


class Ticket(Base):
    __tablename__ = "tickets"
    
    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(String, unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Ticket content
    description = Column(Text, nullable=False)
    category = Column(String, nullable=False)
    priority = Column(String, nullable=False)
    status = Column(String, default="Open", nullable=False)  # Open, In Progress, Resolved, Closed
    
    # Reopen tracking
    reopen_count = Column(Integer, default=0, nullable=False)  # Number of times reopened
    reopen_reason = Column(Text, nullable=True)  # User's reason for reopening
    reopened_at = Column(DateTime, nullable=True)  # Last reopen timestamp
    is_reopened = Column(String, default="false", nullable=False)  # "true" or "false" as string
    
    # AI Analysis results
    sentiment_score = Column(Float, nullable=True)
    sentiment_level = Column(String, nullable=True)  # Positive, Neutral, Negative, Frustrated
    urgency_level = Column(String, nullable=True)  # High, Medium, Low
    confidence_score = Column(Float, nullable=True)
    
    # Metadata and tags
    tags = Column(JSON, nullable=True)  # Auto-extracted tags
    ticket_metadata = Column(JSON, nullable=True)  # Systems, errors, locations, etc.
    similar_incidents = Column(JSON, nullable=True)  # Similar tickets from ChromaDB/RAG
    
    # Resolution
    resolution = Column(Text, nullable=True)
    root_cause = Column(Text, nullable=True)
    response_text = Column(Text, nullable=True)
    
    # Escalation
    escalation_decision = Column(String, nullable=True)
    escalation_reason = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    closed_at = Column(DateTime, nullable=True)
    
    # Relationship with user
    user = relationship("User", back_populates="tickets")
    
    def __repr__(self):
        return f"<Ticket(id={self.id}, ticket_id='{self.ticket_id}', status='{self.status}')>"

# Made with Bob
