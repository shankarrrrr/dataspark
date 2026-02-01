"""
Common response schemas
"""
from typing import Any, Optional, List, Dict
from pydantic import BaseModel

class SuccessResponse(BaseModel):
    success: bool = True
    message: str
    data: Optional[Any] = None

class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    details: Optional[str] = None

class HealthResponse(BaseModel):
    status: str
    database: str
    timestamp: str
    version: str

class UploadHistoryItem(BaseModel):
    id: int
    filename: str
    file_size: int
    row_count: Optional[int]
    column_count: Optional[int]
    upload_timestamp: str
    status: str
    quality_score: Optional[int]

class UploadHistoryResponse(BaseModel):
    uploads: List[UploadHistoryItem]
    total_count: int

class AnalyticsResponse(BaseModel):
    total_uploads: int
    total_processing_jobs: int
    success_rate: float
    avg_processing_time_ms: Optional[float]
    most_common_actions: List[Dict[str, Any]]
    files_processed_today: int