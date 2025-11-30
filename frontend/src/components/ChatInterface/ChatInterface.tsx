import { useState } from 'react';
import { Box } from '@mui/material';
import AddSourcesModal from '../AddSourcesModal/AddSourcesModal';
import ChatInput from './ChatInput';
import MessageList from './MessageList';
import type { Message } from '../../types/chat';
import './ChatInterface.css';

type ChatInterfaceProps = {
  messages: Message[];
  isLoading: boolean;
  error: string | null;
  sendMessage: (content: string) => Promise<void>;
};

const ChatInterface = ({ messages, isLoading, error, sendMessage }: ChatInterfaceProps) => {
  const [message, setMessage] = useState('');
  const [isModalOpen, setIsModalOpen] = useState(false);

  const handleSend = async () => {
    if (!message.trim() || isLoading) return;

    const userMessage = message.trim();
    setMessage('');
    await sendMessage(userMessage);
  };

  return (
    <Box className="chat-interface-container">
      {/* Messages Area */}
      <MessageList 
        messages={messages} 
        isLoading={isLoading} 
        error={error} 
        onOpenModal={() => setIsModalOpen(true)} 
      />

      {/* Input Area */}
      <ChatInput 
        message={message} 
        setMessage={setMessage} 
        handleSend={handleSend} 
        showAddSourceIcon={messages.length > 0}
        onOpenModal={() => setIsModalOpen(true)}
      />
      
      <AddSourcesModal open={isModalOpen} onClose={() => setIsModalOpen(false)} />
    </Box>
  );
};

export default ChatInterface;
