import { useState } from 'react';
import { Box, Tooltip } from '@mui/material';
import { type Message, type Citation } from '../../hooks/useChat';
import CitationModal from './CitationModal';
import './ChatInterface.css';

type MessageBubbleProps = {
  message: Message;
};

const MessageBubble = ({ message }: MessageBubbleProps) => {
  const isUser = message.role === 'user';
  const [selectedCitation, setSelectedCitation] = useState<Citation | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  const handleCitationClick = (citation: Citation) => {
    setSelectedCitation(citation);
    setIsModalOpen(true);
  };

  const handleCloseModal = () => {
    setIsModalOpen(false);
    setSelectedCitation(null);
  };

  return (
    <>
      <Box className={`message-bubble-container ${isUser ? 'user' : 'assistant'}`}>
        <Box className={`message-bubble ${isUser ? 'user' : 'assistant'}`}>
          {message.content}
        </Box>

        {!isUser && message.citations && message.citations.length > 0 && (
          <Box className="citations-container">
            {message.citations.map((citation, index) => (
              <Tooltip key={index} title="Click to view details" arrow>
                <Box
                  className="citation-chip"
                  onClick={() => handleCitationClick(citation)}
                  sx={{ cursor: 'pointer' }}
                >
                  📎 {citation.source_file}
                </Box>
              </Tooltip>
            ))}
          </Box>
        )}
      </Box>

      <CitationModal
        open={isModalOpen}
        onClose={handleCloseModal}
        citation={selectedCitation}
      />
    </>
  );
};

export default MessageBubble;
