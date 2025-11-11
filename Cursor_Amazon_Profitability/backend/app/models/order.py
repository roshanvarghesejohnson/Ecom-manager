"""Order model for tracking individual Amazon orders."""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Order(Base):
    """Order model representing an individual Amazon order."""
    
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(String, index=True, nullable=False)  # Not unique - same order can have multiple items
    sku = Column(String, ForeignKey("skus.sku_code"), index=True)
    order_date = Column(DateTime, nullable=False)
    
    # Financial details
    sale_price = Column(Float, nullable=False)
    quantity = Column(Integer, default=1)
    
    # Amazon fees breakdown
    amazon_fees = Column(Float, default=0.0)
    referral_fee = Column(Float, default=0.0)
    fba_fee = Column(Float, default=0.0)
    storage_fee = Column(Float, default=0.0)
    other_fees = Column(Float, default=0.0)
    
    # Cost and profitability
    product_cost = Column(Float, default=0.0)
    shipping_cost = Column(Float, default=0.0)
    net_profit = Column(Float, default=0.0)
    profit_margin = Column(Float, default=0.0)  # Percentage
    
    # Metadata
    marketplace = Column(String, default="Amazon")
    platform = Column(String, default="Amazon")
    status = Column(String, default="completed")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    sku_relationship = relationship("SKU", back_populates="orders")
    report_id = Column(Integer, ForeignKey("reports.id"))
    report = relationship("Report", back_populates="orders")
    
    def calculate_profit(self):
        """Calculate net profit and margin."""
        # Safely handle None values by converting to 0.0
        amazon_fees = self.amazon_fees or 0.0
        referral_fee = self.referral_fee or 0.0
        fba_fee = self.fba_fee or 0.0
        storage_fee = self.storage_fee or 0.0
        other_fees = self.other_fees or 0.0
        product_cost = self.product_cost or 0.0
        shipping_cost = self.shipping_cost or 0.0
        sale_price = self.sale_price or 0.0
        quantity = self.quantity or 1
        
        total_fees = amazon_fees + referral_fee + fba_fee + storage_fee + other_fees
        total_cost = product_cost + shipping_cost
        
        self.net_profit = (sale_price * quantity) - total_fees - total_cost
        
        if sale_price > 0:
            self.profit_margin = (self.net_profit / (sale_price * quantity)) * 100
        else:
            self.profit_margin = 0.0

