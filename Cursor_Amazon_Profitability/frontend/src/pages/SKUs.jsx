import { useState, useEffect } from 'react';
import { getSKUs, getCurrency } from '../services/api';
import { formatCurrency } from '../utils/currency';

function SKUs() {
  const [skus, setSKUs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [currency, setCurrency] = useState('USD');

  useEffect(() => {
    fetchSKUs();
    fetchCurrency();
  }, []);

  const fetchSKUs = async () => {
    try {
      setLoading(true);
      const response = await getSKUs();
      setSKUs(response.data);
    } catch (error) {
      console.error('Error fetching SKUs:', error);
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


  if (loading) {
    return <div className="loading">Loading products...</div>;
  }

  return (
    <div>
      <div className="page-header">
        <h1>Products (SKUs)</h1>
        <p>Analyze profitability by product</p>
      </div>

      {skus.length === 0 ? (
        <div className="empty-state">
          <h3>No Products Found</h3>
          <p>Upload a report to see your products here</p>
        </div>
      ) : (
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>SKU Code</th>
                <th>Product Name</th>
                <th>ASIN</th>
                <th style={{ textAlign: 'right' }}>Units Sold</th>
                <th style={{ textAlign: 'right' }}>Total Revenue</th>
                <th style={{ textAlign: 'right' }}>Total Profit</th>
                <th style={{ textAlign: 'right' }}>Avg Margin</th>
              </tr>
            </thead>
            <tbody>
              {skus.map((sku) => (
                <tr key={sku.id}>
                  <td style={{ fontWeight: '600' }}>{sku.sku_code}</td>
                  <td>{sku.product_name}</td>
                  <td style={{ fontFamily: 'monospace', fontSize: '0.875rem' }}>
                    {sku.asin || '-'}
                  </td>
                  <td style={{ textAlign: 'right' }}>{sku.total_units_sold}</td>
                  <td style={{ textAlign: 'right' }}>{formatCurrency(sku.total_revenue, currency)}</td>
                  <td style={{ 
                    textAlign: 'right',
                    color: sku.total_profit >= 0 ? '#10b981' : '#ef4444',
                    fontWeight: '600'
                  }}>
                    {formatCurrency(sku.total_profit, currency)}
                  </td>
                  <td style={{ 
                    textAlign: 'right',
                    color: sku.average_profit_margin >= 0 ? '#10b981' : '#ef4444',
                    fontWeight: '600'
                  }}>
                    {sku.average_profit_margin.toFixed(2)}%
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

export default SKUs;

