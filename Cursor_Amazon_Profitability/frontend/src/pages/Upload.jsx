import { useState } from 'react';
import { uploadReport } from '../services/api';
import { Upload as UploadIcon, CheckCircle, AlertCircle } from 'lucide-react';

function Upload() {
  const [file, setFile] = useState(null);
  const [reportType, setReportType] = useState('amazon_orders');
  const [uploading, setUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState(null);
  const [dragging, setDragging] = useState(false);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    setFile(selectedFile);
    setUploadStatus(null);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    
    const droppedFile = e.dataTransfer.files[0];
    setFile(droppedFile);
    setUploadStatus(null);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    setDragging(true);
  };

  const handleDragLeave = () => {
    setDragging(false);
  };

  const handleUpload = async () => {
    if (!file) {
      setUploadStatus({ type: 'error', message: 'Please select a file' });
      return;
    }

    try {
      setUploading(true);
      setUploadStatus(null);
      
      const response = await uploadReport(file, reportType);
      
      setUploadStatus({
        type: 'success',
        message: `Successfully uploaded and processed ${response.data.total_orders} orders`,
      });
      setFile(null);
    } catch (error) {
      setUploadStatus({
        type: 'error',
        message: error.response?.data?.detail || 'Failed to upload report',
      });
    } finally {
      setUploading(false);
    }
  };

  return (
    <div>
      <div className="page-header">
        <h1>Upload Report</h1>
        <p>Upload your Amazon reports to track profitability</p>
      </div>

      <div className="card" style={{ maxWidth: '800px', margin: '0 auto' }}>
        <div style={{ marginBottom: '1.5rem' }}>
          <label style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '600' }}>
            Report Type
          </label>
          <select
            value={reportType}
            onChange={(e) => setReportType(e.target.value)}
            style={{
              width: '100%',
              padding: '0.625rem',
              borderRadius: '8px',
              border: '1px solid #d1d5db',
              fontSize: '0.875rem',
            }}
          >
            <option value="amazon_orders">Amazon Orders Report</option>
            <option value="amazon_fees">Amazon Fees/Settlement Report</option>
          </select>
        </div>

        <div
          className={`upload-area ${dragging ? 'dragging' : ''}`}
          onDrop={handleDrop}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onClick={() => document.getElementById('file-input').click()}
        >
          <UploadIcon size={48} color="#9ca3af" style={{ margin: '0 auto 1rem' }} />
          <h3 style={{ marginBottom: '0.5rem' }}>
            {file ? file.name : 'Drop your file here or click to browse'}
          </h3>
          <p style={{ color: '#6b7280', fontSize: '0.875rem' }}>
            Supports CSV and Excel files
          </p>
          <input
            id="file-input"
            type="file"
            accept=".csv,.xlsx,.xls"
            onChange={handleFileChange}
            style={{ display: 'none' }}
          />
        </div>

        {uploadStatus && (
          <div
            style={{
              marginTop: '1rem',
              padding: '1rem',
              borderRadius: '8px',
              background: uploadStatus.type === 'success' ? '#d1fae5' : '#fee2e2',
              color: uploadStatus.type === 'success' ? '#065f46' : '#991b1b',
              display: 'flex',
              alignItems: 'center',
              gap: '0.75rem',
            }}
          >
            {uploadStatus.type === 'success' ? (
              <CheckCircle size={20} />
            ) : (
              <AlertCircle size={20} />
            )}
            <span>{uploadStatus.message}</span>
          </div>
        )}

        <button
          className="btn btn-primary"
          onClick={handleUpload}
          disabled={!file || uploading}
          style={{
            width: '100%',
            marginTop: '1.5rem',
            padding: '0.875rem',
            fontSize: '1rem',
            opacity: !file || uploading ? 0.5 : 1,
            cursor: !file || uploading ? 'not-allowed' : 'pointer',
          }}
        >
          {uploading ? 'Uploading...' : 'Upload and Process'}
        </button>

        <div style={{ marginTop: '2rem', padding: '1rem', background: '#f9fafb', borderRadius: '8px' }}>
          <h4 style={{ marginBottom: '0.75rem', fontSize: '0.875rem', fontWeight: '600' }}>
            How to get Amazon reports:
          </h4>
          <ol style={{ paddingLeft: '1.5rem', fontSize: '0.875rem', lineHeight: '1.75' }}>
            <li>Log in to Amazon Seller Central</li>
            <li>Navigate to Reports → Payments → All Statements</li>
            <li>Download your settlement report (CSV or Excel)</li>
            <li>Upload the file here to analyze your profitability</li>
          </ol>
        </div>
      </div>
    </div>
  );
}

export default Upload;







