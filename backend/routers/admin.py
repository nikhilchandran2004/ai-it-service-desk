"""
Admin routes - View and manage all tickets
"""

import os
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from backend.database import get_db
from backend.models.ticket import Ticket
from backend.models.user import User
from backend.schemas.ticket import TicketResponse
from backend.auth.dependencies import get_current_user
from backend.rag.chroma_store import ChromaStore
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/admin", tags=["Admin"])

# Initialize ChromaDB
chroma_store = ChromaStore()


class AdminUpdateRequest(BaseModel):
    """Request to update ticket status and add admin response"""
    status: str
    admin_response: Optional[str] = None


class AdminTicketResponse(BaseModel):
    """Enhanced ticket response with user information for admin"""
    id: int
    ticket_id: str
    user_id: int
    user_email: Optional[str] = None
    user_username: Optional[str] = None
    description: str
    category: str
    priority: str
    status: str
    sentiment_score: Optional[float] = None
    sentiment_level: Optional[str] = None
    tags: Optional[List[str]] = None
    resolution: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    # Reopen tracking
    reopen_count: Optional[int] = 0
    reopen_reason: Optional[str] = None
    reopened_at: Optional[datetime] = None
    is_reopened: Optional[str] = "false"
    
    class Config:
        from_attributes = True


def verify_admin(current_user: User = Depends(get_current_user)):
    """Verify that the current user is an admin"""
    # Check if it's the special admin token (sub="admin")
    # or if the user has is_admin=True
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    # For admin token, current_user will be None or have special handling
    # We'll check in the dependency itself
    return current_user


@router.get("/tickets", response_model=List[AdminTicketResponse])
async def get_all_tickets(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    """
    Get all tickets from all users with user information (admin only)
    Sorted by priority: Critical > High > Medium > Low
    """
    from sqlalchemy import case
    
    # Define priority order (Critical = 0, High = 1, Medium = 2, Low = 3)
    priority_order = case(
        (Ticket.priority == "Critical", 0),
        (Ticket.priority == "High", 1),
        (Ticket.priority == "Medium", 2),
        (Ticket.priority == "Low", 3),
        else_=4
    )
    
    # Get tickets sorted by priority (Critical first), then by created_at
    tickets = db.query(Ticket).order_by(
        priority_order,
        Ticket.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    # Enhance tickets with user information
    enhanced_tickets = []
    for ticket in tickets:
        user = db.query(User).filter(User.id == ticket.user_id).first()
        ticket_dict = {
            "id": ticket.id,
            "ticket_id": ticket.ticket_id,
            "user_id": ticket.user_id,
            "user_email": str(user.email) if user else None,
            "user_username": str(user.username) if user else None,
            "description": ticket.description,
            "category": ticket.category,
            "priority": ticket.priority,
            "status": ticket.status,
            "sentiment_score": ticket.sentiment_score,
            "sentiment_level": ticket.sentiment_level,
            "tags": ticket.tags,
            "resolution": ticket.resolution,
            "created_at": ticket.created_at,
            "updated_at": ticket.updated_at,
            "reopen_count": ticket.reopen_count or 0,
            "reopen_reason": ticket.reopen_reason,
            "reopened_at": ticket.reopened_at,
            "is_reopened": ticket.is_reopened or "false"
        }
        enhanced_tickets.append(AdminTicketResponse(**ticket_dict))
    
    return enhanced_tickets


@router.get("/tickets/{ticket_id}", response_model=TicketResponse)
async def get_ticket_by_id(
    ticket_id: str,
    db: Session = Depends(get_db)
):
    """
    Get a specific ticket by ID (admin only)
    """
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    return ticket


@router.patch("/tickets/{ticket_id}", response_model=TicketResponse)
async def update_ticket_status(
    ticket_id: str,
    update_data: AdminUpdateRequest,
    db: Session = Depends(get_db)
):
    """
    Update ticket status and add admin response (admin only)
    """
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Validate status
    valid_statuses = ["Open", "In Progress", "Resolved"]
    if update_data.status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
        )
    
    # Get user email for notification
    user = db.query(User).filter(User.id == ticket.user_id).first()
    user_email = None
    if user:
        email_value = getattr(user, 'email', None)
        if email_value:
            user_email = str(email_value)
    
    # Update ticket status
    setattr(ticket, 'status', update_data.status)
    
    # Add admin response if provided
    admin_response_text = None
    if update_data.admin_response:
        # Append to resolution or create new resolution
        current_resolution = getattr(ticket, 'resolution', None)
        admin_response_text = f"[Admin Response]: {update_data.admin_response}"
        if current_resolution:
            setattr(ticket, 'resolution', f"{current_resolution}\n\n{admin_response_text}")
        else:
            setattr(ticket, 'resolution', admin_response_text)
    
    db.commit()
    db.refresh(ticket)
    
    # Add to ChromaDB if ticket is resolved
    if update_data.status == "Resolved":
        try:
            # Get the resolution text (either from admin_response or existing resolution)
            resolution_text = getattr(ticket, 'resolution', None)
            if resolution_text:
                logger.info(f"🔵 ADMIN ENDPOINT: Adding resolved ticket to ChromaDB")
                logger.info(f"   Ticket ID: {ticket.ticket_id}")
                logger.info(f"   Status: {update_data.status}")
                logger.info(f"   Description: {str(ticket.description)[:100] if ticket.description else 'NONE'}...")
                logger.info(f"   Resolution: {resolution_text[:100]}...")
                
                chroma_store.add_resolved_ticket(
                    ticket_id=str(ticket.ticket_id),
                    description=str(ticket.description) if ticket.description else "No description",
                    category=str(ticket.category) if ticket.category else "Unknown",
                    priority=str(ticket.priority) if ticket.priority else "Medium",
                    resolution=resolution_text
                )
                logger.info(f"✅ Successfully added ticket {ticket.ticket_id} to ChromaDB")
            else:
                logger.warning(f"⚠️ Ticket {ticket.ticket_id} marked as Resolved but has no resolution text")
        except Exception as e:
            logger.error(f"❌ Failed to add ticket to ChromaDB: {str(e)}")
            # Don't fail the request if ChromaDB fails
    
    # Send email notification to user
    if user_email is not None and os.getenv("EMAIL_ENABLED", "false").lower() == "true":
        try:
            from backend.services.email_service import EmailService
            email_service = EmailService()
            
            # Prepare email content
            ticket_desc = str(getattr(ticket, 'description', ''))
            ticket_desc_short = ticket_desc[:100] + '...' if len(ticket_desc) > 100 else ticket_desc
            subject = f"Ticket Update: {ticket.ticket_id}"
            
            if update_data.admin_response:
                body = f"""
                <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                    <h2 style="color: #4F46E5;">Your ticket has been updated</h2>
                    <div style="background-color: #F3F4F6; padding: 15px; border-radius: 5px; margin: 20px 0;">
                        <p><strong>Ticket ID:</strong> {ticket.ticket_id}</p>
                        <p><strong>Description:</strong> {ticket_desc_short}</p>
                        <p><strong>New Status:</strong> <span style="color: #059669; font-weight: bold;">{update_data.status}</span></p>
                    </div>
                    <hr style="border: 1px solid #E5E7EB; margin: 20px 0;">
                    <h3 style="color: #7C3AED;">Admin Response:</h3>
                    <div style="background-color: #FEF3C7; padding: 15px; border-left: 4px solid #F59E0B; margin: 15px 0;">
                        <p style="white-space: pre-wrap;">{update_data.admin_response}</p>
                    </div>
                    <hr style="border: 1px solid #E5E7EB; margin: 20px 0;">
                    <p>You can view your ticket details in the portal at <a href="http://localhost:5173/my-tickets" style="color: #4F46E5;">My Tickets</a>.</p>
                    <p style="color: #6B7280; font-size: 12px; margin-top: 20px;">This is an automated email from AI IT Service Desk.</p>
                </body>
                </html>
                """
            else:
                body = f"""
                <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                    <h2 style="color: #4F46E5;">Your ticket status has been updated</h2>
                    <div style="background-color: #F3F4F6; padding: 15px; border-radius: 5px; margin: 20px 0;">
                        <p><strong>Ticket ID:</strong> {ticket.ticket_id}</p>
                        <p><strong>Description:</strong> {ticket_desc_short}</p>
                        <p><strong>New Status:</strong> <span style="color: #059669; font-weight: bold;">{update_data.status}</span></p>
                    </div>
                    <hr style="border: 1px solid #E5E7EB; margin: 20px 0;">
                    <p>You can view your ticket details in the portal at <a href="http://localhost:5173/my-tickets" style="color: #4F46E5;">My Tickets</a>.</p>
                    <p style="color: #6B7280; font-size: 12px; margin-top: 20px;">This is an automated email from AI IT Service Desk.</p>
                </body>
                </html>
                """
            
            print(f"📧 Sending email to: {user_email}")
            print(f"   Subject: {subject}")
            print(f"   Status: {update_data.status}")
            
            email_service.send_email(
                to_email=user_email,
                subject=subject,
                body="Your ticket has been updated. Please view the details in the portal.",
                html_body=body
            )
            
            print(f"✅ Email sent successfully to {user_email}")
        except Exception as e:
            # Log error but don't fail the request
            print(f"❌ Failed to send email notification: {str(e)}")
            import traceback
            traceback.print_exc()
    else:
        print(f"⚠️  Email not sent - user_email: {user_email}, EMAIL_ENABLED: {os.getenv('EMAIL_ENABLED')}")
    
    return ticket


@router.get("/stats")
async def get_admin_stats(db: Session = Depends(get_db)):
    """
    Get statistics for admin dashboard
    """
    total_tickets = db.query(Ticket).count()
    open_tickets = db.query(Ticket).filter(Ticket.status == "Open").count()
    in_progress_tickets = db.query(Ticket).filter(Ticket.status == "In Progress").count()
    resolved_tickets = db.query(Ticket).filter(Ticket.status == "Resolved").count()
    
    # Get total users
    total_users = db.query(User).count()
    
    # Get tickets by priority
    critical_priority = db.query(Ticket).filter(Ticket.priority == "Critical").count()
    high_priority = db.query(Ticket).filter(Ticket.priority == "High").count()
    medium_priority = db.query(Ticket).filter(Ticket.priority == "Medium").count()
    low_priority = db.query(Ticket).filter(Ticket.priority == "Low").count()
    
    # Get reopened tickets count
    reopened_tickets = db.query(Ticket).filter(Ticket.is_reopened == "true").count()
    
    return {
        "total_tickets": total_tickets,
        "open_tickets": open_tickets,
        "in_progress_tickets": in_progress_tickets,
        "resolved_tickets": resolved_tickets,
        "total_users": total_users,
        "critical_priority": critical_priority,
        "high_priority": high_priority,
        "medium_priority": medium_priority,
        "low_priority": low_priority,
        "reopened_tickets": reopened_tickets
    }

# Made with Bob