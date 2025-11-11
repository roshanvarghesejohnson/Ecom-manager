"""Report model for tracking uploaded files."""
from sqlalchemy import Column, Integer, String, DateTime, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Report(Base):
    """Report model representing an uploaded Amazon report."""
    
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    report_type = Column(String, nullable=False)  # e.g., "amazon_orders", "amazon_fees"
    platform = Column(String, default="Amazon")
    
    # Report date range
    report_start_date = Column(DateTime)
    report_end_date = Column(DateTime)
    
    # Currency
    currency = Column(String, default="USD")
    
    # Processing status
    status = Column(String, default="pending")  # pending, processing, completed, failed
    error_message = Column(String)
    
    # Summary statistics
    total_orders = Column(Integer, default=0)
    total_revenue = Column(Float, default=0.0)
    total_fees = Column(Float, default=0.0)
    total_profit = Column(Float, default=0.0)
    
    # Metadata
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime)
    
    # Relationship
    orders = relationship("Order", back_populates="report")

