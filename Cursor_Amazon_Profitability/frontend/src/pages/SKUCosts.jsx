import { useState, useEffect } from 'react';
import { getSKUs, updateSKUCosts, getCurrency } from '../services/api';
import { formatCurrency } from '../utils/currency';
import { Edit, Save, X } from 'lucide-react';

function SKUCosts() {
  const [skus, setSKUs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [editingSKU, setEditingSKU] = useState(null);
  const [editCosts, setEditCosts] = useState({ product_cost: 0, shipping_cost: 0 });
  const [saving, setSaving] = useState(false);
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

  const startEditing = (sku) => {
    setEditingSKU(sku.sku_code);
    setEditCosts({
      product_cost: sku.default_cost || 0,
      shipping_cost: sku.default_shipping_cost || 0
    });
  };

  const cancelEditing = () => {
    setEditingSKU(null);
    setEditCosts({ product_cost: 0, shipping_cost: 0 });
  };

  const saveCosts = async (skuCode) => {
    try {
      setSaving(true);
      await updateSKUCosts(skuCode, editCosts.product_cost, editCosts.shipping_cost);
      
      // Update local state
      setSKUs(prevSKUs => 
        prevSKUs.map(sku => 
          sku.sku_code === skuCode 
            ? { 
                ...sku, 
                default_cost: editCosts.product_cost,
                default_shipping_cost: editCosts.shipping_cost
              }
            : sku
        )
      );
      
      setEditingSKU(null);
      setEditCosts({ product_cost: 0, shipping_cost: 0 });
    } catch (error) {
      console.error('Error updating costs:', error);
      alert('Failed to update costs. Please try again.');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return <div className="loading">Loading SKUs...</div>;
  }

  return (
    <div>
      <div className="page-header">
        <h1>SKU Cost Management</h1>
        <p>Set product costs for accurate profitability calculations</p>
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
                <th style={{ textAlign: 'right' }}>Product Cost</th>
                <th style={{ textAlign: 'right' }}>Shipping Cost</th>
                <th style={{ textAlign: 'right' }}>Total Cost</th>
                <th style={{ textAlign: 'right' }}>Units Sold</th>
                <th style={{ textAlign: 'right' }}>Total Revenue</th>
                <th style={{ textAlign: 'right' }}>Total Profit</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {skus.map((sku) => (
                <tr key={sku.id}>
                  <td style={{ fontWeight: '600' }}>{sku.sku_code}</td>
                  <td>{sku.product_name}</td>
                  
                  {editingSKU === sku.sku_code ? (
                    <>
                      <td style={{ textAlign: 'right' }}>
                        <input
                          type="number"
                          step="0.01"
                          value={editCosts.product_cost}
                          onChange={(e) => setEditCosts({
                            ...editCosts,
                            product_cost: parseFloat(e.target.value) || 0
                          })}
                          style={{
                            width: '80px',
                            padding: '4px 8px',
                            borderRadius: '4px',
                            border: '1px solid #d1d5db',
                            textAlign: 'right'
                          }}
                        />
                      </td>
                      <td style={{ textAlign: 'right' }}>
                        <input
                          type="number"
                          step="0.01"
                          value={editCosts.shipping_cost}
                          onChange={(e) => setEditCosts({
                            ...editCosts,
                            shipping_cost: parseFloat(e.target.value) || 0
                          })}
                          style={{
                            width: '80px',
                            padding: '4px 8px',
                            borderRadius: '4px',
                            border: '1px solid #d1d5db',
                            textAlign: 'right'
                          }}
                        />
                      </td>
                      <td style={{ textAlign: 'right', fontWeight: '600' }}>
                        {formatCurrency(editCosts.product_cost + editCosts.shipping_cost, currency)}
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
                      <td>
                        <div style={{ display: 'flex', gap: '8px' }}>
                          <button
                            onClick={() => saveCosts(sku.sku_code)}
                            disabled={saving}
                            style={{
                              background: '#10b981',
                              color: 'white',
                              border: 'none',
                              borderRadius: '4px',
                              padding: '4px 8px',
                              cursor: saving ? 'not-allowed' : 'pointer',
                              opacity: saving ? 0.5 : 1,
                              display: 'flex',
                              alignItems: 'center',
                              gap: '4px'
                            }}
                          >
                            <Save size={14} />
                            {saving ? 'Saving...' : 'Save'}
                          </button>
                          <button
                            onClick={cancelEditing}
                            disabled={saving}
                            style={{
                              background: '#6b7280',
                              color: 'white',
                              border: 'none',
                              borderRadius: '4px',
                              padding: '4px 8px',
                              cursor: saving ? 'not-allowed' : 'pointer',
                              opacity: saving ? 0.5 : 1,
                              display: 'flex',
                              alignItems: 'center',
                              gap: '4px'
                            }}
                          >
                            <X size={14} />
                            Cancel
                          </button>
                        </div>
                      </td>
                    </>
                  ) : (
                    <>
                      <td style={{ textAlign: 'right' }}>
                        {formatCurrency(sku.default_cost, currency)}
                      </td>
                      <td style={{ textAlign: 'right' }}>
                        {formatCurrency(sku.default_shipping_cost, currency)}
                      </td>
                      <td style={{ textAlign: 'right', fontWeight: '600' }}>
                        {formatCurrency((sku.default_cost || 0) + (sku.default_shipping_cost || 0), currency)}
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
                      <td>
                        <button
                          onClick={() => startEditing(sku)}
                          style={{
                            background: '#4f46e5',
                            color: 'white',
                            border: 'none',
                            borderRadius: '4px',
                            padding: '4px 8px',
                            cursor: 'pointer',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '4px'
                          }}
                        >
                          <Edit size={14} />
                          Edit
                        </button>
                      </td>
                    </>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <div style={{ marginTop: '2rem', padding: '1rem', background: '#f9fafb', borderRadius: '8px' }}>
        <h4 style={{ marginBottom: '0.75rem', fontSize: '0.875rem', fontWeight: '600' }}>
          💡 How to use:
        </h4>
        <ul style={{ paddingLeft: '1.5rem', fontSize: '0.875rem', lineHeight: '1.75' }}>
          <li>Click <strong>Edit</strong> to modify product and shipping costs for any SKU</li>
          <li>Costs will be applied to all existing and future orders for that SKU</li>
          <li>Profit calculations will be updated automatically</li>
          <li>Set accurate costs to get meaningful profitability insights</li>
        </ul>
      </div>
    </div>
  );
}

export default SKUCosts;






