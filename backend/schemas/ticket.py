"""
Ticket schemas for request/response validation
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class TicketCreate(BaseModel):
    description: str = Field(..., min_length=10, max_length=5000)


class TicketResponse(BaseModel):
    id: int
    ticket_id: str
    user_id: int
    description: str
    category: str
    priority: str
    status: str
    sentiment_score: Optional[float] = None
    sentiment_level: Optional[str] = None
    urgency_level: Optional[str] = None
    confidence_score: Optional[float] = None
    tags: Optional[List[str]] = None
    ticket_metadata: Optional[Dict[str, Any]] = None
    similar_incidents: Optional[List[Dict[str, Any]]] = None  # Similar tickets from RAG/ChromaDB
    resolution: Optional[str] = None
    root_cause: Optional[str] = None
    response_text: Optional[str] = None
    escalation_decision: Optional[str] = None
    escalation_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class TicketUpdate(BaseModel):
    status: Optional[str] = None
    resolution: Optional[str] = None
    response_text: Optional[str] = None


class TicketListResponse(BaseModel):
    total: int
    tickets: List[TicketResponse]

# Made with Bob
