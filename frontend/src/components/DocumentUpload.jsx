import React, { useState } from 'react';
import { Upload, AlertCircle, CheckCircle } from 'lucide-react';

export default function DocumentUpload({ onUploadSuccess }) {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const handleFileChange = async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;

    // Validate file
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setError('Please upload a PDF file');
      return;
    }

    if (file.size > 50 * 1024 * 1024) {
      setError('File size must be less than 50MB');
      return;
    }

    setUploading(true);
    setError('');
    setSuccess('');

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('http://localhost:8000/upload', {
        method: 'POST',
        body: formData
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Upload failed');
      }

      const data = await response.json();
      
      setSuccess(`✅ Uploaded ${data.documents} chunks from ${data.filename}`);
      onUploadSuccess(data.filename);
      
      // Clear success message after 4 seconds
      setTimeout(() => setSuccess(''), 4000);
    } catch (err) {
      const errorMsg = err instanceof Error ? err.message : 'Upload failed';
      setError(`❌ ${errorMsg}`);
      console.error('Upload error:', err);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="upload-section">
      <label htmlFor="pdf-input" className="upload-label">
        <div className={`upload-area ${uploading ? 'uploading' : ''}`}>
          <Upload 
            size={32} 
            color={uploading ? '#a0aec0' : '#667eea'} 
            style={{ marginBottom: '0.5rem' }}
          />
          <p>{uploading ? 'Uploading...' : 'Click to upload PDF'}</p>
          <span style={{ fontSize: '0.85rem', color: '#6b7280' }}>
            {uploading ? 'Processing...' : 'Max 50MB'}
          </span>
          <input
            id="pdf-input"
            type="file"
            accept=".pdf"
            onChange={handleFileChange}
            disabled={uploading}
            style={{ display: 'none' }}
          />
        </div>
      </label>
      
      {error && (
        <div className="error-message">
          <AlertCircle size={16} style={{ flexShrink: 0 }} />
          <span>{error}</span>
        </div>
      )}
      
      {success && (
        <div className="success-message">
          <CheckCircle size={16} style={{ flexShrink: 0 }} />
          <span>{success}</span>
        </div>
      )}
    </div>
  );
}