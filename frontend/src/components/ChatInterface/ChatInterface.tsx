import { useState } from 'react';
import { Box, TextField, IconButton, Paper, Typography } from '@mui/material';
import SendIcon from '@mui/icons-material/Send';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import AddSourcesModal from '../AddSourcesModal/AddSourcesModal';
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
        <Box className="chat-placeholder">
          <Box className="chat-placeholder-icon-container" onClick={() => setIsModalOpen(true)}>
            <CloudUploadIcon className="chat-placeholder-icon" />
          </Box>
          <Typography variant="h4" sx={{ fontWeight: 400, color: '#E3E3E3' }}>
            Add a source to get started
          </Typography>
        </Box>
      </Box>

      {/* Input Area */}
      <Box className="chat-input-area">
        <Paper
          component="form"
          className="chat-input-paper"
          elevation={0}
          onSubmit={(e) => { e.preventDefault(); handleSend(); }}
        >
          <TextField
            className="chat-input-field"
            placeholder="Type a message..."
            variant="standard"
            InputProps={{ disableUnderline: true }}
            value={message}
            onChange={(e) => setMessage(e.target.value)}
          />
          <IconButton type="button" className="chat-send-button" aria-label="send" onClick={handleSend} disabled={!message.trim()}>
            <SendIcon />
          </IconButton>
        </Paper>
      </Box>
      
      <AddSourcesModal open={isModalOpen} onClose={() => setIsModalOpen(false)} />
    </Box>
  );
};

export default ChatInterface;
