"""
File-related database models
"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, DECIMAL, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from ..core.database import Base

class FileUpload(Base):
    __tablename__ = "file_uploads"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_size = Column(Integer, nullable=False)
    file_hash = Column(String(64), unique=True, nullable=False, index=True)
    storage_path = Column(String(512))
    row_count = Column(Integer)
    column_count = Column(Integer)
    upload_timestamp = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), default="uploaded")
    is_public = Column(Boolean, default=False)
    
    # Quality metrics
    quality_score = Column(Integer)  # 0-100
    has_duplicates = Column(Boolean, default=False)
    has_missing_values = Column(Boolean, default=False)
    
    user = relationship("User", back_populates="file_uploads")
    analysis_results = relationship("AnalysisResult", back_populates="file_upload", cascade="all, delete-orphan")
    processing_jobs = relationship("DataProcessingJob", back_populates="file_upload", cascade="all, delete-orphan")
    analytics = relationship("UsageAnalytics", back_populates="file_upload")

class AnalysisResult(Base):
    __tablename__ = "analysis_results"
    
    id = Column(Integer, primary_key=True, index=True)
    file_upload_id = Column(Integer, ForeignKey("file_uploads.id", ondelete="CASCADE"), index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    analysis_data = Column(JSON, nullable=False)
    quality_score = Column(Integer)  # Overall dataset quality 0-100
    created_at = Column(DateTime, default=datetime.utcnow)
    
    file_upload = relationship("FileUpload", back_populates="analysis_results")
    user = relationship("User", back_populates="analysis_results")
    column_analyses = relationship("ColumnAnalysis", back_populates="analysis_result", cascade="all, delete-orphan")

class ColumnAnalysis(Base):
    __tablename__ = "column_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_result_id = Column(Integer, ForeignKey("analysis_results.id", ondelete="CASCADE"), index=True)
    column_name = Column(String(255), nullable=False)
    data_type = Column(String(50), nullable=False)
    missing_values = Column(Integer, nullable=False)
    missing_percentage = Column(DECIMAL(5,2), nullable=False)
    unique_values = Column(Integer, nullable=False)
    suggestions = Column(JSON, nullable=False)
    recommended_action = Column(String(100))
    confidence_score = Column(Integer)  # 0-100 confidence in recommendation
    is_problematic = Column(Boolean, default=False)
    feature_importance = Column(DECIMAL(5,4))  # Basic correlation-based importance
    
    analysis_result = relationship("AnalysisResult", back_populates="column_analyses")