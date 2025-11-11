"""API routes for the application."""
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta

from app.database import get_db
from app.models import Order, SKU, Report
from app.services.report_processor import ReportProcessor
from app.api.schemas import (
    OrderResponse, SKUResponse, ReportResponse,
    ProfitabilityStats, DashboardStats
)

router = APIRouter()


@router.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Amazon Profitability Tracker API", "version": "1.0.0"}


@router.post("/upload/report", response_model=ReportResponse)
async def upload_report(
    file: UploadFile = File(...),
    report_type: str = "amazon_orders",
    db: Session = Depends(get_db)
):
    """Upload and process an Amazon report."""
    processor = ReportProcessor(db)
    
    try:
        report = await processor.process_upload(file, report_type)
        return report
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/orders", response_model=List[OrderResponse])
async def get_orders(
    skip: int = 0,
    limit: int = 100,
    sku: str = None,
    db: Session = Depends(get_db)
):
    """Get all orders with optional filtering."""
    query = db.query(Order)
    
    if sku:
        query = query.filter(Order.sku == sku)
    
    orders = query.order_by(Order.order_date.desc()).offset(skip).limit(limit).all()
    return orders


@router.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(order_id: str, db: Session = Depends(get_db)):
    """Get a specific order by ID."""
    order = db.query(Order).filter(Order.order_id == order_id).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    return order


@router.get("/skus", response_model=List[SKUResponse])
async def get_skus(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all SKUs."""
    skus = db.query(SKU).offset(skip).limit(limit).all()
    return skus


@router.get("/skus/{sku_code}", response_model=SKUResponse)
async def get_sku(sku_code: str, db: Session = Depends(get_db)):
    """Get a specific SKU by code."""
    sku = db.query(SKU).filter(SKU.sku_code == sku_code).first()
    
    if not sku:
        raise HTTPException(status_code=404, detail="SKU not found")
    
    return sku


@router.get("/skus/{sku_code}/profitability", response_model=ProfitabilityStats)
async def get_sku_profitability(
    sku_code: str,
    start_date: datetime = None,
    end_date: datetime = None,
    db: Session = Depends(get_db)
):
    """Get profitability statistics for a specific SKU."""
    sku = db.query(SKU).filter(SKU.sku_code == sku_code).first()
    
    if not sku:
        raise HTTPException(status_code=404, detail="SKU not found")
    
    # Query orders for this SKU
    query = db.query(Order).filter(Order.sku == sku_code)
    
    if start_date:
        query = query.filter(Order.order_date >= start_date)
    if end_date:
        query = query.filter(Order.order_date <= end_date)
    
    orders = query.all()
    
    # Calculate statistics
    total_revenue = sum(order.sale_price * order.quantity for order in orders)
    total_fees = sum(
        order.amazon_fees + order.referral_fee + order.fba_fee + 
        order.storage_fee + order.other_fees for order in orders
    )
    total_cost = sum(order.product_cost + order.shipping_cost for order in orders)
    total_profit = sum(order.net_profit for order in orders)
    total_units = sum(order.quantity for order in orders)
    
    profit_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0
    
    return {
        "sku_code": sku_code,
        "total_orders": len(orders),
        "total_units_sold": total_units,
        "total_revenue": total_revenue,
        "total_fees": total_fees,
        "total_cost": total_cost,
        "total_profit": total_profit,
        "profit_margin": profit_margin
    }


@router.put("/skus/{sku_code}/costs")
async def update_sku_costs(
    sku_code: str,
    request: dict,
    db: Session = Depends(get_db)
):
    """Update the cost information for a specific SKU."""
    sku = db.query(SKU).filter(SKU.sku_code == sku_code).first()
    
    if not sku:
        raise HTTPException(status_code=404, detail="SKU not found")
    
    # Extract costs from request body
    product_cost = request.get('product_cost', 0.0)
    shipping_cost = request.get('shipping_cost', 0.0)
    
    # Update costs
    sku.default_cost = product_cost
    sku.default_shipping_cost = shipping_cost
    
    # Update all existing orders for this SKU with the new costs
    orders = db.query(Order).filter(Order.sku == sku_code).all()
    for order in orders:
        order.product_cost = product_cost
        order.shipping_cost = shipping_cost
        order.calculate_profit()  # Recalculate profit with new costs
    
    # Update SKU statistics
    sku.update_statistics()
    
    db.commit()
    
    return {"message": f"Costs updated for SKU {sku_code}", "product_cost": product_cost, "shipping_cost": shipping_cost}


@router.get("/currency")
async def get_currency(db: Session = Depends(get_db)):
    """Get the currency used in the most recent report."""
    latest_report = db.query(Report).order_by(Report.uploaded_at.desc()).first()
    if latest_report and latest_report.currency:
        return {"currency": latest_report.currency}
    return {"currency": "USD"}  # Default


@router.get("/reports", response_model=List[ReportResponse])
async def get_reports(db: Session = Depends(get_db)):
    """Get all uploaded reports."""
    reports = db.query(Report).order_by(Report.uploaded_at.desc()).all()
    return reports


@router.get("/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    days: int = 30,
    db: Session = Depends(get_db)
):
    """Get dashboard statistics for the specified time period."""
    start_date = datetime.utcnow() - timedelta(days=days)
    
    orders = db.query(Order).filter(Order.order_date >= start_date).all()
    
    total_revenue = sum(order.sale_price * order.quantity for order in orders)
    total_fees = sum(
        order.amazon_fees + order.referral_fee + order.fba_fee + 
        order.storage_fee + order.other_fees for order in orders
    )
    total_cost = sum(order.product_cost + order.shipping_cost for order in orders)
    total_profit = sum(order.net_profit for order in orders)
    
    profit_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0
    
    # Top performing SKUs
    sku_profits = {}
    for order in orders:
        if order.sku not in sku_profits:
            sku_profits[order.sku] = 0
        sku_profits[order.sku] += order.net_profit
    
    top_skus = sorted(sku_profits.items(), key=lambda x: x[1], reverse=True)[:5]
    
    # Loss-making SKUs
    loss_skus = sorted(sku_profits.items(), key=lambda x: x[1])[:5]
    loss_skus = [(sku, profit) for sku, profit in loss_skus if profit < 0]
    
    return {
        "total_orders": len(orders),
        "total_revenue": total_revenue,
        "total_fees": total_fees,
        "total_cost": total_cost,
        "total_profit": total_profit,
        "profit_margin": profit_margin,
        "top_performing_skus": [{"sku": sku, "profit": profit} for sku, profit in top_skus],
        "loss_making_skus": [{"sku": sku, "profit": profit} for sku, profit in loss_skus],
        "period_days": days
    }

