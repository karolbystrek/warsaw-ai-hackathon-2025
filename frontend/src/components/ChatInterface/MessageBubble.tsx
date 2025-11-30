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
  const [highlightTexts, setHighlightTexts] = useState<string[]>([]);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [isThreadModalOpen, setIsThreadModalOpen] = useState(false);

  // Group citations by thread_id
  const citationsByThread = (message.citations || []).reduce((acc, citation) => {
    const key = citation.thread_id;
    if (!acc[key]) {
      acc[key] = [];
    }
    acc[key].push(citation);
    return acc;
  }, {} as Record<string, Citation[]>);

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

    // Get ALL citations for this thread (grouped)
    const allCitationsForThread = citationsByThread[citation.thread_id] || [citation];
    const allQuotes = allCitationsForThread.map(c => c.exact_quote);
    
    console.log(`[MessageBubble] Znaleziono ${allQuotes.length} cytatów dla thread ${citation.thread_id}`);

    let foundThread: Thread | undefined;
    const matchedHighlights: string[] = [];

    // Try to find the thread and all exact quote matches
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
        
        // Try to find ALL quotes in email contents
        let foundAny = false;
        for (const quote of allQuotes) {
          const match = findBestMatch(allEmailContent, quote);
          if (match) {
            matchedHighlights.push(match);
            foundAny = true;
          }
        }
        
        if (foundAny) {
          console.log(`[MessageBubble] ✓ Znaleziono ${matchedHighlights.length} matchów w thread ${thread.thread_id}`);
          foundThread = thread;
          break;
        } else {
          console.log(`[MessageBubble] ✗ Brak matchów w thread ${thread.thread_id}`);
        }
      }
    }

    if (foundThread && matchedHighlights.length > 0) {
        console.log('[MessageBubble] ✓ SUKCES - otwieramy modal z threadem:', foundThread.thread_id, 'i', matchedHighlights.length, 'podświetleniami');
        setSelectedThread(foundThread);
        setHighlightTexts(matchedHighlights);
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
             setHighlightTexts(allQuotes); // Use all quotes for this thread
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
    setHighlightTexts([]);
  };

  return (
    <>
      <Box className={`message-bubble-container ${isUser ? 'user' : 'assistant'}`}>
        <Box className={`message-bubble ${isUser ? 'user' : 'assistant'}`}>
          {message.content}
        </Box>

        {!isUser && message.citations && message.citations.length > 0 && (
          <Box className="citations-container">
            {/* Show one chip per thread_id (grouped citations) */}
            {Object.entries(citationsByThread).map(([threadId, citations]) => {
              // Find thread by checking if any citation is in email content
              const thread = message.threads?.find(t => 
                t.thread_id.toString() === threadId ||
                t.emails.some(email => email.content && citations.some(c => email.content?.includes(c.exact_quote)))
              );
              const chipLabel = thread?.emails[0]?.topic || threadId || citations[0].source_file;
              const citationCount = citations.length;

              return (
                <Tooltip key={threadId} title={`${chipLabel} (${citationCount} ${citationCount === 1 ? 'cytat' : 'cytatów'})`} arrow>
                  <Box
                    className="citation-chip"
                    onClick={() => handleCitationClick(citations[0])}
                    sx={{ cursor: 'pointer' }}
                  >
                    📎 {chipLabel.length > 30 ? chipLabel.substring(0, 30) + '...' : chipLabel}
                    {citationCount > 1 && <span style={{ marginLeft: 4, opacity: 0.7 }}>({citationCount})</span>}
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
        highlightTexts={highlightTexts}
      />
    </>
  );
};

export default MessageBubble;
