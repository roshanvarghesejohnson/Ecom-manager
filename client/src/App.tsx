import { useState } from 'react';
import type { ChangeEvent } from 'react';

import './App.css';

type Platform = 'amazon' | 'flipkart' | 'meesho';

interface Aggregates {
  totalInvoices: number;
  totalTaxableValue: number;
  totalTax: number;
  totalInvoiceValue: number;
}

interface PreviewRow {
  invoice_no: string;
  invoice_date: string;
  transaction_type: string;
  order_id: string;
  taxable_value: number;
  total_tax_amount: number;
  invoice_value: number;
  ship_to_state: string;
  seller_gstin: string;
}

interface GstResponse {
  fileId: string;
  output: Record<string, unknown>;
  sellerGstin: string;
  aggregates: Aggregates;
  anomalies: string[];
  previewRows: PreviewRow[];
  platforms?: Platform[];
}

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:4000';

const APP_TABS = [
  { id: 'upload', label: 'Upload' },
  { id: 'dashboard', label: 'Dashboard' },
  { id: 'settings', label: 'Settings' },
  { id: 'about', label: 'About' },
] as const;

const PLATFORM_TABS: { id: Platform; label: string; helper: string }[] = [
  { id: 'amazon', label: 'Amazon', helper: 'Upload Amazon settlement exports' },
  { id: 'flipkart', label: 'Flipkart', helper: 'Upload Flipkart settlement exports' },
  { id: 'meesho', label: 'Meesho', helper: 'Upload Meesho sales exports' },
];

function JsonViewer({ data }: { data: Record<string, unknown> }) {
  return (
    <div className="json-viewer">
      {Object.entries(data).map(([key, value]) => (
        <details key={key} open>
          <summary>{key}</summary>
          <pre>{JSON.stringify(value, null, 2)}</pre>
        </details>
      ))}
    </div>
  );
}

interface FileEntry {
  file: File;
  platform: Platform;
}

function App() {
  const [activeTab, setActiveTab] = useState<(typeof APP_TABS)[number]['id']>('upload');
  const [platform, setPlatform] = useState<Platform>('amazon');
  const [fileEntries, setFileEntries] = useState<FileEntry[]>([]);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [response, setResponse] = useState<GstResponse | null>(null);

  const handleFilesChange = (event: ChangeEvent<HTMLInputElement>) => {
    if (!event.target.files) return;
    const incoming = Array.from(event.target.files).map((file) => ({
      file,
      platform,
    }));
    setFileEntries((previous) => [...previous, ...incoming]);
    setError(null);
    event.target.value = '';
  };

  const handleRemoveFile = (index: number) => {
    setFileEntries((previous) => previous.filter((_, idx) => idx !== index));
  };

  const handleClearFiles = () => {
    setFileEntries([]);
  };

  const handleGenerate = async () => {
    if (fileEntries.length === 0) {
      setError('Please select at least one report file.');
      return;
    }

    const formData = new FormData();
    fileEntries.forEach((entry) => formData.append('files', entry.file));
    const platformAssignments = fileEntries.map((entry) => entry.platform);
    formData.append('platform', JSON.stringify(platformAssignments));

    setIsSubmitting(true);
    setError(null);

    try {
      const res = await fetch(`${API_BASE_URL}/api/gst/process`, {
        method: 'POST',
        body: formData,
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(body.message || 'Failed to generate GST JSON');
      }
      const data = (await res.json()) as GstResponse;
      setResponse(data);
      if (data.platforms && data.platforms.length === 1) {
        setPlatform(data.platforms[0] as Platform);
      }
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Unexpected error';
      setError(message);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDownload = async (mode: 'json' | 'xlsx') => {
    if (!response?.fileId) return;
    const endpoint =
      mode === 'json'
        ? `${API_BASE_URL}/api/gst/export/json?fileId=${response.fileId}`
        : `${API_BASE_URL}/api/gst/export/xlsx?fileId=${response.fileId}`;
    const res = await fetch(endpoint);
    if (!res.ok) {
      setError('Could not download file. Please re-generate and try again.');
      return;
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download =
      mode === 'json' ? `gstflow-${response.fileId}.json` : `gstflow-${response.fileId}.xlsx`;
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    URL.revokeObjectURL(url);
  };

  const renderUploadTab = () => (
    <section className="panel">
      <h2 className="panel-title">Generate GST JSON</h2>
      <p className="panel-subtitle">
        Upload your platform settlement exports and we&apos;ll normalize them into GST-ready payloads.
      </p>

      <div className="platform-tabs">
        {PLATFORM_TABS.map((tab) => (
          <button
            key={tab.id}
            className={`platform-tab ${platform === tab.id ? 'active' : ''}`}
            onClick={() => setPlatform(tab.id)}
            type="button"
          >
            <span className="platform-label">{tab.label}</span>
            <span className="platform-helper">{tab.helper}</span>
          </button>
        ))}
      </div>

      <div className="upload-box">
        <label htmlFor="file-upload" className="upload-label">
          <span className="upload-title">Browse files</span>
          <span className="upload-helper">Supports CSV, XLS, XLSX. Multiple files allowed.</span>
        </label>
        <input
          id="file-upload"
          type="file"
          multiple
          className="hidden-input"
          onChange={handleFilesChange}
        />
        {fileEntries.length > 0 && (
          <>
            <ul className="file-list">
              {fileEntries.map((entry, index) => (
                <li key={`${entry.platform}-${entry.file.name}-${index}`}>
                  <span className="file-name">{entry.file.name}</span>
                  <span className="file-pill">{entry.platform.toUpperCase()}</span>
                  <button
                    className="remove-button"
                    type="button"
                    onClick={() => handleRemoveFile(index)}
                    aria-label={`Remove ${entry.file.name}`}
                  >
                    ×
                  </button>
                </li>
              ))}
            </ul>
            <button className="clear-button" type="button" onClick={handleClearFiles}>
              Clear selected files
            </button>
          </>
        )}
      </div>

      <button className="primary-button" onClick={handleGenerate} type="button" disabled={isSubmitting}>
        {isSubmitting ? 'Generating…' : 'Generate GST JSON'}
      </button>

      {error && <p className="error-banner">{error}</p>}

      {response && (
        <div className="results-grid">
          <div className="result-card">
            <h3>Summary</h3>
            <p>
              <strong>Seller GSTIN:</strong> {response.sellerGstin || 'Not detected'}
            </p>
            <div className="summary-grid">
              <div>
                <span className="summary-label">Invoices</span>
                <span className="summary-value">{response.aggregates.totalInvoices}</span>
              </div>
              <div>
                <span className="summary-label">Taxable Value</span>
                <span className="summary-value">
                  ₹{response.aggregates.totalTaxableValue.toLocaleString('en-IN')}
                </span>
              </div>
              <div>
                <span className="summary-label">Total Tax</span>
                <span className="summary-value">
                  ₹{response.aggregates.totalTax.toLocaleString('en-IN')}
                </span>
              </div>
              <div>
                <span className="summary-label">Invoice Value</span>
                <span className="summary-value">
                  ₹{response.aggregates.totalInvoiceValue.toLocaleString('en-IN')}
                </span>
              </div>
            </div>
            <div className="actions">
              <button className="secondary-button" type="button" onClick={() => handleDownload('json')}>
                Download JSON
              </button>
              <button className="secondary-button" type="button" onClick={() => handleDownload('xlsx')}>
                Download Excel
              </button>
            </div>
          </div>

          <div className="result-card">
            <h3>Normalized Preview</h3>
            <div className="table-scroll">
              <table>
                <thead>
                  <tr>
                    <th>Invoice</th>
                    <th>Date</th>
                    <th>Order</th>
                    <th>Taxable</th>
                    <th>Tax</th>
                    <th>Invoice Total</th>
                    <th>Ship State</th>
                  </tr>
                </thead>
                <tbody>
                  {response.previewRows.map((row) => (
                    <tr key={`${row.invoice_no}-${row.order_id}`}>
                      <td>{row.invoice_no}</td>
                      <td>{row.invoice_date}</td>
                      <td>{row.order_id}</td>
                      <td>₹{row.taxable_value.toLocaleString('en-IN')}</td>
                      <td>₹{row.total_tax_amount.toLocaleString('en-IN')}</td>
                      <td>₹{row.invoice_value.toLocaleString('en-IN')}</td>
                      <td>{row.ship_to_state}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="result-card">
            <h3>GST JSON</h3>
            <JsonViewer data={response.output} />
          </div>

          {response.anomalies.length > 0 && (
            <div className="result-card">
              <h3>Anomalies</h3>
              <ul className="anomaly-list">
                {response.anomalies.map((message, index) => (
                  <li key={`${message}-${index}`}>{message}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </section>
  );

  return (
    <div className="app-shell">
      <header className="app-header">
        <h1>GSTFlow Automator</h1>
        <p className="tagline">
          Welcome! Upload your marketplace reports and generate GST-ready payloads in seconds.
        </p>
      </header>

      <nav className="tab-nav">
        {APP_TABS.map((tab) => (
          <button
            key={tab.id}
            className={`tab-button ${activeTab === tab.id ? 'active' : ''}`}
            onClick={() => setActiveTab(tab.id)}
            type="button"
          >
            {tab.label}
          </button>
        ))}
      </nav>

      <main className="main-content">
        {activeTab === 'upload' && renderUploadTab()}
        {activeTab === 'dashboard' && (
          <section className="panel">
            <h2 className="panel-title">Dashboard</h2>
            <p>
              View key GST metrics and historical runs. This section will evolve with deeper
              analytics and variance tracking.
            </p>
          </section>
        )}
        {activeTab === 'settings' && (
          <section className="panel">
            <h2 className="panel-title">Settings</h2>
            <p>Configure notification preferences and default export options. Coming soon.</p>
          </section>
        )}
        {activeTab === 'about' && (
          <section className="panel">
            <h2 className="panel-title">About GSTFlow Automator</h2>
            <p>
              GSTFlow Automator normalizes Amazon, Flipkart, and Meesho transaction data into
              government-compliant JSON and Excel outputs. Built for finance teams that need
              deterministic filings and clear audit trails.
            </p>
          </section>
        )}
      </main>
    </div>
  );
}

export default App;
