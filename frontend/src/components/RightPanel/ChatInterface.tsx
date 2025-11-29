import { useState } from 'react';
import { Box, TextField, IconButton, Paper, Typography, Icon } from '@mui/material';
import SendIcon from '@mui/icons-material/Send';
import AutoAwesomeIcon from '@mui/icons-material/AutoAwesome';
import './ChatInterface.css';

type Props = {
  onToggle: () => void;
};

const ChatInterface = ({ onToggle }: Props) => {
  const [message, setMessage] = useState('');

  const handleSend = () => {
    if (message.trim()) {
      console.log('Sending message:', message);
      setMessage('');
    }
  };

  return (
    <Box className="chat-interface-container">
      {/* Chat Header */}
      <Box className="chat-header">
        <Box className="chat-header-content">
          <AutoAwesomeIcon color="primary" />
          <Typography variant="subtitle1" fontWeight={500}>
            Chat
          </Typography>
        </Box>
        <IconButton onClick={onToggle} color="inherit">
          <Icon baseClassName="material-symbols-outlined">dock_to_right</Icon>
        </IconButton>
      </Box>

      {/* Messages Area */}
      <Box className="chat-messages-area">
        <Box className="chat-placeholder">
          <AutoAwesomeIcon className="chat-placeholder-icon" />
          <Typography variant="body1">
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
    </Box>
  );
};

export default ChatInterface;
