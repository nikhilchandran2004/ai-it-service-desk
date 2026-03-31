"""
Comment Model - Conversation thread for tickets
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.database import Base


class Comment(Base):
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Null if admin comment
    
    # Comment content
    message = Column(Text, nullable=False)
    is_admin = Column(Boolean, default=False, nullable=False)
    author_name = Column(String, nullable=False)  # Username or "Admin"
    author_email = Column(String, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    ticket = relationship("Ticket", back_populates="comments")
    user = relationship("User", back_populates="comments")
    
    def __repr__(self):
        return f"<Comment(id={self.id}, ticket_id={self.ticket_id}, is_admin={self.is_admin})>"

# Made with Bob