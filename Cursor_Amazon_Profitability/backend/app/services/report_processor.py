"""Service for processing uploaded Amazon reports."""
import pandas as pd
import aiofiles
from pathlib import Path
from datetime import datetime
from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.models import Order, SKU, Report
from app.config import settings


class ReportProcessor:
    """Process uploaded Amazon reports."""
    
    def __init__(self, db: Session):
        self.db = db
        self.upload_dir = Path(settings.upload_dir)
        self.upload_dir.mkdir(exist_ok=True)
    
    async def process_upload(self, file: UploadFile, report_type: str) -> Report:
        """Process an uploaded report file."""
        # Save file
        file_path = self.upload_dir / f"{datetime.utcnow().timestamp()}_{file.filename}"
        
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Create report record
        report = Report(
            filename=file.filename,
            file_path=str(file_path),
            report_type=report_type,
            status="processing"
        )
        self.db.add(report)
        self.db.commit()
        
        try:
            # Process the file based on type
            if report_type == "amazon_orders":
                await self._process_amazon_orders(file_path, report)
            elif report_type == "amazon_fees":
                await self._process_amazon_fees(file_path, report)
            else:
                raise ValueError(f"Unsupported report type: {report_type}")
            
            report.status = "completed"
            report.processed_at = datetime.utcnow()
            
        except Exception as e:
            report.status = "failed"
            report.error_message = str(e)
            raise
        
        finally:
            self.db.commit()
        
        return report
    
    async def _process_amazon_orders(self, file_path: Path, report: Report):
        """Process Amazon orders report."""
        # Read the file (supports CSV and Excel)
        if file_path.suffix.lower() in ['.xlsx', '.xls']:
            df = pd.read_excel(file_path)
        else:
            # Amazon CSV files typically have 11 rows of metadata before the headers
            # Skip those rows and use row 11 (0-indexed) as the header
            try:
                df = pd.read_csv(file_path, skiprows=11)
            except:
                # Fallback: try without skipping rows
                df = pd.read_csv(file_path)
        
        # Detect currency from the file
        currency = self._detect_currency(file_path)
        report.currency = currency
        
        # Column mapping for Amazon Monthly Unified Transaction report
        column_mapping = {
            'order id': 'order_id',
            'Sku': 'sku',
            'date/time': 'order_date',
            'product sales': 'sale_price',
            'quantity': 'quantity',
            'selling fees': 'selling_fees',
            'fba fees': 'fba_fees',
            'other transaction fees': 'other_fees',
            'description': 'description',
            'type': 'transaction_type',
        }
        
        # Rename columns if they exist
        df = df.rename(columns={k: v for k, v in column_mapping.items() if k in df.columns})
        
        # Filter to only process actual orders (not refunds, transfers, etc.)
        if 'transaction_type' in df.columns:
            df = df[df['transaction_type'].str.lower() == 'order']
        
        orders_processed = 0
        total_revenue = 0.0
        total_profit = 0.0
        total_fees_sum = 0.0
        
        for _, row in df.iterrows():
            # Skip rows without order_id or sku
            order_id = row.get('order_id')
            sku_code = row.get('sku')
            
            if pd.isna(order_id) or pd.isna(sku_code) or not str(sku_code).strip():
                continue
            
            order_id = str(order_id).strip()
            sku_code = str(sku_code).strip()
            
            # Get or create SKU
            sku = self.db.query(SKU).filter(SKU.sku_code == sku_code).first()
            
            if not sku:
                sku = SKU(
                    sku_code=sku_code,
                    product_name=str(row.get('description', sku_code))
                )
                self.db.add(sku)
                self.db.flush()
            
            # Parse order date
            order_date = row.get('order_date')
            if isinstance(order_date, str):
                try:
                    order_date = pd.to_datetime(order_date, format='%d %b %Y %I:%M:%S %p UTC')
                except:
                    try:
                        order_date = pd.to_datetime(order_date)
                    except:
                        order_date = datetime.utcnow()
            elif pd.isna(order_date):
                order_date = datetime.utcnow()
            
            # Parse numeric values safely
            def safe_float(value, default=0.0):
                try:
                    if pd.isna(value):
                        return default
                    return float(value)
                except (ValueError, TypeError):
                    return default
            
            def safe_int(value, default=1):
                try:
                    if pd.isna(value):
                        return default
                    return int(float(value))
                except (ValueError, TypeError):
                    return default
            
            # Extract financial data
            sale_price = safe_float(row.get('sale_price'), 0.0)
            quantity = safe_int(row.get('quantity'), 1)
            selling_fees = abs(safe_float(row.get('selling_fees'), 0.0))
            fba_fees = abs(safe_float(row.get('fba_fees'), 0.0))
            other_fees = abs(safe_float(row.get('other_fees'), 0.0))
            
            # Calculate total fees
            total_amazon_fees = selling_fees + fba_fees + other_fees
            product_cost = safe_float(row.get('product_cost'), sku.default_cost or 0.0)
            shipping_cost = safe_float(row.get('shipping_cost'), sku.default_shipping_cost or 0.0)
            
            # Check if this exact order line item already exists (to avoid duplicates on re-upload)
            existing_order = self.db.query(Order).filter(
                Order.order_id == order_id,
                Order.sku == sku_code,
                Order.order_date == order_date
            ).first()
            
            if existing_order:
                # Skip duplicate - already processed
                continue
            
            # Create order
            order = Order(
                order_id=order_id,
                sku=sku_code,
                order_date=order_date,
                sale_price=sale_price,
                quantity=quantity,
                amazon_fees=total_amazon_fees,
                referral_fee=selling_fees,
                fba_fee=fba_fees,
                other_fees=other_fees,
                product_cost=product_cost,
                shipping_cost=shipping_cost,
                report_id=report.id
            )
            
            # Calculate profit
            order.calculate_profit()
            
            self.db.add(order)
            
            orders_processed += 1
            total_revenue += order.sale_price * order.quantity
            total_profit += order.net_profit
            total_fees_sum += order.amazon_fees
        
        # Update report statistics
        report.total_orders = orders_processed
        report.total_revenue = total_revenue
        report.total_profit = total_profit
        report.total_fees = total_fees_sum
        
        # Update SKU statistics
        skus = self.db.query(SKU).all()
        for sku in skus:
            sku.update_statistics()
        
        self.db.commit()
    
    def _detect_currency(self, file_path: Path) -> str:
        """Detect currency from the file content."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                # Read first 20 lines to check for currency info
                for i, line in enumerate(f):
                    if i > 20:
                        break
                    line_lower = line.lower()
                    if 'inr' in line_lower or 'rupees' in line_lower or '₹' in line:
                        return 'INR'
                    elif 'usd' in line_lower or 'dollars' in line_lower or '$' in line:
                        return 'USD'
                    elif 'eur' in line_lower or 'euros' in line_lower or '€' in line:
                        return 'EUR'
                    elif 'gbp' in line_lower or 'pounds' in line_lower or '£' in line:
                        return 'GBP'
        except:
            pass
        
        # Default to USD if not detected
        return 'USD'
    
    async def _process_amazon_fees(self, file_path: Path, report: Report):
        """Process Amazon fees report (settlement report)."""
        # Similar to above, but focused on fee details
        # This would parse Amazon's settlement reports which have detailed fee breakdowns
        pass

