import { useState, useEffect } from 'react';
import { getOrders, getCurrency } from '../services/api';
import { formatCurrency } from '../utils/currency';

function Orders() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [skuFilter, setSkuFilter] = useState('');
  const [currency, setCurrency] = useState('USD');

  useEffect(() => {
    fetchOrders();
    fetchCurrency();
  }, [skuFilter]);

  const fetchOrders = async () => {
    try {
      setLoading(true);
      const params = skuFilter ? { sku: skuFilter } : {};
      const response = await getOrders(params);
      setOrders(response.data);
    } catch (error) {
      console.error('Error fetching orders:', error);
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


  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    });
  };

  if (loading) {
    return <div className="loading">Loading orders...</div>;
  }

  return (
    <div>
      <div className="page-header">
        <h1>Orders</h1>
        <p>View and analyze individual order profitability</p>
      </div>

      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
          <div style={{ flex: 1 }}>
            <input
              type="text"
              placeholder="Filter by SKU..."
              value={skuFilter}
              onChange={(e) => setSkuFilter(e.target.value)}
              style={{
                width: '100%',
                padding: '0.625rem',
                borderRadius: '8px',
                border: '1px solid #d1d5db',
                fontSize: '0.875rem',
              }}
            />
          </div>
          <button
            className="btn btn-secondary"
            onClick={() => setSkuFilter('')}
          >
            Clear
          </button>
        </div>
      </div>

      {orders.length === 0 ? (
        <div className="empty-state">
          <h3>No Orders Found</h3>
          <p>Upload a report to see your orders here</p>
        </div>
      ) : (
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Order ID</th>
                <th>SKU</th>
                <th>Date</th>
                <th style={{ textAlign: 'right' }}>Sale Price</th>
                <th style={{ textAlign: 'right' }}>Qty</th>
                <th style={{ textAlign: 'right' }}>Amazon Fees</th>
                <th style={{ textAlign: 'right' }}>Cost</th>
                <th style={{ textAlign: 'right' }}>Net Profit</th>
                <th style={{ textAlign: 'right' }}>Margin</th>
              </tr>
            </thead>
            <tbody>
              {orders.map((order) => (
                <tr key={order.id}>
                  <td style={{ fontFamily: 'monospace', fontSize: '0.875rem' }}>
                    {order.order_id}
                  </td>
                  <td style={{ fontWeight: '500' }}>{order.sku}</td>
                  <td>{formatDate(order.order_date)}</td>
                  <td style={{ textAlign: 'right' }}>{formatCurrency(order.sale_price, currency)}</td>
                  <td style={{ textAlign: 'right' }}>{order.quantity}</td>
                  <td style={{ textAlign: 'right' }}>{formatCurrency(order.amazon_fees, currency)}</td>
                  <td style={{ textAlign: 'right' }}>{formatCurrency(order.product_cost, currency)}</td>
                  <td style={{ 
                    textAlign: 'right', 
                    color: order.net_profit >= 0 ? '#10b981' : '#ef4444',
                    fontWeight: '600'
                  }}>
                    {formatCurrency(order.net_profit, currency)}
                  </td>
                  <td style={{ 
                    textAlign: 'right',
                    color: order.profit_margin >= 0 ? '#10b981' : '#ef4444',
                    fontWeight: '600'
                  }}>
                    {order.profit_margin.toFixed(2)}%
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default Orders;

