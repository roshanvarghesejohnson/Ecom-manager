import { useState, useEffect } from 'react';
import { getDashboardStats, getCurrency } from '../services/api';
import { formatCurrency } from '../utils/currency';
import { DollarSign, TrendingUp, TrendingDown, ShoppingCart } from 'lucide-react';

function Dashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [period, setPeriod] = useState(30);
  const [currency, setCurrency] = useState('USD');

  useEffect(() => {
    fetchDashboardData();
    fetchCurrency();
  }, [period]);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      const response = await getDashboardStats(period);
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchCurrency = async () => {
    try {
      const response = await getCurrency();
      setCurrency(response.data.currency);
    } catch (error) {
      console.error('Error fetching currency:', error);
    }
  };


  const formatPercent = (value) => {
    return `${(value || 0).toFixed(2)}%`;
  };

  if (loading) {
    return <div className="loading">Loading dashboard...</div>;
  }

  if (!stats) {
    return (
      <div className="empty-state">
        <h3>No Data Available</h3>
        <p>Upload your first Amazon report to see your profitability analytics</p>
      </div>
    );
  }

  return (
    <div>
      <div className="page-header">
        <h1>Dashboard</h1>
        <p>Overview of your e-commerce profitability</p>
        
        <div style={{ marginTop: '1rem' }}>
          <select 
            value={period} 
            onChange={(e) => setPeriod(Number(e.target.value))}
            style={{ 
              padding: '0.5rem 1rem', 
              borderRadius: '8px', 
              border: '1px solid #d1d5db',
              fontSize: '0.875rem'
            }}
          >
            <option value={7}>Last 7 days</option>
            <option value={30}>Last 30 days</option>
            <option value={90}>Last 90 days</option>
            <option value={365}>Last year</option>
          </select>
        </div>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-label">Total Revenue</div>
          <div className="stat-value">{formatCurrency(stats.total_revenue, currency)}</div>
        </div>

        <div className="stat-card">
          <div className="stat-label">Total Profit</div>
          <div className={`stat-value ${stats.total_profit >= 0 ? 'positive' : 'negative'}`}>
            {formatCurrency(stats.total_profit, currency)}
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-label">Profit Margin</div>
          <div className={`stat-value ${stats.profit_margin >= 0 ? 'positive' : 'negative'}`}>
            {formatPercent(stats.profit_margin)}
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-label">Total Orders</div>
          <div className="stat-value">{stats.total_orders}</div>
        </div>

        <div className="stat-card">
          <div className="stat-label">Total Fees</div>
          <div className="stat-value">{formatCurrency(stats.total_fees, currency)}</div>
        </div>

        <div className="stat-card">
          <div className="stat-label">Total Cost</div>
          <div className="stat-value">{formatCurrency(stats.total_cost, currency)}</div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
        {/* Top Performing SKUs */}
        <div className="card">
          <h2 style={{ marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <TrendingUp size={24} color="#10b981" />
            Top Performing Products
          </h2>
          {stats.top_performing_skus && stats.top_performing_skus.length > 0 ? (
            <table>
              <thead>
                <tr>
                  <th>SKU</th>
                  <th style={{ textAlign: 'right' }}>Profit</th>
                </tr>
              </thead>
              <tbody>
                {stats.top_performing_skus.map((item, index) => (
                  <tr key={index}>
                    <td>{item.sku}</td>
                    <td style={{ textAlign: 'right', color: '#10b981', fontWeight: '600' }}>
                      {formatCurrency(item.profit, currency)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p style={{ color: '#6b7280' }}>No data available</p>
          )}
        </div>

        {/* Loss-Making SKUs */}
        <div className="card">
          <h2 style={{ marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <TrendingDown size={24} color="#ef4444" />
            Loss-Making Products
          </h2>
          {stats.loss_making_skus && stats.loss_making_skus.length > 0 ? (
            <table>
              <thead>
                <tr>
                  <th>SKU</th>
                  <th style={{ textAlign: 'right' }}>Loss</th>
                </tr>
              </thead>
              <tbody>
                {stats.loss_making_skus.map((item, index) => (
                  <tr key={index}>
                    <td>{item.sku}</td>
                    <td style={{ textAlign: 'right', color: '#ef4444', fontWeight: '600' }}>
                      {formatCurrency(item.profit, currency)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p style={{ color: '#6b7280' }}>No loss-making products found</p>
          )}
        </div>
      </div>
    </div>
  );
}

export default Dashboard;

