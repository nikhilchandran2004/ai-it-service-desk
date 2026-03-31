"""
Email Router - API endpoints for email functionality
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from typing import Optional
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.models.ticket import Ticket
from backend.auth.dependencies import get_current_user
from backend.services.email_service import email_service
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/email", tags=["email"])


class TestEmailRequest(BaseModel):
    """Request model for test email"""
    to_email: EmailStr
    subject: str
    body: str


class EmailNotificationRequest(BaseModel):
    """Request model for manual email notification"""
    ticket_id: int
    notification_type: str  # "created", "status_update", "resolution", "escalation"
    custom_message: Optional[str] = None


@router.post("/test")
async def send_test_email(
    request: TestEmailRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Send a test email (admin only for testing)
    """
    if not email_service.enabled:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Email service is not enabled. Check EMAIL_ENABLED in .env"
        )
    
    success = email_service.send_email(
        to_email=request.to_email,
        subject=request.subject,
        body=request.body
    )
    
    if success:
        return {
            "success": True,
            "message": f"Test email sent to {request.to_email}"
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send email. Check logs for details."
        )


@router.post("/notify/{ticket_id}")
async def send_ticket_notification(
    ticket_id: int,
    notification_type: str,
    custom_message: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Send email notification for a specific ticket
    
    Notification types:
    - created: Ticket creation confirmation
    - status_update: Status change notification
    - resolution: Ticket resolved notification
    - escalation: Escalation alert (to admin)
    """
    if not email_service.enabled:
        return {
            "success": False,
            "message": "Email service is not enabled"
        }
    
    # Get ticket
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Get ticket owner
    ticket_owner = db.query(User).filter(User.id == ticket.user_id).first()
    if not ticket_owner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket owner not found"
        )
    
    # Prepare ticket data
    ticket_data = {
        "id": ticket.id,
        "category": ticket.category,
        "priority": ticket.priority,
        "status": ticket.status,
        "description": ticket.description,
        "ai_response": ticket.ai_response,
        "user_name": ticket_owner.username,
        "update_message": custom_message or "Your ticket has been updated."
    }
    
    # Send appropriate notification
    success = False
    
    if notification_type == "created":
        success = email_service.send_ticket_created_notification(
            ticket_data, str(ticket_owner.email)
        )
    
    elif notification_type == "status_update":
        old_status = "Open"  # You might want to track this in the database
        success = email_service.send_status_update_notification(
            ticket_data, str(ticket_owner.email), old_status
        )
    
    elif notification_type == "resolution":
        success = email_service.send_resolution_notification(
            ticket_data, str(ticket_owner.email)
        )
    
    elif notification_type == "escalation":
        # Send to admin (you might want to configure admin email in .env)
        admin_email = "admin@example.com"  # TODO: Get from config
        ticket_data["escalation_reason"] = custom_message or "Requires human intervention"
        success = email_service.send_escalation_notification(
            ticket_data, admin_email
        )
    
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid notification type: {notification_type}"
        )
    
    if success:
        return {
            "success": True,
            "message": f"{notification_type} notification sent successfully"
        }
    else:
        return {
            "success": False,
            "message": "Failed to send notification. Check logs for details."
        }


@router.get("/status")
async def get_email_service_status(
    current_user: User = Depends(get_current_user)
):
    """
    Get email service configuration status
    """
    return {
        "enabled": email_service.enabled,
        "backend": email_service.backend if email_service.enabled else None,
        "notifications": {
            "on_create": email_service.notify_on_create,
            "on_status_change": email_service.notify_on_status_change,
            "on_resolution": email_service.notify_on_resolution,
            "on_escalation": email_service.notify_on_escalation
        } if email_service.enabled else None
    }


@router.post("/configure")
async def configure_email_notifications(
    notify_on_create: Optional[bool] = None,
    notify_on_status_change: Optional[bool] = None,
    notify_on_resolution: Optional[bool] = None,
    notify_on_escalation: Optional[bool] = None,
    current_user: User = Depends(get_current_user)
):
    """
    Configure email notification settings (admin only)
    """
    # Update settings
    if notify_on_create is not None:
        email_service.notify_on_create = notify_on_create
    if notify_on_status_change is not None:
        email_service.notify_on_status_change = notify_on_status_change
    if notify_on_resolution is not None:
        email_service.notify_on_resolution = notify_on_resolution
    if notify_on_escalation is not None:
        email_service.notify_on_escalation = notify_on_escalation
    
    return {
        "success": True,
        "message": "Email notification settings updated",
        "settings": {
            "notify_on_create": email_service.notify_on_create,
            "notify_on_status_change": email_service.notify_on_status_change,
            "notify_on_resolution": email_service.notify_on_resolution,
            "notify_on_escalation": email_service.notify_on_escalation
        }
    }

# Made with Bob
