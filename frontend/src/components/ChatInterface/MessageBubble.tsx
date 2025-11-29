import { Box, Tooltip } from '@mui/material';
import { type Message } from '../../hooks/useChat';
import './ChatInterface.css';

type MessageBubbleProps = {
  message: Message;
};

const MessageBubble = ({ message }: MessageBubbleProps) => {
  const isUser = message.role === 'user';

  return (
    <Box className={`message-bubble-container ${isUser ? 'user' : 'assistant'}`}>
      <Box className={`message-bubble ${isUser ? 'user' : 'assistant'}`}>
        {message.content}
      </Box>

      {!isUser && message.citations && message.citations.length > 0 && (
        <Box className="citations-container">
          {message.citations.map((citation, index) => (
            <Tooltip key={index} title={citation.exact_quote} arrow>
              <Box className="citation-chip">
                📎 {citation.source_file}
              </Box>
            </Tooltip>
          ))}
        </Box>
      )}
    </Box>
  );
};

export default MessageBubble;
