import React from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Typography,
  Box,
  IconButton,
} from '@mui/material';
import CloseIcon from '@mui/icons-material/Close';
import { type Citation } from '../../hooks/useChat';

type CitationModalProps = {
  open: boolean;
  onClose: () => void;
  citation: Citation | null;
};

const CitationModal: React.FC<CitationModalProps> = ({ open, onClose, citation }) => {
  if (!citation) return null;

  return (
    <Dialog
      open={open}
      onClose={onClose}
      maxWidth="md"
      fullWidth
      PaperProps={{
        sx: {
          borderRadius: 2,
          bgcolor: 'background.paper',
          backgroundImage: 'none',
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
        <Typography variant="h6" component="div" sx={{ fontWeight: 600 }}>
          {citation.source_file}
        </Typography>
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
      <DialogContent dividers sx={{ p: 3 }}>
        <Box sx={{ mb: 3 }}>
          <Typography
            variant="subtitle2"
            color="primary"
            gutterBottom
            sx={{ textTransform: 'uppercase', letterSpacing: 1, fontWeight: 700 }}
          >
            Exact Quote
          </Typography>
          <Box
            sx={{
              p: 2,
              bgcolor: 'action.hover',
              borderRadius: 1,
              borderLeft: '4px solid',
              borderColor: 'primary.main',
            }}
          >
            <Typography variant="body1" sx={{ fontStyle: 'italic' }}>
              "{citation.exact_quote}"
            </Typography>
          </Box>
        </Box>

        <Box>
          <Typography
            variant="subtitle2"
            color="primary"
            gutterBottom
            sx={{ textTransform: 'uppercase', letterSpacing: 1, fontWeight: 700 }}
          >
            Explanation
          </Typography>
          <Typography variant="body1" sx={{ lineHeight: 1.6 }}>
            {citation.explanation}
          </Typography>
        </Box>
      </DialogContent>
      <DialogActions sx={{ p: 2, borderTop: '1px solid', borderColor: 'divider' }}>
        <Button onClick={onClose} variant="contained" color="primary">
          Close
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default CitationModal;
