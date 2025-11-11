"""Pydantic schemas for API request/response validation."""
from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional


class OrderResponse(BaseModel):
    """Order response schema."""
    id: int
    order_id: str
    sku: str
    order_date: datetime
    sale_price: float
    quantity: int
    amazon_fees: float
    referral_fee: float
    fba_fee: float
    storage_fee: float
    other_fees: float
    product_cost: float
    shipping_cost: float
    net_profit: float
    profit_margin: float
    marketplace: str
    platform: str
    status: str
    
    class Config:
        from_attributes = True


class SKUResponse(BaseModel):
    """SKU response schema."""
    id: int
    sku_code: str
    product_name: str
    asin: Optional[str]
    default_cost: float
    default_shipping_cost: float
    total_units_sold: int
    total_revenue: float
    total_profit: float
    average_profit_margin: float
    category: Optional[str]
    
    class Config:
        from_attributes = True


class ReportResponse(BaseModel):
    """Report response schema."""
    id: int
    filename: str
    report_type: str
    platform: str
    status: str
    total_orders: int
    total_revenue: float
    total_fees: float
    total_profit: float
    uploaded_at: datetime
    processed_at: Optional[datetime]
    error_message: Optional[str]
    
    class Config:
        from_attributes = True


class ProfitabilityStats(BaseModel):
    """Profitability statistics schema."""
    sku_code: str
    total_orders: int
    total_units_sold: int
    total_revenue: float
    total_fees: float
    total_cost: float
    total_profit: float
    profit_margin: float


class SKUPerformance(BaseModel):
    """SKU performance schema."""
    sku: str
    profit: float


class DashboardStats(BaseModel):
    """Dashboard statistics schema."""
    total_orders: int
    total_revenue: float
    total_fees: float
    total_cost: float
    total_profit: float
    profit_margin: float
    top_performing_skus: List[SKUPerformance]
    loss_making_skus: List[SKUPerformance]
    period_days: int







