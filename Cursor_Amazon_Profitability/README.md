# Amazon Profitability Tracker

A comprehensive web application that helps e-commerce sellers track their profitability across Amazon and other platforms. Upload your reports, analyze individual orders, and gain insights into which products are making or losing money.

## 🎯 Features

- **Dashboard Analytics**: Get a bird's-eye view of your overall profitability with key metrics
- **Order Tracking**: See detailed profitability breakdown for each individual order
- **SKU Analysis**: Identify which products are profitable and which need optimization
- **Fee Breakdown**: Understand exactly what Amazon is charging you on each transaction
- **Report Upload**: Easy upload and processing of Amazon settlement reports
- **Multi-Platform Ready**: Built to support multiple e-commerce platforms (future roadmap)
- **Profit vs Cash Flow**: Track both accrual profit and actual cash flow (planned)

## 🏗️ Architecture

### Backend (Python + FastAPI)
- **FastAPI**: Modern, fast web framework with automatic API documentation
- **SQLAlchemy**: ORM for database management
- **Pandas**: Powerful data processing for report parsing
- **SQLite**: Local database (easily upgradeable to PostgreSQL)

### Frontend (React + Vite)
- **React 18**: Modern UI framework with hooks
- **Vite**: Lightning-fast build tool
- **React Router**: Client-side routing
- **Recharts**: Beautiful data visualizations
- **Lucide React**: Modern icon set

## 📋 Prerequisites

- **Python 3.8+**
- **Node.js 18+** (v20+ recommended, but v18 is fully supported)
- **npm** or **yarn**

> **Note**: The project uses package versions compatible with Node.js 18. If you have Node 18, everything will work perfectly. If you upgrade to Node 20+, you can optionally upgrade to the latest package versions.

## 🚀 Quick Start

### 1. Backend Setup

```bash
# Navigate to backend directory
cd Cursor_Amazon_Profitability/backend

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create uploads directory
mkdir -p uploads

# Run the backend server
python run.py
```

The backend will be available at `http://localhost:8000`

API documentation available at `http://localhost:8000/docs`

### 2. Frontend Setup

```bash
# Navigate to frontend directory (in a new terminal)
cd Cursor_Amazon_Profitability/frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The frontend will be available at `http://localhost:5173`

## 📁 Project Structure

```
Cursor_Amazon_Profitability/
├── backend/
│   ├── app/
│   │   ├── api/              # API routes and schemas
│   │   ├── models/           # Database models (Order, SKU, Report)
│   │   ├── services/         # Business logic (report processing)
│   │   ├── database/         # Database configuration
│   │   ├── utils/            # Utility functions
│   │   └── main.py           # FastAPI application
│   ├── uploads/              # Uploaded reports storage
│   ├── requirements.txt      # Python dependencies
│   └── run.py                # Server entry point
│
└── frontend/
    ├── src/
    │   ├── components/       # Reusable UI components
    │   ├── pages/            # Page components (Dashboard, Orders, etc.)
    │   ├── services/         # API client
    │   ├── App.jsx           # Main application component
    │   └── main.jsx          # React entry point
    ├── package.json          # Node dependencies
    └── vite.config.js        # Vite configuration
```

## 📊 How to Use

### Step 1: Get Your Amazon Reports

1. Log in to **Amazon Seller Central**
2. Navigate to **Reports → Payments → All Statements**
3. Download your settlement report (CSV or Excel format)

### Step 2: Upload Report

1. Open the application at `http://localhost:5173`
2. Click on **Upload Report** in the sidebar
3. Select report type (Amazon Orders or Amazon Fees)
4. Drag & drop or click to upload your file
5. Click **Upload and Process**

### Step 3: Analyze Your Data

- **Dashboard**: View overall profitability metrics, top performers, and loss-makers
- **Orders**: Drill down into individual order details
- **Products (SKUs)**: See which products are profitable
- **Reports**: Track all uploaded reports and their processing status

## 🔧 Configuration

### Backend Configuration

Create a `.env` file in the `backend/` directory (optional - defaults work fine):

```env
DATABASE_URL=sqlite:///./app.db
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE=52428800
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

### Frontend Configuration

Create a `.env` file in the `frontend/` directory (optional):

```env
VITE_API_URL=http://localhost:8000/api
```

## 🎨 Key Features Explained

### Dashboard
- **Total Revenue**: Sum of all sales
- **Total Profit**: Revenue minus all fees and costs
- **Profit Margin**: Percentage of profit vs revenue
- **Top Performers**: Products with highest profitability
- **Loss Makers**: Products losing money

### Order Tracking
Each order shows:
- Sale price and quantity
- Amazon fees breakdown (referral, FBA, storage, etc.)
- Product cost and shipping
- Net profit and margin calculation

### SKU Analysis
For each product:
- Total units sold
- Total revenue generated
- Total profit/loss
- Average profit margin

### Report Processing
Automatically parses Amazon reports and extracts:
- Order information
- Fee breakdowns
- Date ranges
- Creates/updates SKU records
- Calculates profitability metrics

## 🛣️ Future Roadmap

- [ ] Support for additional e-commerce platforms (Shopify, eBay, Walmart)
- [ ] Cash flow tracking (separate from accrual profit)
- [ ] Inventory management integration
- [ ] Advanced filtering and search
- [ ] Data export to Excel/PDF
- [ ] Email alerts for loss-making orders
- [ ] Trend analysis and forecasting
- [ ] Multi-user support with authentication
- [ ] Dark mode
- [ ] Mobile responsive design improvements

## 🔌 API Endpoints

### Dashboard
- `GET /api/dashboard/stats?days=30` - Get dashboard statistics

### Reports
- `POST /api/upload/report` - Upload and process a report
- `GET /api/reports` - Get all uploaded reports

### Orders
- `GET /api/orders` - Get all orders (with optional SKU filter)
- `GET /api/orders/{order_id}` - Get specific order

### SKUs
- `GET /api/skus` - Get all SKUs
- `GET /api/skus/{sku_code}` - Get specific SKU
- `GET /api/skus/{sku_code}/profitability` - Get SKU profitability stats

Full API documentation available at `http://localhost:8000/docs` (Swagger UI)

## 🐛 Troubleshooting

For detailed troubleshooting, see [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)

### Quick Fixes

**Backend won't start**
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
python run.py
```

**Frontend won't start**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run dev
```

**Port already in use**
```bash
# Backend (port 8000)
lsof -ti:8000 | xargs kill -9

# Frontend (port 5173)
lsof -ti:5173 | xargs kill -9
```

**Node.js version issues**: The project is configured to work with Node.js 18+. See [TROUBLESHOOTING.md](./TROUBLESHOOTING.md#nodejs-version-issues) for details.

## 📝 Column Mapping for Amazon Reports

The application expects certain columns from Amazon reports. If your report has different column names, you may need to adjust the mapping in `backend/app/services/report_processor.py`:

```python
column_mapping = {
    'order-id': 'order_id',
    'sku': 'sku',
    'purchase-date': 'order_date',
    'item-price': 'sale_price',
    'quantity-purchased': 'quantity',
    # Add your custom mappings here
}
```

## 🤝 Contributing

This is a personal project, but suggestions and feedback are welcome! Feel free to open issues or submit pull requests.

## 📄 License

This project is for personal use. All rights reserved.

## 🙏 Acknowledgments

- Built with FastAPI, React, and modern web technologies
- Icons by Lucide
- Charts by Recharts

---

**Made for e-commerce sellers who want clarity on their profitability** 📊💰

