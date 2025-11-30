import { Box, Paper, TextField, IconButton, Icon } from '@mui/material';
import SendIcon from '@mui/icons-material/Send';

type ChatInputProps = {
  message: string;
  setMessage: (message: string) => void;
  handleSend: () => void;
  showAddSourceIcon?: boolean;
  onOpenModal?: () => void;
};

const ChatInput = ({ message, setMessage, handleSend, showAddSourceIcon, onOpenModal }: ChatInputProps) => {
  return (
    <Box className="chat-input-area">
      <Paper
        component="form"
        className="chat-input-paper"
        elevation={0}
        onSubmit={(e) => { e.preventDefault(); handleSend(); }}
      >
        <Box className={`chat-input-add-source ${showAddSourceIcon ? 'visible' : ''}`}>
          <IconButton 
            size="small" 
            onClick={onOpenModal}
            className="chat-input-add-button"
          >
            <Icon baseClassName="material-symbols-outlined">add_circle</Icon>
          </IconButton>
        </Box>
        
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
  );
};

export default ChatInput;
