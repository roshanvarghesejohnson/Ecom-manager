import { useState } from 'react';
import type { ChangeEvent } from 'react';

import './App.css';

type Platform = 'amazon' | 'flipkart' | 'meesho' | 'auto';

interface GstResponse {
  status: string;
  file: string;
  json: Record<string, unknown>;
  fileId: string;
}

interface MultiFileResult {
  fileName: string;
  platform: string;
  status: 'success' | 'error';
  gst_json?: Record<string, unknown>;
  fileId?: string;
  error?: string;
}

interface MultiFileResponse {
  status: 'success' | 'partial_success';
  results: MultiFileResult[];
}

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000';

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
  id: string;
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
  const [multiResponse, setMultiResponse] = useState<MultiFileResponse | null>(null);

  const handleFilesChange = (event: ChangeEvent<HTMLInputElement>) => {
    if (!event.target.files) return;
    const files = Array.from(event.target.files);
    
    // Validate file types
    const validFiles = files.filter((file) => {
      const ext = file.name.toLowerCase().split('.').pop();
      return ext === 'csv' || ext === 'xlsx' || ext === 'xls';
    });
    
    if (validFiles.length !== files.length) {
      setError('Only CSV and XLSX files are supported.');
    }
    
    const incoming = validFiles.map((file) => ({
      id: `${Date.now()}-${Math.random()}`,
      file,
      platform: platform as Platform,
    }));
    
    setFileEntries((prev) => [...prev, ...incoming]);
    setError(null);
    event.target.value = '';
  };

  const handleRemoveFile = (id: string) => {
    setFileEntries((previous) => previous.filter((entry) => entry.id !== id));
  };

  const handlePlatformChange = (id: string, newPlatform: Platform) => {
    setFileEntries((previous) =>
      previous.map((entry) => (entry.id === id ? { ...entry, platform: newPlatform } : entry))
    );
  };

  const handleClearFiles = () => {
    setFileEntries([]);
  };

  const handleGenerate = async () => {
    if (fileEntries.length === 0) {
      setError('Please select at least one report file.');
      return;
    }

    // Validate file sizes (max 10MB per file)
    const maxSize = 10 * 1024 * 1024; // 10MB
    const oversizedFiles = fileEntries.filter((entry) => entry.file.size > maxSize);
    if (oversizedFiles.length > 0) {
      setError(`File size exceeds 10MB limit: ${oversizedFiles.map((e) => e.file.name).join(', ')}`);
      return;
    }

    const formData = new FormData();
    
    // Build platform mapping
    const platforms: Record<string, string> = {};
    fileEntries.forEach((entry) => {
      const platform = entry.platform === 'auto' ? 'auto' : entry.platform;
      platforms[entry.file.name] = platform;
    });

    // Append files (FastAPI expects 'files' for List[UploadFile])
    fileEntries.forEach((entry) => {
      formData.append('files', entry.file);
    });

    // Append platform mapping as JSON
    formData.append('platforms', JSON.stringify(platforms));

    setIsSubmitting(true);
    setError(null);
    setResponse(null);
    setMultiResponse(null);

    try {
      // Use /api/gst/generate for multi-file support
      const url = `${API_BASE_URL}/api/gst/generate`;
      const res = await fetch(url, { method: 'POST', body: formData });
      
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(body.detail || body.message || 'Failed to generate GST JSON');
      }
      
      const data = await res.json();
      
      // Check if it's a multi-file response
      if (data.results && Array.isArray(data.results)) {
        setMultiResponse(data as MultiFileResponse);
      } else {
        // Single file response (backward compatibility)
        setResponse(data as GstResponse);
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
    handleDownloadForFile(response.fileId, mode);
  };

  const handleDownloadForFile = async (fileId: string, mode: 'json' | 'xlsx') => {
    const endpoint =
      mode === 'json'
        ? `${API_BASE_URL}/api/gst/export/json?fileId=${fileId}`
        : `${API_BASE_URL}/api/gst/export/xlsx?fileId=${fileId}`;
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
      mode === 'json' ? `gstflow-${fileId}.json` : `gstflow-${fileId}.xlsx`;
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
          <span className="upload-helper">
            Upload one or more CSV/XLS/XLSX files. {fileEntries.length > 0 && `(${fileEntries.length} selected)`}
          </span>
        </label>
        <input
          id="file-upload"
          type="file"
          multiple
          accept=".csv,.xlsx,.xls"
          className="hidden-input"
          onChange={handleFilesChange}
        />
        {fileEntries.length > 0 && (
          <>
            <ul className="file-list">
              {fileEntries.map((entry) => (
                <li key={entry.id} className="file-entry-item">
                  <span className="file-name" title={entry.file.name}>
                    {entry.file.name} ({(entry.file.size / 1024).toFixed(1)} KB)
                  </span>
                  <select
                    className="platform-select"
                    value={entry.platform}
                    onChange={(e) => handlePlatformChange(entry.id, e.target.value as Platform)}
                    onClick={(e) => e.stopPropagation()}
                  >
                    <option value="auto">Auto-detect</option>
                    <option value="amazon">Amazon</option>
                    <option value="flipkart">Flipkart</option>
                  </select>
                  <button
                    className="remove-button"
                    type="button"
                    onClick={() => handleRemoveFile(entry.id)}
                    aria-label={`Remove ${entry.file.name}`}
                  >
                    ×
                  </button>
                </li>
              ))}
            </ul>
            <button className="clear-button" type="button" onClick={handleClearFiles}>
              Clear all files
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
            <h3>Generation Complete</h3>
            <p>File ready: {response.file}</p>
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
            <h3>GST JSON</h3>
            <JsonViewer data={response.json} />
          </div>
        </div>
      )}

      {multiResponse && (
        <div className="results-grid" style={{ gridTemplateColumns: '1fr' }}>
          <div className="result-card">
            <h3>
              {multiResponse.status === 'success' ? 'All Files Processed' : 'Partial Success'}
            </h3>
            <div className="file-results-list">
              {multiResponse.results.map((result, idx) => (
                <div key={idx} className="file-result-item">
                  <div className="file-result-header">
                    <span className="file-result-name">{result.fileName}</span>
                    <span className={`file-result-status ${result.status}`}>
                      {result.status === 'success' ? '✓ Success' : '✗ Error'}
                    </span>
                  </div>
                  {result.status === 'success' && result.fileId && (
                    <div className="actions">
                      <button
                        className="secondary-button"
                        type="button"
                        onClick={() => handleDownloadForFile(result.fileId!, 'json')}
                      >
                        Download JSON
                      </button>
                      <button
                        className="secondary-button"
                        type="button"
                        onClick={() => handleDownloadForFile(result.fileId!, 'xlsx')}
                      >
                        Download Excel
                      </button>
                    </div>
                  )}
                  {result.status === 'error' && (
                    <p className="error-banner" style={{ marginTop: '0.5rem', fontSize: '0.9rem' }}>
                      {result.error || 'Processing failed'}
                    </p>
                  )}
                  {result.status === 'success' && result.gst_json && (
                    <details style={{ marginTop: '0.5rem' }}>
                      <summary>View GST JSON</summary>
                      <JsonViewer data={result.gst_json} />
                    </details>
                  )}
                </div>
              ))}
            </div>
          </div>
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
