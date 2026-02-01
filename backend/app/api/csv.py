"""
CSV processing API endpoints
"""
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
import pandas as pd
from io import StringIO
import os
from uuid import uuid4

from ..core.database import get_db
from ..core.config import settings
from ..services.csv_service import CSVService
from ..schemas.csv import AnalysisResponse, ProcessRequest
from ..api.auth import get_current_user

router = APIRouter()

# Ensure upload directory exists
os.makedirs(settings.UPLOAD_DIR_CSV, exist_ok=True)

@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_csv(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Analyze CSV file with AI-powered insights"""
    if not file.filename.lower().endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")
    
    # Save file
    storage_path = os.path.join(settings.UPLOAD_DIR_CSV, f"{uuid4().hex}_{file.filename}")
    with open(storage_path, "wb") as f:
        f.write(contents)
    
    # Create file upload record
    db_file_upload = CSVService.create_file_upload(
        db, file.filename, contents, current_user.id, storage_path
    )
    
    try:
        # Parse CSV
        content_str = contents.decode('utf-8')
        df = pd.read_csv(StringIO(content_str))
        
        if df.empty:
            raise HTTPException(status_code=400, detail="CSV file is empty or could not be parsed")
        
        # Analyze dataset
        row_count, col_count = df.shape
        quality_score, quality_metrics = CSVService.calculate_quality_score(df)
        
        # Analyze each column
        column_analyses = [CSVService.analyze_column(df, col) for col in df.columns]
        
        # Update file record with quality metrics
        db_file_upload.quality_score = quality_score
        db_file_upload.has_duplicates = quality_metrics.has_duplicates
        db_file_upload.has_missing_values = quality_metrics.missing_data_percentage > 0
        db_file_upload.row_count = row_count
        db_file_upload.column_count = col_count
        db.commit()
        
        return AnalysisResponse(
            filename=file.filename,
            row_count=row_count,
            column_count=col_count,
            column_analysis=column_analyses,
            quality_metrics=quality_metrics,
            file_id=db_file_upload.id
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@router.post("/process")
async def process_csv(
    request: ProcessRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Process CSV with selected actions"""
    from ..models.file import FileUpload
    from ..models.job import DataProcessingJob
    from starlette.responses import StreamingResponse
    from io import BytesIO
    import pandas as pd
    
    job_id = None
    
    try:
        # Get file record
        file_record = db.query(FileUpload).filter(
            FileUpload.id == request.file_id,
            FileUpload.user_id == current_user.id
        ).first()
        
        if not file_record or not file_record.storage_path:
            raise HTTPException(status_code=404, detail="Original file not found")
        
        # Create processing job
        actions_for_db = [action.model_dump() for action in request.actions]
        db_job = DataProcessingJob(
            file_upload_id=request.file_id,
            user_id=current_user.id,
            actions_applied=actions_for_db,
            processing_status='running'
        )
        db.add(db_job)
        db.commit()
        db.refresh(db_job)
        job_id = db_job.id
        
        # Load and process CSV
        df = pd.read_csv(file_record.storage_path)
        processed_df = CSVService.process_csv_actions(df, actions_for_db)
        
        # Generate output
        output = BytesIO()
        processed_df.to_csv(output, index=False)
        output.seek(0)
        
        # Update job status
        db_job.processing_status = 'completed'
        db_job.output_filename = f"cleaned_{request.file_id}.csv"
        db.commit()
        
        return StreamingResponse(
            output,
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename=cleaned_file_{request.file_id}.csv"
            }
        )
        
    except Exception as e:
        if job_id:
            db_job = db.query(DataProcessingJob).filter(DataProcessingJob.id == job_id).first()
            if db_job:
                db_job.processing_status = 'failed'
                db_job.error_message = str(e)
                db.commit()
        
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")