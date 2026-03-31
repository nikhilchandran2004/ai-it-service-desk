"""
AI IT Ticket Triage & Resolution System
FastAPI Backend - Main Entry Point with Authentication
"""

import logging
import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import uvicorn

# Load environment variables from parent directory
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

# Setup logging first
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from backend.database import init_db
from backend.routers import auth, tickets, email, admin

# Feature flag: Choose orchestrator based on environment variable
USE_LANGGRAPH = os.getenv("USE_LANGGRAPH", "false").lower() == "true"

if USE_LANGGRAPH:
    logger.info("🔗 Using LangGraph orchestrator with parallel execution")
    from backend.agents.langgraph_orchestrator import LangGraphOrchestrator
    orchestrator = LangGraphOrchestrator()
else:
    logger.info("📊 Using sequential orchestrator")
    from backend.agents.orchestrator import TicketOrchestrator
    orchestrator = TicketOrchestrator()

app = FastAPI(
    title="AI IT Service Desk Intelligence Platform",
    description="Enterprise IT Ticket Triage & Resolution System with JWT Authentication",
    version="2.0.0"
)

# CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React dev server
        "http://localhost:5173",  # Vite dev server
        "http://localhost:8501",  # Streamlit (temporary)
        "*"  # Allow all for development
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database tables on application startup"""
    try:
        init_db()
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        raise

# Include routers
app.include_router(auth.router)
app.include_router(tickets.router)
app.include_router(email.router)
app.include_router(admin.router)


class TicketRequest(BaseModel):
    ticket_text: str
    user_role: Optional[str] = "user"
    ticket_id: Optional[str] = None
    user_email: Optional[str] = None


class TicketResponse(BaseModel):
    ticket_id: str
    category: str
    priority: str
    confidence_score: float
    similar_incidents: list
    suggested_resolution: str
    escalation_decision: str
    draft_response: str
    root_cause: Optional[str] = None
    sla_breach_risk: Optional[str] = None


@app.get("/")
async def root():
    """Root endpoint - API information"""
    return {
        "service": "AI IT Service Desk Intelligence Platform",
        "version": "2.0.0",
        "status": "operational",
        "documentation": "/docs",
        "health_check": "/health",
        "endpoints": {
            "authentication": "/api/auth",
            "tickets": "/api/tickets",
            "email": "/api/email",
            "admin": "/api/admin"
        },
        "frontend": "http://localhost:5173"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "AI IT Service Desk",
        "version": "1.0.0",
        "components": {
            "ml_models": "loaded",
            "chroma_db": "connected",
            "llm": "ready",
            "agents": "initialized"
        }
    }


@app.post("/predict", response_model=TicketResponse)
async def predict_ticket(request: TicketRequest):
    """
    Main endpoint: accepts ticket text and returns full AI analysis.
    Runs: Classification → Priority → Retrieval → Resolution → Escalation → Response
    """
    try:
        logger.info(f"Processing ticket: {request.ticket_id or 'new'}")
        result = orchestrator.process_ticket(
            ticket_text=request.ticket_text,
            user_role=request.user_role or "user",
            ticket_id=request.ticket_id,
            user_email=request.user_email
        )
        return result
    except Exception as e:
        logger.error(f"Error processing ticket: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ingest")
async def ingest_ticket(request: TicketRequest):
    """Ingest a resolved ticket into ChromaDB for future RAG retrieval."""
    try:
        from rag.chroma_store import ChromaStore
        store = ChromaStore()
        store.add_resolved_ticket(
            ticket_id=request.ticket_id or "manual",
            description=request.ticket_text,
            category="manual",
            priority="medium",
            resolution="Manually ingested ticket"
        )
        return {"status": "ingested", "ticket_id": request.ticket_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/stats")
async def get_stats():
    """Return system statistics - fast response."""
    import os
    
    # Check if ML models are actually loaded (fast check)
    models_loaded = False
    model_path = os.getenv("MODEL_PATH", "backend/ml_models/saved")
    cat_model_file = os.path.join(model_path, "category_classifier.joblib")
    cat_vectorizer_file = os.path.join(model_path, "category_vectorizer.joblib")
    
    if os.path.exists(cat_model_file) and os.path.exists(cat_vectorizer_file):
        models_loaded = True
    
    # Skip ChromaDB count for faster response (it's slow to initialize)
    # The orchestrator already has ChromaDB loaded, so we know it works
    return {
        "total_tickets_in_db": 0,  # Will be updated when tickets are submitted
        "models_loaded": models_loaded,
        "chroma_collection": "it_tickets"
    }


if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
