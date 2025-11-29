import { useState } from 'react';
import { Box } from '@mui/material';
import AddSourcesModal from '../AddSourcesModal/AddSourcesModal';
import ChatInput from './ChatInput';
import ChatPlaceholder from './ChatPlaceholder';
import './ChatInterface.css';

interface Citation {
  source_file: string;
  exact_quote: string;
  explanation: string;
}

interface Message {
  role: 'user' | 'assistant';
  content: string;
  citations?: Citation[];
}

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const ChatInterface = () => {
  const [message, setMessage] = useState('');
  const [messages, setMessages] = useState<Message[]>([]);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSend = async () => {
    if (!message.trim() || isLoading) return;

    const userMessage = message.trim();
    setMessage('');
    setError(null);

    // Dodaj wiadomość użytkownika
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setIsLoading(true);

    try {
      const response = await fetch(`${API_BASE_URL}/api/chat/ask`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question: userMessage }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      if (data.success) {
        setMessages(prev => [
          ...prev,
          {
            role: 'assistant',
            content: data.answer,
            citations: data.citations,
          },
        ]);
      } else {
        setError(data.error || 'Wystąpił błąd podczas przetwarzania zapytania.');
      }
    } catch (err) {
      console.error('Error sending message:', err);
      setError('Nie można połączyć się z serwerem. Sprawdź czy backend działa.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Box className="chat-interface-container">
      {/* Messages Area */}
      <Box className="chat-messages-area">
        {messages.length === 0 ? (
          <ChatPlaceholder onOpenModal={() => setIsModalOpen(true)} />
        ) : (
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, p: 2 }}>
            {messages.map((msg, index) => (
              <Box
                key={index}
                sx={{
                  alignSelf: msg.role === 'user' ? 'flex-end' : 'flex-start',
                  maxWidth: '70%',
                }}
              >
                <Box
                  sx={{
                    p: 2,
                    borderRadius: 2,
                    bgcolor: msg.role === 'user' ? 'primary.main' : 'grey.100',
                    color: msg.role === 'user' ? 'white' : 'text.primary',
                  }}
                >
                  {msg.content}
                </Box>
                
                {/* Cytaty (tylko dla asystenta) */}
                {msg.role === 'assistant' && msg.citations && msg.citations.length > 0 && (
                  <Box sx={{ mt: 1, display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                    {msg.citations.map((citation, citIndex) => (
                      <Box
                        key={citIndex}
                        sx={{
                          fontSize: '0.75rem',
                          p: 0.5,
                          px: 1,
                          bgcolor: 'grey.200',
                          borderRadius: 1,
                          cursor: 'pointer',
                        }}
                        title={citation.exact_quote}
                      >
                        📎 {citation.source_file}
                      </Box>
                    ))}
                  </Box>
                )}
              </Box>
            ))}
            
            {/* Loading indicator */}
            {isLoading && (
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, p: 2 }}>
                <Box className="loading-dots">
                  <span>.</span>
                  <span>.</span>
                  <span>.</span>
                </Box>
                <span style={{ fontSize: '0.875rem', color: '#666' }}>Szukam odpowiedzi...</span>
              </Box>
            )}
            
            {/* Error message */}
            {error && (
              <Box
                sx={{
                  p: 2,
                  bgcolor: 'error.light',
                  color: 'error.dark',
                  borderRadius: 2,
                  fontSize: '0.875rem',
                }}
              >
                ⚠️ {error}
              </Box>
            )}
          </Box>
        )}
      </Box>

      {/* Input Area */}
      <ChatInput 
        message={message} 
        setMessage={setMessage} 
        handleSend={handleSend} 
      />
      
      <AddSourcesModal open={isModalOpen} onClose={() => setIsModalOpen(false)} />
    </Box>
  );
};

export default ChatInterface;
