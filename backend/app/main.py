"""
DataSpark AI Preprocessing API - Main Application
"""
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from contextlib import asynccontextmanager
import logging

from .core.config import settings
from .core.database import init_database, check_database_connection
from .core.logging import setup_logging
from .api import auth, csv, image, health, analytics

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting DataSpark API...")
    
    if not init_database():
        logger.error("Failed to initialize database")
        raise RuntimeError("Database initialization failed")
    
    if not check_database_connection():
        logger.error("Database connection check failed")
        raise RuntimeError("Database connection failed")
    
    logger.info("DataSpark API started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down DataSpark API...")

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(csv.router, prefix="/csv", tags=["CSV Processing"])
app.include_router(image.router, prefix="/images", tags=["Image Processing"])
app.include_router(analytics.router, prefix="/api", tags=["Analytics"])
app.include_router(health.router, tags=["Health"])

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to DataSpark AI Preprocessing API",
        "version": settings.APP_VERSION,
        "docs": "/docs" if settings.DEBUG else "Documentation disabled in production"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )