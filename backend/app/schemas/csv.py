"""
CSV processing-related Pydantic schemas
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class ColumnAnalysis(BaseModel):
    column_name: str
    data_type: str
    missing_values: int
    missing_percentage: float
    unique_values: int
    suggestions: List[str] = []
    recommended_action: Optional[str] = None
    confidence_score: Optional[int] = None  # 0-100
    is_problematic: bool = False
    feature_importance: Optional[float] = None

class DatasetQualityMetrics(BaseModel):
    overall_score: int  # 0-100
    has_duplicates: bool
    duplicate_count: int
    missing_data_percentage: float
    class_imbalance_detected: bool
    recommendations: List[str]

class AnalysisResponse(BaseModel):
    filename: str
    row_count: int
    column_count: int
    column_analysis: List[ColumnAnalysis]
    quality_metrics: DatasetQualityMetrics
    file_id: Optional[int] = None
    processing_time_ms: Optional[int] = None

class ProcessingAction(BaseModel):
    column: str
    action: str
    value: Optional[Any] = None
    confidence: Optional[int] = None

class ProcessRequest(BaseModel):
    actions: List[ProcessingAction]
    file_id: int

class ProcessingJobStatus(BaseModel):
    job_id: int
    status: str  # queued, running, completed, failed, partially_completed
    progress_percentage: int
    error_message: Optional[str] = None
    started_at: str
    completed_at: Optional[str] = None