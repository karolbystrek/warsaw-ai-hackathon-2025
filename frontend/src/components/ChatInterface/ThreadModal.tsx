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
  Divider,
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
  // Remove scrollRef as we will use class selector
  // const scrollRef = useRef<HTMLSpanElement>(null);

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
      <DialogContent dividers sx={{ p: 3, bgcolor: '#f5f5f5' }}>
        {thread.emails.map((email: EmailMessage, index: number) => (
          <Paper
            key={email.id}
            elevation={1}
            sx={{
              mb: 3,
              p: 3,
              borderRadius: 2,
              border: '1px solid',
              borderColor: 'divider',
            }}
          >
            <Box sx={{ mb: 2 }}>
              <Typography variant="subtitle1" fontWeight="bold">
                {email.topic || 'No Subject'}
              </Typography>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 1 }}>
                <Box>
                  <Typography variant="body2" color="text.secondary">
                    <strong>From:</strong> {email.from_address}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    <strong>To:</strong> {email.to_address}
                  </Typography>
                </Box>
                <Typography variant="body2" color="text.secondary">
                  {new Date(email.date).toLocaleString()}
                </Typography>
              </Box>
            </Box>
            <Divider sx={{ my: 2 }} />
            <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap', fontFamily: 'inherit' }}>
              {highlightContent(email.content || '')}
            </Typography>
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
