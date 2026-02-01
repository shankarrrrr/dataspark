"""
Job-related database models
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from ..core.database import Base

class DataProcessingJob(Base):
    __tablename__ = "data_processing_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    file_upload_id = Column(Integer, ForeignKey("file_uploads.id", ondelete="CASCADE"), index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    actions_applied = Column(JSON, nullable=False)
    processing_status = Column(String(20), default="queued", index=True)  # queued, running, completed, failed, partially_completed
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    error_message = Column(Text)
    output_filename = Column(String(255))
    progress_percentage = Column(Integer, default=0)
    
    file_upload = relationship("FileUpload", back_populates="processing_jobs")
    user = relationship("User", back_populates="processing_jobs")

class ImageDatasetJob(Base):
    __tablename__ = "image_dataset_jobs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    original_zip_filename = Column(String(255), nullable=False)
    storage_path = Column(String(512), nullable=False, unique=True)
    image_count = Column(Integer)
    processing_status = Column(String(20), default="queued", index=True)  # queued, running, completed, failed, partially_completed
    actions_applied = Column(JSON)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    error_message = Column(Text)
    output_zip_path = Column(String(512))
    progress_percentage = Column(Integer, default=0)
    
    # Image analysis results
    corrupted_images = Column(Integer, default=0)
    formats_detected = Column(JSON)
    resolution_stats = Column(JSON)
    
    user = relationship("User", back_populates="image_dataset_jobs")