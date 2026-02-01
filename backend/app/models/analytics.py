"""
Analytics-related database models
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

from ..core.database import Base

class UsageAnalytics(Base):
    __tablename__ = "usage_analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), index=True)
    action_type = Column(String(50), nullable=False)
    file_upload_id = Column(Integer, ForeignKey("file_uploads.id", ondelete="SET NULL"))
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    event_details = Column(JSON)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    processing_time_ms = Column(Integer)  # Track performance
    
    user = relationship("User", back_populates="analytics")
    file_upload = relationship("FileUpload", back_populates="analytics")