import React, { useState } from 'react';
import { Box, TextField, IconButton, Paper, Typography } from '@mui/material';
import SendIcon from '@mui/icons-material/Send';
import AutoAwesomeIcon from '@mui/icons-material/AutoAwesome';

const ChatInterface: React.FC = () => {
  const [message, setMessage] = useState('');

  const handleSend = () => {
    if (message.trim()) {
      console.log('Sending message:', message);
      setMessage('');
    }
  };

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
      {/* Chat Header */}
      <Box sx={{ p: 2, borderBottom: '1px solid rgba(255, 255, 255, 0.12)', display: 'flex', alignItems: 'center', gap: 1 }}>
        <AutoAwesomeIcon color="primary" />
        <Typography variant="subtitle1" fontWeight={500}>
          Chat
        </Typography>
      </Box>

      {/* Messages Area */}
      <Box sx={{ flex: 1, p: 2, overflowY: 'auto', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
        <Box sx={{ textAlign: 'center', color: 'text.secondary', maxWidth: '80%' }}>
          <AutoAwesomeIcon sx={{ fontSize: 40, mb: 2, opacity: 0.5 }} />
          <Typography variant="body1">
            Add a source to get started
          </Typography>
        </Box>
      </Box>

      {/* Input Area */}
      <Box sx={{ p: 2, borderTop: '1px solid rgba(255, 255, 255, 0.12)' }}>
        <Paper
          component="form"
          sx={{ 
            p: '2px 4px', 
            display: 'flex', 
            alignItems: 'center', 
            borderRadius: 8, 
            bgcolor: 'background.default', 
          }}
          onSubmit={(e) => { e.preventDefault(); handleSend(); }}
        >
          <TextField
            sx={{ ml: 1, flex: 1 }}
            placeholder="Type a message..."
            variant="standard"
            InputProps={{ disableUnderline: true }}
            value={message}
            onChange={(e) => setMessage(e.target.value)}
          />
          <IconButton type="button" sx={{ p: '10px' }} aria-label="send" onClick={handleSend} disabled={!message.trim()}>
            <SendIcon />
          </IconButton>
        </Paper>
      </Box>
    </Box>
  );
};

export default ChatInterface;
