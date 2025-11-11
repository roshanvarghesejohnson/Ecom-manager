import { useState, useEffect } from 'react';
import { getReports } from '../services/api';
import { FileText, CheckCircle, XCircle, Clock } from 'lucide-react';

function Reports() {
  const [reports, setReports] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchReports();
  }, []);

  const fetchReports = async () => {
    try {
      setLoading(true);
      const response = await getReports();
      setReports(response.data);
    } catch (error) {
      console.error('Error fetching reports:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(value || 0);
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircle size={20} color="#10b981" />;
      case 'failed':
        return <XCircle size={20} color="#ef4444" />;
      case 'processing':
        return <Clock size={20} color="#f59e0b" />;
      default:
        return <Clock size={20} color="#6b7280" />;
    }
  };

  const getStatusBadge = (status) => {
    const colors = {
      completed: { bg: '#d1fae5', text: '#065f46' },
      failed: { bg: '#fee2e2', text: '#991b1b' },
      processing: { bg: '#fef3c7', text: '#92400e' },
      pending: { bg: '#e5e7eb', text: '#374151' },
    };

    const style = colors[status] || colors.pending;

    return (
      <span
        style={{
          padding: '0.25rem 0.75rem',
          borderRadius: '9999px',
          fontSize: '0.75rem',
          fontWeight: '600',
          background: style.bg,
          color: style.text,
          textTransform: 'capitalize',
        }}
      >
        {status}
      </span>
    );
  };

  if (loading) {
    return <div className="loading">Loading reports...</div>;
  }

  return (
    <div>
      <div className="page-header">
        <h1>Uploaded Reports</h1>
        <p>History of all uploaded and processed reports</p>
      </div>

      {reports.length === 0 ? (
        <div className="empty-state">
          <FileText size={64} color="#d1d5db" style={{ margin: '0 auto 1rem' }} />
          <h3>No Reports Yet</h3>
          <p>Upload your first report to get started</p>
        </div>
      ) : (
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>File Name</th>
                <th>Type</th>
                <th>Status</th>
                <th style={{ textAlign: 'right' }}>Orders</th>
                <th style={{ textAlign: 'right' }}>Revenue</th>
                <th style={{ textAlign: 'right' }}>Profit</th>
                <th>Uploaded</th>
              </tr>
            </thead>
            <tbody>
              {reports.map((report) => (
                <tr key={report.id}>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                      {getStatusIcon(report.status)}
                      <span style={{ fontWeight: '500' }}>{report.filename}</span>
                    </div>
                  </td>
                  <td style={{ textTransform: 'capitalize' }}>
                    {report.report_type.replace('_', ' ')}
                  </td>
                  <td>{getStatusBadge(report.status)}</td>
                  <td style={{ textAlign: 'right' }}>{report.total_orders}</td>
                  <td style={{ textAlign: 'right' }}>{formatCurrency(report.total_revenue)}</td>
                  <td style={{ 
                    textAlign: 'right',
                    color: report.total_profit >= 0 ? '#10b981' : '#ef4444',
                    fontWeight: '600'
                  }}>
                    {formatCurrency(report.total_profit)}
                  </td>
                  <td>{formatDate(report.uploaded_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default Reports;







