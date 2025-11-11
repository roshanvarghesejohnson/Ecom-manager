import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import { useState } from 'react';
import Dashboard from './pages/Dashboard';
import Orders from './pages/Orders';
import SKUs from './pages/SKUs';
import SKUCosts from './pages/SKUCosts';
import Reports from './pages/Reports';
import Upload from './pages/Upload';
import { BarChart3, Package, FileText, Upload as UploadIcon, Home, Settings } from 'lucide-react';
import './App.css';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');

  return (
    <Router>
      <div className="app">
        <nav className="sidebar">
          <div className="logo">
            <BarChart3 size={32} />
            <h1>Profitability Tracker</h1>
          </div>
          
          <div className="nav-links">
            <Link 
              to="/" 
              className={`nav-link ${activeTab === 'dashboard' ? 'active' : ''}`}
              onClick={() => setActiveTab('dashboard')}
            >
              <Home size={20} />
              <span>Dashboard</span>
            </Link>
            
            <Link 
              to="/upload" 
              className={`nav-link ${activeTab === 'upload' ? 'active' : ''}`}
              onClick={() => setActiveTab('upload')}
            >
              <UploadIcon size={20} />
              <span>Upload Report</span>
            </Link>
            
            <Link 
              to="/orders" 
              className={`nav-link ${activeTab === 'orders' ? 'active' : ''}`}
              onClick={() => setActiveTab('orders')}
            >
              <FileText size={20} />
              <span>Orders</span>
            </Link>
            
            <Link 
              to="/skus" 
              className={`nav-link ${activeTab === 'skus' ? 'active' : ''}`}
              onClick={() => setActiveTab('skus')}
            >
              <Package size={20} />
              <span>Products (SKUs)</span>
            </Link>
            
            <Link 
              to="/sku-costs" 
              className={`nav-link ${activeTab === 'sku-costs' ? 'active' : ''}`}
              onClick={() => setActiveTab('sku-costs')}
            >
              <Settings size={20} />
              <span>SKU Costs</span>
            </Link>
            
            <Link 
              to="/reports" 
              className={`nav-link ${activeTab === 'reports' ? 'active' : ''}`}
              onClick={() => setActiveTab('reports')}
            >
              <BarChart3 size={20} />
              <span>Reports</span>
            </Link>
          </div>
        </nav>
        
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/upload" element={<Upload />} />
            <Route path="/orders" element={<Orders />} />
            <Route path="/skus" element={<SKUs />} />
            <Route path="/sku-costs" element={<SKUCosts />} />
            <Route path="/reports" element={<Reports />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
