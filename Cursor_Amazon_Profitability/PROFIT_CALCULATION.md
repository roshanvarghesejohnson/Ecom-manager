# Profit Calculation Logic Explained

## Overview

The profit calculation system tracks profitability at two levels:
1. **Order Level**: Individual transaction profitability
2. **SKU Level**: Aggregate profitability across all orders for a product

## Core Formula

```
Net Profit = (Sale Price × Quantity) - Total Amazon Fees - Total Product Costs

Profit Margin = (Net Profit / Revenue) × 100%
```

## Components Breakdown

### 1. Revenue Components
- **Sale Price**: Price customer paid per unit
- **Quantity**: Number of units sold in the order
- **Total Revenue**: `Sale Price × Quantity`

### 2. Amazon Fees (Deductions)
- **Referral Fee**: Amazon's commission (selling fees)
- **FBA Fee**: Fulfillment by Amazon service fees
- **Storage Fee**: Inventory storage charges
- **Other Fees**: Shipping chargebacks, handling fees, etc.
- **Total Fees**: Sum of all Amazon fees

### 3. Product Costs (Deductions)
- **Product Cost**: Your cost to acquire/manufacture the product
- **Shipping Cost**: Your shipping expenses (if any)
- **Total Cost**: `Product Cost + Shipping Cost`

## Calculation Flow

### Step-by-Step Process

1. **Import Order Data**
   ```
   CSV File → Extract: sale_price, quantity, fees
   ```

2. **Get Product Costs**
   ```
   SKU Default Costs → Use if set, otherwise 0
   ```

3. **Calculate Net Profit**
   ```
   net_profit = (sale_price × quantity) - total_fees - total_cost
   ```

4. **Calculate Profit Margin**
   ```
   profit_margin = (net_profit / revenue) × 100
   ```

5. **Aggregate SKU Statistics**
   ```
   total_revenue = sum of all order revenues
   total_profit = sum of all order profits
   average_margin = (total_profit / total_revenue) × 100
   ```

## Real-World Example

### Example Order

**Input Data:**
- Sale Price: ₹475.24
- Quantity: 1 unit
- Referral Fee: ₹26.50
- FBA Fee: ₹11.80
- Other Fees: ₹0.64
- Product Cost: ₹200.00 (set by you)
- Shipping Cost: ₹0.00

**Calculation:**
```
Step 1: Calculate Revenue
Revenue = ₹475.24 × 1 = ₹475.24

Step 2: Calculate Total Fees
Total Fees = ₹26.50 + ₹11.80 + ₹0.64 = ₹38.94

Step 3: Calculate Total Costs
Total Costs = ₹200.00 + ₹0.00 = ₹200.00

Step 4: Calculate Net Profit
Net Profit = ₹475.24 - ₹38.94 - ₹200.00 = ₹236.30

Step 5: Calculate Profit Margin
Profit Margin = (₹236.30 / ₹475.24) × 100 = 49.75%
```

**Result:**
- Net Profit: ₹236.30 ✅
- Profit Margin: 49.75% ✅

## Loss-Making Example

**Input Data:**
- Sale Price: ₹300.00
- Quantity: 1
- Amazon Fees: ₹50.00
- Product Cost: ₹280.00
- Shipping Cost: ₹0.00

**Calculation:**
```
Net Profit = ₹300.00 - ₹50.00 - ₹280.00 = -₹30.00

Profit Margin = (-₹30.00 / ₹300.00) × 100 = -10%
```

**Result:**
- Net Profit: -₹30.00 ❌ (Loss!)
- Profit Margin: -10% ❌

## SKU-Level Aggregation

### Example: TSHIRT01_DXL

**Orders:**
- Order 1: Net Profit = ₹236.30, Revenue = ₹475.24
- Order 2: Net Profit = ₹180.50, Revenue = ₹390.00
- Order 3: Net Profit = ₹150.00, Revenue = ₹320.00

**SKU Statistics:**
```
Total Units Sold = 1 + 1 + 1 = 3
Total Revenue = ₹475.24 + ₹390.00 + ₹320.00 = ₹1,185.24
Total Profit = ₹236.30 + ₹180.50 + ₹150.00 = ₹566.80
Average Profit Margin = (₹566.80 / ₹1,185.24) × 100 = 47.8%
```

## When Calculations Happen

### 1. On CSV Upload
- Each order is processed individually
- Profit calculated immediately
- SKU statistics updated after all orders processed

### 2. On Cost Update
- When you update SKU costs in "SKU Costs" page:
  - All existing orders for that SKU are updated
  - Profit recalculated for each order
  - SKU statistics recalculated
  - Changes visible immediately

### 3. On Display
- All calculations are pre-computed
- Displayed values are from database
- No real-time calculation needed

## Important Notes

### ⚠️ Without Product Costs
If you don't set product costs:
- Product Cost = ₹0 (default)
- Net Profit = Revenue - Fees only
- **This gives inflated profit numbers!**
- Example: ₹475 sale - ₹39 fees = ₹436 profit (but you actually spent ₹200 to make it!)

### ✅ With Product Costs
After setting realistic costs:
- Product Cost = Your actual cost (e.g., ₹200)
- Net Profit = Revenue - Fees - Costs
- **This gives accurate profit numbers!**
- Example: ₹475 sale - ₹39 fees - ₹200 cost = ₹236 profit (realistic!)

### 💡 Best Practice
Always set product costs for accurate profitability analysis!

## Code Location

- **Order Profit Calculation**: `backend/app/models/order.py` → `calculate_profit()`
- **SKU Statistics**: `backend/app/models/sku.py` → `update_statistics()`
- **Report Processing**: `backend/app/services/report_processor.py`
- **Cost Updates**: `backend/app/api/routes.py` → `update_sku_costs()`

## Formula Summary

```
┌─────────────────────────────────────────────┐
│          PROFIT CALCULATION                 │
├─────────────────────────────────────────────┤
│                                             │
│  Revenue = Sale Price × Quantity           │
│                                             │
│  Total Fees = Referral + FBA + Storage +   │
│               Other Fees                    │
│                                             │
│  Total Costs = Product Cost + Shipping     │
│                                             │
│  Net Profit = Revenue - Fees - Costs       │
│                                             │
│  Profit Margin = (Profit / Revenue) × 100  │
│                                             │
└─────────────────────────────────────────────┘
```

## Questions?

- **Why is profit negative?** Your costs + fees exceed the sale price
- **Why is profit so high?** You probably haven't set product costs yet
- **How do I fix it?** Go to "SKU Costs" page and set realistic product costs
- **What about taxes?** Currently not included - can be added as "other fees" if needed





