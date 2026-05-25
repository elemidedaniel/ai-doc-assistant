import React, { useState, useRef, useEffect } from 'react';
import { Send } from 'lucide-react';

export default function ChatInterface() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    setTimeout(() => {
      messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, 0);
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMessage = {
      id: Date.now().toString(),
      type: 'user',
      content: input,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    setMessages(prev => [...prev, userMessage]);
    const question = input;
    setInput('');
    setLoading(true);

    try {
      const response = await fetch('http://localhost:8000/query', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question, top_k: 5 })
      });

      if (!response.ok) {
        throw new Error('Failed to get answer');
      }

      const data = await response.json();

      // Deduplicate sources - keep only unique source names
      const uniqueSources = [];
      const seenSources = new Set();
      
      if (data.sources && Array.isArray(data.sources)) {
        for (const source of data.sources) {
          const sourceName = source.source ? source.source.split('/').pop() : 'Document';
          if (!seenSources.has(sourceName)) {
            seenSources.add(sourceName);
            uniqueSources.push({ source: sourceName });
          }
        }
      }

      const assistantMessage = {
        id: (Date.now() + 1).toString(),
        type: 'assistant',
        content: data.answer,
        sources: uniqueSources,
        confidence: data.confidence || 0,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      const errorMessage = {
        id: (Date.now() + 1).toString(),
        type: 'assistant',
        content: `I apologize, but I encountered an error processing your question. Please try again or rephrase your question.`,
        isError: true,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-interface">
      {/* Messages Container - INDEPENDENT SCROLLING */}
      <div className="messages-container">
        {messages.length === 0 && (
          <div className="chat-empty-state">
            <div className="empty-header">
              <h2>Doc Assistant</h2>
              <p>Ask me anything about your documents</p>
            </div>
            
            <div className="quick-tips">
              <div className="tips-section">
                <h3>💡 Tips</h3>
                <ul>
                  <li>Ask specific questions about document content</li>
                  <li>Use keywords from your documents</li>
                  <li>For best results, upload relevant PDFs first</li>
                </ul>
              </div>
              
              <div className="tips-section">
                <h3>📝 Example Questions</h3>
                <ul>
                  <li>What are the main topics covered?</li>
                  <li>Summarize the key points</li>
                  <li>What does it say about [topic]?</li>
                </ul>
              </div>
            </div>
          </div>
        )}

        {messages.map(msg => (
          <div key={msg.id} className={`message-wrapper ${msg.type}`}>
            <div className="message-bubble">
              <div className="message-avatar">
                {msg.type === 'user' ? '👤' : '🤖'}
              </div>
              
              <div className="message-content-wrapper">
                <div className={`message-content ${msg.isError ? 'error' : ''}`}>
                  {msg.content}
                </div>

                {msg.type === 'assistant' && msg.sources && msg.sources.length > 0 && (
                  <div className="message-sources">
                    <div className="sources-header">
                      <span className="sources-icon">📎</span>
                      <span>Sources ({msg.sources.length})</span>
                    </div>
                    <div className="sources-list">
                      {msg.sources.map((source, idx) => (
                        <span key={idx} className="source-tag">
                          {source.source}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {msg.type === 'assistant' && msg.confidence > 0 && (
                  <div className="message-confidence">
                    <span className="confidence-label">Confidence:</span>
                    <div className="confidence-bar">
                      <div 
                        className="confidence-fill"
                        style={{ 
                          width: `${(msg.confidence) * 100}%`,
                          backgroundColor: msg.confidence > 0.7 ? '#10b981' : msg.confidence > 0.5 ? '#f59e0b' : '#ef4444'
                        }}
                      ></div>
                    </div>
                    <span className="confidence-percent">{(msg.confidence * 100).toFixed(0)}%</span>
                  </div>
                )}
              </div>
            </div>
            
            <div className="message-timestamp">
              {msg.timestamp}
            </div>
          </div>
        ))}

        {loading && (
          <div className="message-wrapper assistant">
            <div className="message-bubble">
              <div className="message-avatar">🤖</div>
              <div className="message-content-wrapper">
                <div className="message-content thinking">
                  <div className="thinking-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                  <span>Thinking...</span>
                </div>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area - FIXED AT BOTTOM */}
      <div className="chat-input-container">
        <div className="input-wrapper">
          <input
            type="text"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyPress={e => e.key === 'Enter' && !e.shiftKey && handleSend()}
            placeholder="Ask a question... (Shift+Enter for new line)"
            disabled={loading}
            className="chat-input"
          />
          
          <button
            onClick={handleSend}
            disabled={loading || !input.trim()}
            className="send-button"
            title="Send message"
          >
            <Send size={20} />
          </button>
        </div>
        
        <div className="input-footer">
          <p>Doc Assistant can make mistakes. Always verify important information.</p>
        </div>
      </div>
    </div>
  );
}