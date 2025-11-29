import { Box } from '@mui/material';
import { type Message } from '../../hooks/useChat';
import MessageBubble from './MessageBubble';
import ChatPlaceholder from './ChatPlaceholder';
import './ChatInterface.css';

type MessageListProps = {
  messages: Message[];
  isLoading: boolean;
  error: string | null;
  onOpenModal: () => void;
};

const MessageList = ({ messages, isLoading, error, onOpenModal }: MessageListProps) => {
  if (messages.length === 0) {
    return (
      <Box className="chat-messages-area">
        <ChatPlaceholder onOpenModal={onOpenModal} />
      </Box>
    );
  }

  return (
    <Box className="chat-messages-area">
      {messages.map((msg, index) => (
        <MessageBubble key={index} message={msg} />
      ))}

      {isLoading && (
        <Box className="message-bubble-container assistant">
          <Box className="message-bubble assistant">
            <Box className="typing-indicator">
              <Box className="typing-dot" />
              <Box className="typing-dot" />
              <Box className="typing-dot" />
            </Box>
          </Box>
        </Box>
      )}

      {error && (
        <Box className="error-message">
          ⚠️ {error}
        </Box>
      )}
    </Box>
  );
};

export default MessageList;
