import React, { useEffect } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Typography,
  Box,
  IconButton,
  Paper,
} from '@mui/material';
import CloseIcon from '@mui/icons-material/Close';
import { type Thread, type EmailMessage } from '../../hooks/useChat';

type ThreadModalProps = {
  open: boolean;
  onClose: () => void;
  thread: Thread | null;
  highlightText?: string;
};

const ThreadModal = ({ open, onClose, thread, highlightText }: ThreadModalProps) => {


  useEffect(() => {
    if (open && highlightText) {
      // Wait for render
      setTimeout(() => {
        const element = document.querySelector('.highlight-target');
        if (element) {
          element.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
      }, 300); // Increased timeout slightly to ensure rendering is complete
    }
  }, [open, thread, highlightText]);

  if (!thread) return null;

  const highlightContent = (text: string) => {
    if (!highlightText || !text) return text;
    
    // Since we now pass the EXACT substring from the content, we can just split by it.
    // We escape it just in case it contains special regex characters.
    const escapedHighlight = highlightText.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    
    try {
      const regex = new RegExp(`(${escapedHighlight})`, 'g');
      const parts = text.split(regex);
      
      if (parts.length === 1) return text;

      return (
        <>
          {parts.map((part, i) => {
            // Every odd index is a match because we used capturing group
            const isMatch = i % 2 === 1;
            
            if (isMatch) {
              return (
                <Box
                  key={i}
                  className="highlight-target" // Add class for scrolling
                  component="span"
                  sx={{
                    backgroundColor: 'rgba(33, 150, 243, 0.3)', // Blue highlight
                    borderBottom: '2px solid #2196f3',
                    display: 'inline',
                  }}
                >
                  {part}
                </Box>
              );
            }
            
            return <React.Fragment key={i}>{part}</React.Fragment>;
          })}
        </>
      );
    } catch (e) {
      console.error("Invalid regex for highlighting:", e);
      return text;
    }
  };

  return (
    <Dialog
      open={open}
      onClose={onClose}
      maxWidth="lg"
      fullWidth
      PaperProps={{
        sx: {
          borderRadius: 2,
          bgcolor: 'background.paper',
          height: '80vh',
        },
      }}
    >
      <DialogTitle
        sx={{
          m: 0,
          p: 2,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          borderBottom: '1px solid',
          borderColor: 'divider',
        }}
      >
        <Box>
          <Typography variant="h6" component="div" sx={{ fontWeight: 600 }}>
            Thread Details
          </Typography>
        </Box>
        <IconButton
          aria-label="close"
          onClick={onClose}
          sx={{
            color: (theme) => theme.palette.grey[500],
          }}
        >
          <CloseIcon />
        </IconButton>
      </DialogTitle>
      <DialogContent dividers className="thread-modal-content" sx={{ p: 3, bgcolor: 'background.default', border: 'none' }}>
        {thread.emails.map((email: EmailMessage, index: number) => (
          <Paper
            key={email.id || index}
            elevation={0}
            sx={{
              mb: 3,
              overflow: 'hidden',
              borderRadius: 3,
              border: '1px solid',
              borderColor: 'divider',
              bgcolor: 'background.paper',
            }}
          >
            {/* Header Section */}
            <Box
              sx={{
                p: 2.5,
                bgcolor: (theme) => theme.palette.action.hover,
                borderBottom: '1px solid',
                borderColor: 'divider',
              }}
            >
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 1.5 }}>
                <Typography variant="h6" color="primary.main" sx={{ fontWeight: 700, lineHeight: 1.3, flex: 1, mr: 2 }}>
                  {email.topic || 'No Subject'}
                </Typography>
                <Typography variant="caption" sx={{ color: 'text.secondary', whiteSpace: 'nowrap', mt: 0.5, fontWeight: 500 }}>
                  {new Date(email.date).toLocaleString(undefined, {
                    weekday: 'short',
                    year: 'numeric',
                    month: 'short',
                    day: 'numeric',
                    hour: '2-digit',
                    minute: '2-digit',
                  })}
                </Typography>
              </Box>

              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
                <Box sx={{ display: 'flex', alignItems: 'baseline', gap: 1 }}>
                  <Typography variant="body2" sx={{ color: 'text.secondary', width: 40, fontWeight: 600 }}>
                    From:
                  </Typography>
                  <Typography variant="body2" sx={{ fontWeight: 500, color: 'text.primary' }}>
                    {email.from_address}
                  </Typography>
                </Box>
                <Box sx={{ display: 'flex', alignItems: 'baseline', gap: 1 }}>
                  <Typography variant="body2" sx={{ color: 'text.secondary', width: 40, fontWeight: 600 }}>
                    To:
                  </Typography>
                  <Typography variant="body2" sx={{ fontWeight: 500, color: 'text.primary' }}>
                    {email.to_address}
                  </Typography>
                </Box>
              </Box>
            </Box>

            {/* Content Section */}
            <Box sx={{ p: 3 }}>
              <Typography 
                variant="body1" 
                sx={{ 
                  whiteSpace: 'pre-wrap', 
                  fontFamily: 'inherit',
                  lineHeight: 1.6,
                  color: 'text.primary'
                }}
              >
                {highlightContent(email.content || '')}
              </Typography>
            </Box>
          </Paper>
        ))}
      </DialogContent>
      <DialogActions sx={{ p: 2, borderTop: '1px solid', borderColor: 'divider' }}>
        <Button onClick={onClose} variant="contained" color="primary">
          Close
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default ThreadModal;
