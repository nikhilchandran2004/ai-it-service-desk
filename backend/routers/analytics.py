"""
Admin Analytics Router
- Root Cause Clustering (identify common issue patterns)
- Duplicate Detection (find duplicate tickets from same user)
"""

import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict, Any, Optional
from backend.database import get_db
from backend.models.ticket import Ticket
from backend.models.user import User
from backend.tools.advanced_tools import DuplicateDetector, RootCauseClusterer
from backend.auth.dependencies import get_current_user, get_current_active_admin

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/admin/analytics", tags=["Admin Analytics"])

# Initialize tools
duplicate_detector = DuplicateDetector()
root_cause_clusterer = RootCauseClusterer()


@router.get("/clusters")
async def get_root_cause_clusters(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_admin)
):
    """
    Get root cause clusters - groups tickets by common issues
    Shows top issue patterns across all users
    """
    try:
        # Get all tickets (or filter by date range if needed)
        tickets = db.query(Ticket).all()
        
        if len(tickets) < 5:
            return {
                "clusters": [],
                "message": "Not enough tickets for clustering (minimum 5 required)",
                "total_tickets": len(tickets)
            }
        
        # Prepare ticket descriptions
        ticket_data = []
        for ticket in tickets:
            ticket_data.append({
                "ticket_id": ticket.ticket_id,
                "description": ticket.description,
                "category": ticket.category,
                "priority": ticket.priority,
                "status": ticket.status,
                "created_at": ticket.created_at.isoformat() if ticket.created_at else None
            })
        
        # Cluster tickets (5 clusters by default)
        n_clusters = min(5, len(tickets) // 2)  # At least 2 tickets per cluster
        clusters = root_cause_clusterer.cluster_tickets(
            tickets=[t["description"] for t in ticket_data],
            n_clusters=n_clusters
        )
        
        # Format clusters with ticket details
        cluster_results = []
        for cluster_id, cluster_info in clusters.items():
            ticket_indices = cluster_info["ticket_indices"]
            cluster_tickets = [ticket_data[i] for i in ticket_indices]
            
            # Count by category and priority
            categories = {}
            priorities = {}
            statuses = {}
            
            for t in cluster_tickets:
                categories[t["category"]] = categories.get(t["category"], 0) + 1
                priorities[t["priority"]] = priorities.get(t["priority"], 0) + 1
                statuses[t["status"]] = statuses.get(t["status"], 0) + 1
            
            cluster_results.append({
                "cluster_id": cluster_id,
                "ticket_count": len(cluster_tickets),
                "common_theme": cluster_info["common_theme"],
                "sample_tickets": cluster_tickets[:3],  # Show first 3 tickets
                "categories": categories,
                "priorities": priorities,
                "statuses": statuses,
                "top_category": max(categories, key=categories.get),
                "top_priority": max(priorities, key=priorities.get)
            })
        
        # Sort by ticket count (descending)
        cluster_results.sort(key=lambda x: x["ticket_count"], reverse=True)
        
        return {
            "clusters": cluster_results,
            "total_tickets": len(tickets),
            "total_clusters": len(cluster_results)
        }
        
    except Exception as e:
        logger.error(f"Error generating clusters: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate clusters: {str(e)}")


@router.get("/duplicates")
async def detect_duplicate_tickets(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_admin)
):
    """
    Detect duplicate tickets from the same user
    Only checks Open tickets to find active duplicates
    """
    try:
        # Get all users with their open tickets
        users = db.query(User).all()
        
        duplicate_groups = []
        
        for user in users:
            # Get user's open tickets
            open_tickets = db.query(Ticket).filter(
                Ticket.user_id == user.id,
                Ticket.status == "Open"
            ).all()
            
            if len(open_tickets) < 2:
                continue  # Need at least 2 tickets to have duplicates
            
            # Check each ticket against others
            checked_pairs = set()
            user_duplicates = []
            
            for i, ticket1 in enumerate(open_tickets):
                for ticket2 in open_tickets[i+1:]:
                    pair_key = tuple(sorted([ticket1.ticket_id, ticket2.ticket_id]))
                    if pair_key in checked_pairs:
                        continue
                    checked_pairs.add(pair_key)
                    
                    # Check if duplicate
                    is_dup, _, similarity = duplicate_detector.is_duplicate(
                        new_ticket=ticket1.description,
                        existing_tickets=[ticket2.description]
                    )
                    
                    if is_dup:
                        user_duplicates.append({
                            "ticket1": {
                                "ticket_id": ticket1.ticket_id,
                                "description": ticket1.description[:150] + "..." if len(ticket1.description) > 150 else ticket1.description,
                                "category": ticket1.category,
                                "priority": ticket1.priority,
                                "created_at": ticket1.created_at.isoformat() if ticket1.created_at else None
                            },
                            "ticket2": {
                                "ticket_id": ticket2.ticket_id,
                                "description": ticket2.description[:150] + "..." if len(ticket2.description) > 150 else ticket2.description,
                                "category": ticket2.category,
                                "priority": ticket2.priority,
                                "created_at": ticket2.created_at.isoformat() if ticket2.created_at else None
                            },
                            "similarity_score": round(similarity * 100, 1)
                        })
            
            if user_duplicates:
                duplicate_groups.append({
                    "user_id": user.id,
                    "user_email": user.email,
                    "user_username": user.username,
                    "duplicate_count": len(user_duplicates),
                    "duplicates": user_duplicates
                })
        
        # Sort by duplicate count (descending)
        duplicate_groups.sort(key=lambda x: x["duplicate_count"], reverse=True)
        
        return {
            "duplicate_groups": duplicate_groups,
            "total_users_with_duplicates": len(duplicate_groups),
            "total_duplicate_pairs": sum(g["duplicate_count"] for g in duplicate_groups)
        }
        
    except Exception as e:
        logger.error(f"Error detecting duplicates: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to detect duplicates: {str(e)}")


@router.get("/insights")
async def get_admin_insights(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_admin)
):
    """
    Combined insights: clusters + duplicates + escalation stats
    """
    try:
        # Get escalation statistics
        escalation_stats = db.query(
            Ticket.escalation_decision,
            func.count(Ticket.id).label('count')
        ).filter(
            Ticket.escalation_decision.isnot(None)
        ).group_by(Ticket.escalation_decision).all()
        
        escalation_data = {
            "escalations": [
                {"decision": stat[0], "count": stat[1]}
                for stat in escalation_stats
            ],
            "total_escalated": sum(stat[1] for stat in escalation_stats)
        }
        
        return {
            "escalation_stats": escalation_data,
            "message": "Use /clusters and /duplicates endpoints for detailed analysis"
        }
        
    except Exception as e:
        logger.error(f"Error generating insights: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate insights: {str(e)}")

# Made with Bob
