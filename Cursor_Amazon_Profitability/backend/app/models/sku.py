"""SKU model for product tracking."""
from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class SKU(Base):
    """SKU model representing a product."""
    
    __tablename__ = "skus"
    
    id = Column(Integer, primary_key=True, index=True)
    sku_code = Column(String, unique=True, index=True, nullable=False)
    product_name = Column(String, nullable=False)
    asin = Column(String, index=True)
    
    # Default costs
    default_cost = Column(Float, default=0.0)
    default_shipping_cost = Column(Float, default=0.0)
    
    # Statistics
    total_units_sold = Column(Integer, default=0)
    total_revenue = Column(Float, default=0.0)
    total_profit = Column(Float, default=0.0)
    average_profit_margin = Column(Float, default=0.0)
    
    # Metadata
    category = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    orders = relationship("Order", back_populates="sku_relationship")
    
    def update_statistics(self):
        """Update SKU statistics from associated orders."""
        if not self.orders:
            return
        
        # Safely handle None values in orders
        self.total_units_sold = sum((order.quantity or 0) for order in self.orders)
        self.total_revenue = sum(((order.sale_price or 0.0) * (order.quantity or 0)) for order in self.orders)
        self.total_profit = sum((order.net_profit or 0.0) for order in self.orders)
        
        if self.total_revenue and self.total_revenue > 0:
            self.average_profit_margin = (self.total_profit / self.total_revenue) * 100
        else:
            self.average_profit_margin = 0.0

