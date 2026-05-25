import React, { useState } from 'react';
import DocumentUpload from './components/DocumentUpload';
import ChatInterface from './components/ChatInterface';
import './App.css';

function App() {
  const [documents, setDocuments] = useState([]);
  const [refreshChat, setRefreshChat] = useState(0);

  const handleUploadSuccess = (filename) => {
    setDocuments([...documents, filename]);
    setRefreshChat(prev => prev + 1);
  };

  return (
    <div className="app-wrapper">
      {/* SIDEBAR - FIXED, NEVER MOVES */}
      <aside className="sidebar">
        <div className="sidebar-header">
          <h2>📚 Doc Assistant</h2>
        </div>

        <div className="sidebar-content">
          <DocumentUpload onUploadSuccess={handleUploadSuccess} />
          
          <div className="documents-section">
            <h3>Uploaded Documents</h3>
            {documents.length === 0 ? (
              <p className="no-documents">No documents yet</p>
            ) : (
              <ul className="documents-list">
                {documents.map((doc, idx) => (
                  <li key={idx}>📄 {doc}</li>
                ))}
              </ul>
            )}
          </div>
        </div>
      </aside>

      {/* MAIN CONTENT - CHAT TAKES REST OF SCREEN */}
      <main className="main-content">
        <header className="header">
          <h1>🤖 Doc Assistant</h1>
          <p>Upload documents and ask questions</p>
        </header>

        {/* CHAT INTERFACE - HAS ITS OWN SCROLLING */}
        <ChatInterface key={refreshChat} />
      </main>
    </div>
  );
}

export default App;