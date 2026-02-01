"""
Image processing API endpoints
"""
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os
from uuid import uuid4
from datetime import datetime

from ..core.database import get_db
from ..core.config import settings
from ..services.image_service import ImageService
from ..schemas.image import ImageAnalysisSummary, ImageProcessRequest, ImageJobStatus
from ..api.auth import get_current_user
from ..models.job import ImageDatasetJob

router = APIRouter()

# Ensure upload directory exists
os.makedirs(settings.UPLOAD_DIR_IMAGES, exist_ok=True)

@router.post("/analyze", response_model=ImageAnalysisSummary)
async def analyze_image_dataset(
    file: UploadFile = File(...),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze image dataset from ZIP file"""
    if not file.filename.lower().endswith('.zip'):
        raise HTTPException(status_code=400, detail="Only .zip files are supported")
    
    contents = await file.read()
    
    try:
        # Analyze images
        analysis_data, image_count, corrupted_count = ImageService.analyze_image_dataset(contents)
        
        if image_count == 0:
            raise HTTPException(status_code=400, detail="No valid images found in ZIP archive")
        
        # Save ZIP file
        storage_path = os.path.join(settings.UPLOAD_DIR_IMAGES, f"{uuid4().hex}_{file.filename}")
        with open(storage_path, "wb") as f:
            f.write(contents)
        
        # Create job record
        job = ImageService.create_image_job(
            db=db,
            user_id=current_user.id,
            filename=file.filename,
            storage_path=storage_path,
            image_count=image_count,
            corrupted_count=corrupted_count,
            analysis_data=analysis_data
        )
        
        return ImageAnalysisSummary(
            job_id=job.id,
            filename=file.filename,
            image_count=image_count,
            corrupted_images=corrupted_count,
            formats=analysis_data['formats'],
            dimensions=analysis_data['dimensions'],
            modes=analysis_data['modes'],
            quality_warnings=analysis_data['quality_warnings']
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

def process_images_background(job_id: int, actions: list, db_session: Session):
    """Background task for image processing"""
    try:
        job = db_session.query(ImageDatasetJob).filter(ImageDatasetJob.id == job_id).first()
        if not job:
            return
        
        job.processing_status = "running"
        db_session.commit()
        
        # Process images
        output_path = ImageService.process_image_dataset(job, actions)
        
        # Update job
        job.processing_status = "completed"
        job.completed_at = datetime.utcnow()
        job.output_zip_path = output_path
        db_session.commit()
        
    except Exception as e:
        job.processing_status = "failed"
        job.error_message = str(e)
        db_session.commit()
    finally:
        db_session.close()

@router.post("/process")
async def process_image_dataset(
    request: ImageProcessRequest,
    background_tasks: BackgroundTasks,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Process image dataset with specified actions"""
    job = db.query(ImageDatasetJob).filter(
        ImageDatasetJob.id == request.job_id,
        ImageDatasetJob.user_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Update job with actions
    job.actions_applied = [a.model_dump() for a in request.actions]
    job.processing_status = "queued"
    db.commit()
    
    # Start background processing
    from ..core.database import SessionLocal
    background_tasks.add_task(
        process_images_background,
        request.job_id,
        [a.model_dump() for a in request.actions],
        SessionLocal()
    )
    
    return {
        "message": "Image processing started",
        "job_id": request.job_id,
        "status": "queued"
    }

@router.get("/jobs/{job_id}/status", response_model=ImageJobStatus)
async def get_job_status(
    job_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get image processing job status"""
    job = db.query(ImageDatasetJob).filter(
        ImageDatasetJob.id == job_id,
        ImageDatasetJob.user_id == current_user.id
    ).first()
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return ImageJobStatus(
        job_id=job.id,
        status=job.processing_status,
        progress_percentage=job.progress_percentage,
        error_message=job.error_message,
        started_at=job.started_at.isoformat() if job.started_at else None,
        completed_at=job.completed_at.isoformat() if job.completed_at else None,
        output_available=job.processing_status == "completed" and job.output_zip_path is not None
    )

@router.get("/jobs/{job_id}/download")
async def download_processed_dataset(
    job_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Download processed image dataset"""
    job = db.query(ImageDatasetJob).filter(
        ImageDatasetJob.id == job_id,
        ImageDatasetJob.user_id == current_user.id
    ).first()
    
    if not job or job.processing_status != "completed" or not job.output_zip_path:
        raise HTTPException(status_code=404, detail="Download not ready or job not found")
    
    return FileResponse(
        path=job.output_zip_path,
        filename=f"processed_{job.original_zip_filename}",
        media_type='application/zip'
    )