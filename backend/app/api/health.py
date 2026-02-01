"""
Health check endpoints
"""
from fastapi import APIRouter
from datetime import datetime

from ..core.database import check_database_connection
from ..core.config import settings
from ..schemas.response import HealthResponse

router = APIRouter()

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    db_healthy = check_database_connection()
    
    return HealthResponse(
        status="healthy" if db_healthy else "degraded",
        database="connected" if db_healthy else "disconnected",
        timestamp=datetime.utcnow().isoformat(),
        version=settings.APP_VERSION
    )