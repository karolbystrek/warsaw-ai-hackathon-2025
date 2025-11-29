import { useState } from 'react';
import { Box, Tooltip } from '@mui/material';
import { type Message, type Citation, type Thread } from '../../hooks/useChat';
import CitationModal from './CitationModal';
import ThreadModal from './ThreadModal';
import './ChatInterface.css';

type MessageBubbleProps = {
  message: Message;
};

const MessageBubble = ({ message }: MessageBubbleProps) => {
  const isUser = message.role === 'user';
  const [selectedCitation, setSelectedCitation] = useState<Citation | null>(null);
  const [selectedThread, setSelectedThread] = useState<Thread | null>(null);
  const [highlightText, setHighlightText] = useState<string>('');
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [isThreadModalOpen, setIsThreadModalOpen] = useState(false);

  const findBestMatch = (text: string, quote: string): string | null => {
    if (!text || !quote) return null;

    const normalize = (str: string) => str.toLowerCase().replace(/\s+/g, '');
    const normText = normalize(text);
    const normQuote = normalize(quote);

    if (!normText.includes(normQuote)) return null;

    // Find the start index in the normalized text
    const normStartIndex = normText.indexOf(normQuote);
    
    // Map back to original text
    let currentNormIndex = 0;
    let originalStartIndex = -1;
    let originalEndIndex = -1;

    for (let i = 0; i < text.length; i++) {
      if (!/\s/.test(text[i])) {
        if (currentNormIndex === normStartIndex) {
          originalStartIndex = i;
        }
        if (currentNormIndex === normStartIndex + normQuote.length - 1) {
          originalEndIndex = i + 1;
          break;
        }
        currentNormIndex++;
      }
    }

    if (originalStartIndex !== -1 && originalEndIndex !== -1) {
      return text.substring(originalStartIndex, originalEndIndex);
    }

    return null;
  };

  const handleCitationClick = (citation: Citation) => {
    let foundThread: Thread | undefined;
    let exactHighlight: string | null = null;

    // Try to find the thread and the exact quote match
    if (message.threads) {
      for (const thread of message.threads) {
        for (const email of thread.emails) {
          if (email.content) {
            const match = findBestMatch(email.content, citation.exact_quote);
            if (match) {
              foundThread = thread;
              exactHighlight = match;
              break;
            }
          }
        }
        if (foundThread) break;
      }
    }

    if (foundThread && exactHighlight) {
        setSelectedThread(foundThread);
        setHighlightText(exactHighlight);
        setIsThreadModalOpen(true);
    } else {
        // Fallback: if we can't find the exact match, just show the citation modal
        // Or we could try to show the thread without highlighting if we matched the thread ID
        // But for now, let's stick to the plan: if found, show thread modal.
        
        // Alternative fallback: try to match by thread_id if available
        const threadById = message.threads?.find(t => 
            t.emails.some(e => e.thread_id.toString() === citation.thread_id)
        );

        if (threadById) {
             setSelectedThread(threadById);
             setHighlightText(citation.exact_quote); // Try with original quote
             setIsThreadModalOpen(true);
        } else {
            setSelectedCitation(citation);
            setIsModalOpen(true);
        }
    }
  };

  const handleCloseModal = () => {
    setIsModalOpen(false);
    setSelectedCitation(null);
  };

  const handleCloseThreadModal = () => {
    setIsThreadModalOpen(false);
    setSelectedThread(null);
    setHighlightText('');
  };

  return (
    <>
      <Box className={`message-bubble-container ${isUser ? 'user' : 'assistant'}`}>
        <Box className={`message-bubble ${isUser ? 'user' : 'assistant'}`}>
          {message.content}
        </Box>

        {!isUser && message.citations && message.citations.length > 0 && (
          <Box className="citations-container">
            {message.citations.map((citation, index) => {
              // Find thread to get subject
              const normalize = (text: string) => text.toLowerCase().replace(/\s+/g, '');
              const normalizedQuote = normalize(citation.exact_quote);
              const thread = message.threads?.find(t => 
                t.emails.some(email => email.content && normalize(email.content).includes(normalizedQuote))
              );
              const chipLabel = thread?.emails[0]?.topic || citation.thread_id || citation.source_file;

              return (
                <Tooltip key={index} title={chipLabel} arrow>
                  <Box
                    className="citation-chip"
                    onClick={() => handleCitationClick(citation)}
                    sx={{ cursor: 'pointer' }}
                  >
                    📎 {chipLabel.length > 30 ? chipLabel.substring(0, 30) + '...' : chipLabel}
                  </Box>
                </Tooltip>
              );
            })}
          </Box>
        )}
      </Box>

      <CitationModal
        open={isModalOpen}
        onClose={handleCloseModal}
        citation={selectedCitation}
      />

      <ThreadModal
        open={isThreadModalOpen}
        onClose={handleCloseThreadModal}
        thread={selectedThread}
        highlightText={highlightText}
      />
    </>
  );
};

export default MessageBubble;
