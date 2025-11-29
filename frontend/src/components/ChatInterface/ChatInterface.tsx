import { useState } from 'react';
import { Box } from '@mui/material';
import AddSourcesModal from '../AddSourcesModal/AddSourcesModal';
import ChatInput from './ChatInput';
import MessageList from './MessageList';
import { useChat } from '../../hooks/useChat';
import './ChatInterface.css';

const ChatInterface = () => {
  const [message, setMessage] = useState('');
  const [isModalOpen, setIsModalOpen] = useState(false);
  const { messages, isLoading, error, sendMessage } = useChat();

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
      />
      
      <AddSourcesModal open={isModalOpen} onClose={() => setIsModalOpen(false)} />
    </Box>
  );
};

export default ChatInterface;
