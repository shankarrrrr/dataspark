"""
Image processing-related Pydantic schemas
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class ImageAnalysisSummary(BaseModel):
    job_id: int
    filename: str
    image_count: int
    corrupted_images: int
    formats: Dict[str, int]
    dimensions: Dict[str, int]
    modes: Dict[str, int]
    quality_warnings: List[str] = []

class ImageProcessAction(BaseModel):
    action: str
    params: Optional[Dict[str, Any]] = None

class ImageProcessRequest(BaseModel):
    job_id: int
    actions: List[ImageProcessAction]

class ImageJobStatus(BaseModel):
    job_id: int
    status: str  # queued, running, completed, failed, partially_completed
    progress_percentage: int
    error_message: Optional[str] = None
    started_at: str
    completed_at: Optional[str] = None
    output_available: bool = False