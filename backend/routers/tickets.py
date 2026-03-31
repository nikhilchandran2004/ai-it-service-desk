"""
Ticket routes - Create, Read, Update tickets with user association
"""

import os
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from backend.database import get_db
from backend.models.user import User
from backend.models.ticket import Ticket
from backend.schemas.ticket import TicketCreate, TicketResponse, TicketUpdate, TicketListResponse
from backend.auth.dependencies import get_current_user
from backend.agents.orchestrator import TicketOrchestrator
from backend.services.email_service import email_service
from backend.rag.chroma_store import ChromaStore
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/tickets", tags=["Tickets"])

# Initialize orchestrator and ChromaDB
orchestrator = TicketOrchestrator()
chroma_store = ChromaStore()


@router.post("/", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    ticket_data: TicketCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new ticket with AI analysis (requires authentication)
    """
    try:
        logger.info(f"Processing ticket for user {current_user.username}")
        
        # Process ticket with orchestrator (AI analysis)
        result = orchestrator.process_ticket(
            ticket_text=ticket_data.description,
            user_role="user",
            user_email=str(current_user.email)
        )
        
        # Create ticket in database
        new_ticket = Ticket(
            ticket_id=result["ticket_id"],
            user_id=current_user.id,
            description=ticket_data.description,
            category=result["category"],
            priority=result.get("priority", "Medium"),
            status="Open",
            sentiment_score=result.get("sentiment_score"),
            sentiment_level=result.get("sentiment_level"),
            urgency_level=result.get("urgency_level"),
            confidence_score=result["confidence_score"],
            tags=result.get("tags", []),
            ticket_metadata=result.get("metadata", {}),
            similar_incidents=result.get("similar_incidents", []),  # Store similar tickets from RAG
            resolution=result.get("suggested_resolution"),
            root_cause=result.get("root_cause"),
            response_text=result.get("draft_response"),
            escalation_decision=result.get("escalation_decision"),
            escalation_reason=result.get("escalation_reason")
        )
        
        db.add(new_ticket)
        db.commit()
        db.refresh(new_ticket)
        
        logger.info(f"✅ Ticket {new_ticket.ticket_id} created successfully")
        
        # Send email notification if enabled
        if email_service.enabled and email_service.notify_on_create:
            try:
                email_ticket_data = {
                    "id": str(new_ticket.ticket_id),
                    "category": str(new_ticket.category),
                    "priority": str(new_ticket.priority),
                    "status": str(new_ticket.status),
                    "description": str(new_ticket.description),
                    "ai_response": str(new_ticket.response_text or result.get("draft_response", "Processing...")),
                    "user_name": str(current_user.username)
                }
                email_service.send_ticket_created_notification(
                    ticket_data=email_ticket_data,
                    user_email=str(current_user.email)
                )
                logger.info(f"📧 Email notification sent to {current_user.email}")
            except Exception as email_error:
                logger.warning(f"⚠️ Failed to send email notification: {email_error}")
                # Don't fail ticket creation if email fails
        
        return new_ticket
        
    except Exception as e:
        logger.error(f"❌ Error creating ticket: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create ticket: {str(e)}"
        )


@router.get("/my", response_model=TicketListResponse)
async def get_my_tickets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    status_filter: str = Query(None, description="Filter by status")
):
    """
    Get all tickets for the current authenticated user
    """
    query = db.query(Ticket).filter(Ticket.user_id == current_user.id)
    
    # Apply status filter if provided
    if status_filter:
        query = query.filter(Ticket.status == status_filter)
    
    # Get total count
    total = query.count()
    
    # Get paginated tickets
    tickets = query.order_by(Ticket.created_at.desc()).offset(skip).limit(limit).all()
    
    return {"total": total, "tickets": tickets}


@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(
    ticket_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific ticket by ID (only if it belongs to current user)
    """
    ticket = db.query(Ticket).filter(
        Ticket.ticket_id == ticket_id,
        Ticket.user_id == current_user.id
    ).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found or access denied"
        )
    
    return ticket


@router.patch("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: str,
    ticket_update: TicketUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update ticket status or add resolution (only ticket owner can update)
    """
    ticket = db.query(Ticket).filter(
        Ticket.ticket_id == ticket_id,
        Ticket.user_id == current_user.id
    ).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found or access denied"
        )
    
    # Track old status for email notification
    old_status = str(ticket.status)
    status_changed = False
    
    # Update fields if provided
    if ticket_update.status:
        if str(ticket.status) != ticket_update.status:
            status_changed = True
            old_status = str(ticket.status)
        ticket.status = ticket_update.status
        if ticket_update.status == "Resolved":
            ticket.resolved_at = datetime.utcnow()
            
            # Add resolved ticket to ChromaDB for future similarity searches
            if ticket_update.resolution:
                try:
                    # Debug logging
                    logger.info(f"🔍 Adding ticket {ticket.ticket_id} to ChromaDB")
                    logger.info(f"   Description: {ticket.description[:100] if ticket.description else 'NONE'}...")
                    logger.info(f"   Category: {ticket.category}")
                    logger.info(f"   Priority: {ticket.priority}")
                    logger.info(f"   Resolution: {ticket_update.resolution[:100]}...")
                    
                    chroma_store.add_resolved_ticket(
                        ticket_id=str(ticket.ticket_id),
                        description=str(ticket.description) if ticket.description else "No description",
                        category=str(ticket.category) if ticket.category else "Unknown",
                        priority=str(ticket.priority) if ticket.priority else "Medium",
                        resolution=str(ticket_update.resolution)
                    )
                    logger.info(f"✅ Added resolved ticket {ticket.ticket_id} to ChromaDB")
                except Exception as chroma_error:
                    logger.error(f"❌ Failed to add ticket to ChromaDB: {chroma_error}")
                    import traceback
                    logger.error(traceback.format_exc())
                    # Don't fail the update if ChromaDB fails
                    
        elif ticket_update.status == "Closed":
            ticket.closed_at = datetime.utcnow()
    
    if ticket_update.resolution:
        ticket.resolution = ticket_update.resolution
    
    if ticket_update.response_text:
        ticket.response_text = ticket_update.response_text
    
    ticket.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(ticket)
    
    # Send email notifications if enabled
    if email_service.enabled:
        try:
            email_ticket_data = {
                "id": str(ticket.ticket_id),
                "category": str(ticket.category),
                "priority": str(ticket.priority),
                "status": str(ticket.status),
                "description": str(ticket.description),
                "ai_response": str(ticket.response_text or ticket.resolution or "Updated"),
                "user_name": str(current_user.username),
                "resolution": str(ticket.resolution) if ticket.resolution is not None else None
            }
            
            # Send appropriate notification based on status
            if str(ticket.status) == "Resolved" and email_service.notify_on_resolution:
                email_service.send_resolution_notification(
                    ticket_data=email_ticket_data,
                    user_email=str(current_user.email)
                )
                logger.info(f"📧 Resolution notification sent to {current_user.email}")
            elif status_changed and email_service.notify_on_status_change:
                email_ticket_data["update_message"] = f"Status changed from {old_status} to {str(ticket.status)}"
                email_service.send_status_update_notification(
                    ticket_data=email_ticket_data,
                    user_email=str(current_user.email),
                    old_status=old_status
                )
                logger.info(f"📧 Status update notification sent to {current_user.email}")
        except Exception as email_error:
            logger.warning(f"⚠️ Failed to send email notification: {email_error}")
            # Don't fail update if email fails
    
    return ticket


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_ticket(
    ticket_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a ticket (only ticket owner can delete)
    """
    ticket = db.query(Ticket).filter(
        Ticket.ticket_id == ticket_id,
        Ticket.user_id == current_user.id
    ).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found or access denied"
        )
    
    db.delete(ticket)
    db.commit()
    
    return None


@router.get("/stats/summary")
async def get_ticket_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get ticket statistics for current user
    """
    total_tickets = db.query(Ticket).filter(Ticket.user_id == current_user.id).count()
    
    open_tickets = db.query(Ticket).filter(
        Ticket.user_id == current_user.id,
        Ticket.status == "Open"
    ).count()
    
    resolved_tickets = db.query(Ticket).filter(
        Ticket.user_id == current_user.id,
        Ticket.status == "Resolved"
    ).count()
    
    # Category breakdown
    from sqlalchemy import func
    category_stats = db.query(
        Ticket.category,
        func.count(Ticket.id).label('count')
    ).filter(
        Ticket.user_id == current_user.id
    ).group_by(Ticket.category).all()
    
    return {
        "total_tickets": total_tickets,
        "open_tickets": open_tickets,
        "resolved_tickets": resolved_tickets,
        "closed_tickets": total_tickets - open_tickets - resolved_tickets,
        "category_breakdown": {cat: count for cat, count in category_stats}
    }


@router.post("/{ticket_id}/reopen", response_model=TicketResponse)
async def reopen_ticket(
    ticket_id: str,
    reopen_reason: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Reopen a resolved ticket if the issue persists
    Sets priority to CRITICAL and notifies admin via email
    """
    ticket = db.query(Ticket).filter(
        Ticket.ticket_id == ticket_id,
        Ticket.user_id == current_user.id
    ).first()
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found or access denied"
        )
    
    # Only allow reopening resolved tickets
    if ticket.status != "Resolved":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only resolved tickets can be reopened"
        )
    
    # Update ticket with reopen information
    ticket.status = "Open"
    ticket.priority = "Critical"  # Escalate to highest priority
    ticket.reopen_count = (ticket.reopen_count or 0) + 1
    ticket.reopen_reason = reopen_reason
    ticket.reopened_at = datetime.utcnow()
    ticket.is_reopened = "true"
    ticket.updated_at = datetime.utcnow()
    ticket.resolved_at = None  # Clear resolved timestamp
    
    db.commit()
    db.refresh(ticket)
    
    logger.info(f"🔄 Ticket {ticket_id} reopened by {current_user.username} (Reopen #{ticket.reopen_count})")
    
    # Send CRITICAL email notification to admin
    if email_service.enabled:
        try:
            # Get admin email from environment
            admin_email = os.getenv("ADMIN_EMAIL", os.getenv("SMTP_USER"))
            
            if admin_email:
                # Create email content
                subject = f"🚨 CRITICAL: Ticket {ticket.ticket_id} Reopened (Attempt #{ticket.reopen_count})"
                
                # Short description for email
                short_desc = ticket.description[:100] + "..." if len(ticket.description) > 100 else ticket.description
                
                html_body = f"""
                <html>
                <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                    <div style="max-width: 600px; margin: 0 auto; padding: 20px; background-color: #fff3cd; border: 2px solid #ff6b6b; border-radius: 8px;">
                        <h2 style="color: #dc3545; margin-top: 0;">🚨 CRITICAL: Ticket Reopened</h2>
                        
                        <div style="background-color: #fff; padding: 15px; border-radius: 5px; margin: 15px 0; border-left: 4px solid #dc3545;">
                            <p style="margin: 5px 0;"><strong>Priority:</strong> <span style="color: #dc3545; font-weight: bold;">CRITICAL</span></p>
                            <p style="margin: 5px 0;"><strong>Ticket ID:</strong> {ticket.ticket_id}</p>
                            <p style="margin: 5px 0;"><strong>Reopen Count:</strong> #{ticket.reopen_count}</p>
                            <p style="margin: 5px 0;"><strong>Category:</strong> {ticket.category}</p>
                            <p style="margin: 5px 0;"><strong>User:</strong> {current_user.username} ({current_user.email})</p>
                        </div>
                        
                        <div style="background-color: #fff; padding: 15px; border-radius: 5px; margin: 15px 0;">
                            <h3 style="color: #dc3545; margin-top: 0;">Why User Reopened:</h3>
                            <p style="background-color: #fff3cd; padding: 10px; border-radius: 4px; border-left: 3px solid #ffc107;">
                                {reopen_reason}
                            </p>
                        </div>
                        
                        <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; margin: 15px 0;">
                            <h3 style="margin-top: 0;">Original Issue:</h3>
                            <p>{short_desc}</p>
                        </div>
                        
                        <div style="background-color: #e7f3ff; padding: 15px; border-radius: 5px; margin: 15px 0;">
                            <h3 style="margin-top: 0;">Previous Resolution Attempt:</h3>
                            <p>{ticket.resolution or "No resolution recorded"}</p>
                        </div>
                        
                        <div style="margin-top: 20px; padding: 15px; background-color: #fff; border-radius: 5px; border: 1px solid #dee2e6;">
                            <p style="margin: 0; color: #dc3545; font-weight: bold;">⚠️ This ticket requires immediate attention!</p>
                            <p style="margin: 10px 0 0 0; font-size: 14px;">The user has indicated that the previous resolution did not solve their problem. Please review and provide a new solution.</p>
                        </div>
                        
                        <div style="margin-top: 20px; text-align: center;">
                            <a href="http://localhost:5173/admin"
                               style="display: inline-block; padding: 12px 30px; background-color: #dc3545; color: white; text-decoration: none; border-radius: 5px; font-weight: bold;">
                                View in Admin Portal
                            </a>
                        </div>
                        
                        <p style="margin-top: 20px; font-size: 12px; color: #6c757d; text-align: center;">
                            This is an automated notification from AI IT Service Desk
                        </p>
                    </div>
                </body>
                </html>
                """
                
                plain_body = f"""
                🚨 CRITICAL: Ticket Reopened
                
                Priority: CRITICAL
                Ticket ID: {ticket.ticket_id}
                Reopen Count: #{ticket.reopen_count}
                Category: {ticket.category}
                User: {current_user.username} ({current_user.email})
                
                Why User Reopened:
                {reopen_reason}
                
                Original Issue:
                {short_desc}
                
                Previous Resolution:
                {ticket.resolution or "No resolution recorded"}
                
                ⚠️ This ticket requires immediate attention!
                The user has indicated that the previous resolution did not solve their problem.
                
                View in Admin Portal: http://localhost:5173/admin
                """
                
                email_service.send_email(
                    to_email=admin_email,
                    subject=subject,
                    body=plain_body,
                    html_body=html_body
                )
                
                logger.info(f"📧 CRITICAL reopen notification sent to admin: {admin_email}")
            else:
                logger.warning("⚠️ No admin email configured for reopen notifications")
                
        except Exception as email_error:
            logger.error(f"❌ Failed to send reopen notification to admin: {email_error}")
            # Don't fail the reopen if email fails
    
    # Also send confirmation email to user
    if email_service.enabled:
        try:
            subject = f"Ticket {ticket.ticket_id} Reopened - We're On It!"
            
            short_desc = ticket.description[:100] + "..." if len(ticket.description) > 100 else ticket.description
            
            html_body = f"""
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f8f9fa; border-radius: 8px;">
                    <h2 style="color: #0066cc; margin-top: 0;">Ticket Reopened Successfully</h2>
                    
                    <p>Hi {current_user.username},</p>
                    
                    <p>We've received your request to reopen ticket <strong>{ticket.ticket_id}</strong>. We understand the previous solution didn't fully resolve your issue, and we're committed to helping you.</p>
                    
                    <div style="background-color: #fff; padding: 15px; border-radius: 5px; margin: 15px 0; border-left: 4px solid #dc3545;">
                        <p style="margin: 5px 0;"><strong>New Priority:</strong> <span style="color: #dc3545; font-weight: bold;">CRITICAL</span></p>
                        <p style="margin: 5px 0;"><strong>Status:</strong> Open (Escalated)</p>
                        <p style="margin: 5px 0;"><strong>Your Feedback:</strong></p>
                        <p style="background-color: #fff3cd; padding: 10px; border-radius: 4px; margin: 10px 0;">
                            {reopen_reason}
                        </p>
                    </div>
                    
                    <div style="background-color: #d1ecf1; padding: 15px; border-radius: 5px; margin: 15px 0; border-left: 4px solid #0c5460;">
                        <h3 style="margin-top: 0; color: #0c5460;">What Happens Next?</h3>
                        <ul style="margin: 10px 0; padding-left: 20px;">
                            <li>Your ticket has been escalated to <strong>CRITICAL priority</strong></li>
                            <li>Our admin team has been notified immediately</li>
                            <li>You'll receive a response within the next few hours</li>
                            <li>We'll work to provide a better solution</li>
                        </ul>
                    </div>
                    
                    <p>Thank you for your patience. We're here to help!</p>
                    
                    <div style="margin-top: 20px; text-align: center;">
                        <a href="http://localhost:5173/my-tickets"
                           style="display: inline-block; padding: 12px 30px; background-color: #0066cc; color: white; text-decoration: none; border-radius: 5px; font-weight: bold;">
                            View My Tickets
                        </a>
                    </div>
                    
                    <p style="margin-top: 20px; font-size: 12px; color: #6c757d; text-align: center;">
                        AI IT Service Desk - We're here to help!
                    </p>
                </div>
            </body>
            </html>
            """
            
            plain_body = f"""
            Ticket Reopened Successfully
            
            Hi {current_user.username},
            
            We've received your request to reopen ticket {ticket.ticket_id}. We understand the previous solution didn't fully resolve your issue.
            
            New Priority: CRITICAL
            Status: Open (Escalated)
            
            Your Feedback:
            {reopen_reason}
            
            What Happens Next?
            - Your ticket has been escalated to CRITICAL priority
            - Our admin team has been notified immediately
            - You'll receive a response within the next few hours
            - We'll work to provide a better solution
            
            Thank you for your patience!
            
            View My Tickets: http://localhost:5173/my-tickets
            """
            
            email_service.send_email(
                to_email=current_user.email,
                subject=subject,
                body=plain_body,
                html_body=html_body
            )
            
            logger.info(f"📧 Reopen confirmation sent to user: {current_user.email}")
            
        except Exception as email_error:
            logger.warning(f"⚠️ Failed to send reopen confirmation to user: {email_error}")
    
    return ticket

# Made with Bob
