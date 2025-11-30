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
    if (!text || !quote) {
      console.warn('[MessageBubble] findBestMatch: pusty text lub quote');
      return null;
    }

    console.log('[MessageBubble] findBestMatch - szukam cytatu:', {
      quoteLength: quote.length,
      quotePreview: quote.substring(0, 100) + (quote.length > 100 ? '...' : ''),
      textLength: text.length,
    });

    // Backend zwraca już dokładny cytat ze źródła (z \n, wcięciami, etc.)
    // Możemy użyć prostego includes
    if (text.includes(quote)) {
      console.log('[MessageBubble] ✓ Znaleziono dokładny match (includes)');
      return quote;
    }

    // Jeśli nie znaleziono - może być problem z białymi znakami
    // Spróbuj normalizacji jako fallback
    const normalize = (str: string) => 
      str.toLowerCase().replace(/\s+/g, ' ').trim();
    
    const normText = normalize(text);
    const normQuote = normalize(quote);

    if (normText.includes(normQuote)) {
      console.log('[MessageBubble] ✓ Znaleziono po normalizacji');
      // Znaleziono po normalizacji - zwróć oryginalny cytat
      return quote;
    }

    console.warn('[MessageBubble] ✗ Nie znaleziono cytatu (ani dokładnie, ani po normalizacji)');
    return null;
  };

  const handleCitationClick = (citation: Citation) => {
    console.log('\n[MessageBubble] ═══ KLIKNIĘTO CYTAT ═══');
    console.log('[MessageBubble] Citation:', {
      source_file: citation.source_file,
      thread_id: citation.thread_id,
      quoteLength: citation.exact_quote.length,
      quotePreview: citation.exact_quote.substring(0, 150) + (citation.exact_quote.length > 150 ? '...' : ''),
    });
    console.log('[MessageBubble] Dostępne threads:', message.threads?.length || 0);

    let foundThread: Thread | undefined;
    let exactHighlight: string | null = null;

    // Try to find the thread and the exact quote match
    if (message.threads) {
      for (let i = 0; i < message.threads.length; i++) {
        const thread = message.threads[i];
        console.log(`[MessageBubble] Sprawdzam thread ${i+1}/${message.threads.length}:`, {
          thread_id: thread.thread_id,
          emails_count: thread.emails.length,
        });
        
        // Search ONLY in email contents (not in metadata)
        const allEmailContent = thread.emails.map(email => email.content || '').join('\n---\n');
        console.log(`[MessageBubble] Email content length: ${allEmailContent.length}`);
        
        // Try to find quote in email contents
        const match = findBestMatch(allEmailContent, citation.exact_quote);
        if (match) {
          console.log(`[MessageBubble] ✓ Znaleziono match w thread ${thread.thread_id}`);
          foundThread = thread;
          exactHighlight = match;
          break;
        } else {
          console.log(`[MessageBubble] ✗ Brak matcha w thread ${thread.thread_id}`);
        }
      }
    }

    if (foundThread && exactHighlight) {
        console.log('[MessageBubble] ✓ SUKCES - otwieramy modal z threadem:', foundThread.thread_id);
        setSelectedThread(foundThread);
        setHighlightText(exactHighlight);
        setIsThreadModalOpen(true);
    } else {
        console.log('[MessageBubble] Próba fallback: szukamy po thread_id');
        // Fallback: try to match by thread_id if available
        const threadById = message.threads?.find(t => 
            t.thread_id.toString() === citation.thread_id
        );

        if (threadById) {
             console.log('[MessageBubble] ✓ Znaleziono po thread_id:', citation.thread_id);
             setSelectedThread(threadById);
             setHighlightText(citation.exact_quote); // Try with original quote
             setIsThreadModalOpen(true);
        } else {
            console.warn('[MessageBubble] ✗ PORAŻKA - nie znaleziono threadu. Pokazuję modal z cytatem.');
            // Last resort: show citation modal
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
              // Find thread by checking if citation is in email content
              // Backend zwraca dokładny cytat, możemy użyć prostego includes
              const thread = message.threads?.find(t => 
                t.emails.some(email => email.content && email.content.includes(citation.exact_quote))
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
