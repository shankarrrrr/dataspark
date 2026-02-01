"""
Analytics and history API endpoints
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from datetime import datetime, timedelta

from ..core.database import get_db
from ..api.auth import get_current_user
from ..models.file import FileUpload
from ..models.job import DataProcessingJob, ImageDatasetJob
from ..schemas.response import UploadHistoryResponse, UploadHistoryItem, AnalyticsResponse

router = APIRouter()

@router.get("/history", response_model=UploadHistoryResponse)
async def get_upload_history(
    limit: int = Query(50, ge=1, le=100),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's upload history"""
    uploads = db.query(FileUpload).filter(
        FileUpload.user_id == current_user.id
    ).order_by(desc(FileUpload.upload_timestamp)).limit(limit).all()
    
    total_count = db.query(func.count(FileUpload.id)).filter(
        FileUpload.user_id == current_user.id
    ).scalar()
    
    history_items = [
        UploadHistoryItem(
            id=u.id,
            filename=u.original_filename,
            file_size=u.file_size,
            row_count=u.row_count,
            column_count=u.column_count,
            upload_timestamp=u.upload_timestamp.isoformat() if u.upload_timestamp else None,
            status=u.status,
            quality_score=u.quality_score
        )
        for u in uploads
    ]
    
    return UploadHistoryResponse(
        uploads=history_items,
        total_count=total_count
    )

@router.get("/analytics", response_model=AnalyticsResponse)
async def get_analytics(
    days: int = Query(30, ge=1, le=365),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user analytics"""
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Total uploads
    total_uploads = db.query(func.count(FileUpload.id)).filter(
        FileUpload.user_id == current_user.id,
        FileUpload.upload_timestamp >= start_date
    ).scalar() or 0
    
    # Total processing jobs
    total_jobs = db.query(func.count(DataProcessingJob.id)).filter(
        DataProcessingJob.user_id == current_user.id,
        DataProcessingJob.started_at >= start_date
    ).scalar() or 0
    
    # Successful jobs
    successful_jobs = db.query(func.count(DataProcessingJob.id)).filter(
        DataProcessingJob.user_id == current_user.id,
        DataProcessingJob.started_at >= start_date,
        DataProcessingJob.processing_status == 'completed'
    ).scalar() or 0
    
    # Success rate
    success_rate = (successful_jobs / total_jobs * 100) if total_jobs > 0 else 0
    
    # Files processed today
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    files_today = db.query(func.count(FileUpload.id)).filter(
        FileUpload.user_id == current_user.id,
        FileUpload.upload_timestamp >= today_start
    ).scalar() or 0
    
    # Most common actions (placeholder)
    most_common_actions = [
        {"action": "impute_mean", "count": 45},
        {"action": "scale_standard", "count": 32},
        {"action": "one_hot_encode", "count": 28}
    ]
    
    return AnalyticsResponse(
        total_uploads=total_uploads,
        total_processing_jobs=total_jobs,
        success_rate=round(success_rate, 2),
        avg_processing_time_ms=None,  # TODO: Calculate from analytics table
        most_common_actions=most_common_actions,
        files_processed_today=files_today
    )