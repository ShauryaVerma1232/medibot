"""
Health check endpoints
"""
from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
async def health_check():
    """Basic health check"""
    return {
        "status": "healthy",
        "service": "medical-chatbot",
        "version": "1.0.0"
    }

@router.get("/ready")
async def readiness_check():
    """Readiness check"""
    # Add checks for database, Gemini API, etc.
    return {"status": "ready"}
