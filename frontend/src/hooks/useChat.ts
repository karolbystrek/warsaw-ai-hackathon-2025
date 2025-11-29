import { useState } from 'react';
import { API_ENDPOINTS } from '../config/api';

export type Citation = {
  source_file: string;
  exact_quote: string;
  explanation: string;
};

export type Message = {
  role: 'user' | 'assistant';
  content: string;
  citations?: Citation[];
};

type UseChatReturn = {
  messages: Message[];
  isLoading: boolean;
  error: string | null;
  sendMessage: (content: string) => Promise<void>;
  addMessage: (message: Message) => void;
};

export const useChat = (): UseChatReturn => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const addMessage = (message: Message) => {
    setMessages((prev) => [...prev, message]);
  };

  const sendMessage = async (content: string) => {
    if (!content.trim()) return;

    setIsLoading(true);
    setError(null);

    // Add user message immediately
    const userMessage: Message = { role: 'user', content };
    addMessage(userMessage);

    try {
      const response = await fetch(API_ENDPOINTS.CHAT.ASK, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question: content }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      if (data.success) {
        const assistantMessage: Message = {
          role: 'assistant',
          content: data.answer,
          citations: data.citations,
        };
        addMessage(assistantMessage);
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

  return {
    messages,
    isLoading,
    error,
    sendMessage,
    addMessage,
  };
};
