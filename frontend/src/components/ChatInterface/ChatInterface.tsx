import { useState } from 'react';
import { Box } from '@mui/material';
import AddSourcesModal from '../AddSourcesModal/AddSourcesModal';
import ChatInput from './ChatInput';
import ChatPlaceholder from './ChatPlaceholder';
import './ChatInterface.css';

const ChatInterface = () => {
  const [message, setMessage] = useState('');
  const [isModalOpen, setIsModalOpen] = useState(false);

  const handleSend = () => {
    if (message.trim()) {
      console.log('Sending message:', message);
      setMessage('');
    }
  };

  return (
    <Box className="chat-interface-container">
      {/* Messages Area */}
      <Box className="chat-messages-area">
        <ChatPlaceholder onOpenModal={() => setIsModalOpen(true)} />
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
