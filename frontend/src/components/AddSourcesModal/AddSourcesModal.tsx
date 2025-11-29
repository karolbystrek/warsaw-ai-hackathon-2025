import { useRef } from 'react';
import { 
  Dialog, 
  DialogContent, 
  IconButton, 
  Typography, 
  Box, 
  Alert,
  Collapse
} from '@mui/material';
import CloseIcon from '@mui/icons-material/Close';
import { useFileUpload } from '../../hooks/useFileUpload';
import FileUploadArea from './FileUploadArea';

const allowedExtensions = ['.txt'];

type AddSourcesModalProps = {
  open: boolean;
  onClose: () => void;
}

const AddSourcesModal = ({ open, onClose }: AddSourcesModalProps) => {
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleUpload = (files: File[]) => {
    console.log('Uploading files:', files.map(f => f.name));
  };

  const {
    isDragging,
    error,
    handleDragOver,
    handleDragLeave,
    handleDrop,
    handleFileSelect,
    resetError
  } = useFileUpload({
    allowedExtensions,
    onUpload: handleUpload
  });

  const onBrowseClick = () => {
    fileInputRef.current?.click();
  };

  return (
    <Dialog 
      open={open} 
      onClose={onClose}
      maxWidth="md"
      fullWidth
      PaperProps={{
        sx: {
          bgcolor: '#1E1E1E', // Dark background matching the image
          color: 'white',
          borderRadius: 3,
          backgroundImage: 'none',
          maxWidth: '800px'
        }
      }}
      BackdropProps={{
        sx: {
          backgroundColor: 'rgba(0, 0, 0, 0.7)', // Darkened background
        }
      }}
    >
      <Box sx={{ p: 1, display: 'flex', justifyContent: 'space-between', alignItems: 'center', pl: 3, pr: 2, pt: 2 }}>
        <Typography variant="h5" component="div" sx={{ fontWeight: 500 }}>
          Add sources
        </Typography>
        <IconButton onClick={onClose} sx={{ color: 'white' }}>
          <CloseIcon />
        </IconButton>
      </Box>

      <DialogContent sx={{ p: 4 }}>
        <Collapse in={!!error}>
          <Alert 
            severity="error" 
            onClose={resetError}
            sx={{ mb: 2, bgcolor: 'rgba(211, 47, 47, 0.1)', color: '#ffcdd2', '& .MuiAlert-icon': { color: '#ef5350' } }}
          >
            {error}
          </Alert>
        </Collapse>

        <input
          type="file"
          ref={fileInputRef}
          onChange={handleFileSelect}
          style={{ display: 'none' }}
          accept=".txt"
          multiple
        />

        <FileUploadArea
          isDragging={isDragging}
          handleDragOver={handleDragOver}
          handleDragLeave={handleDragLeave}
          handleDrop={handleDrop}
          onBrowseClick={onBrowseClick}
        />

        <Typography variant="caption" display="block" sx={{ mt: 2, color: '#9AA0A6', textAlign: 'center' }}>
          Supported file types: <Box component="span" sx={{ color: '#8AB4F8' }}>{allowedExtensions.join(', ')}</Box>
        </Typography>
      </DialogContent>
    </Dialog>
  );
};

export default AddSourcesModal;
