import { useRef, useEffect } from 'react';
import { 
  Dialog, 
  DialogContent, 
  IconButton, 
  Typography, 
  Box, 
  Alert,
  Collapse,
  LinearProgress
} from '@mui/material';
import CloseIcon from '@mui/icons-material/Close';
import { useFileUpload } from '../../hooks/useFileUpload';
import { useUploadSources } from '../../hooks/useUploadSources';
import FileUploadArea from './FileUploadArea';
import './AddSourcesModal.css';

const allowedExtensions = ['.txt'];

type AddSourcesModalProps = {
  open: boolean;
  onClose: () => void;
}

const AddSourcesModal = ({ open, onClose }: AddSourcesModalProps) => {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const { uploadFiles, isUploading, uploadProgress, isSuccess } = useUploadSources();

  // Auto-close when success
  useEffect(() => {
    if (isSuccess) {
      const timer = setTimeout(() => {
        onClose();
      }, 1000); // Give user a moment to see 100%
      return () => clearTimeout(timer);
    }
  }, [isSuccess, onClose]);

  const handleUpload = (files: File[]) => {
    uploadFiles(files);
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
    if (!isUploading) {
      fileInputRef.current?.click();
    }
  };

  const handleClose = () => {
    if (!isUploading) {
      onClose();
    }
  };

  return (
    <Dialog 
      open={open} 
      onClose={handleClose}
      maxWidth="md"
      fullWidth
      PaperProps={{
        className: 'add-sources-modal-paper'
      }}
      BackdropProps={{
        className: 'add-sources-modal-backdrop'
      }}
    >
      <Box className="add-sources-header">
        <Typography variant="h5" component="div" className="add-sources-title">
          Add sources
        </Typography>
        <IconButton 
          onClick={handleClose} 
          className="add-sources-close-button"
          disabled={isUploading}
        >
          <CloseIcon />
        </IconButton>
      </Box>

      <DialogContent className="add-sources-content" sx={{ position: 'relative' }}>
        <Collapse in={!!error}>
          <Alert 
            severity="error" 
            onClose={resetError}
            className="add-sources-alert"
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
          disabled={isUploading}
        />

        {isUploading ? (
          <Box sx={{ width: '100%', mt: 4, mb: 4, textAlign: 'center' }}>
            <Typography variant="h6" gutterBottom>
              Processing files... {uploadProgress}%
            </Typography>
            <LinearProgress variant="determinate" value={uploadProgress} sx={{ height: 10, borderRadius: 5 }} />
            <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
              Please wait while we process your documents.
            </Typography>
          </Box>
        ) : (
          <FileUploadArea
            isDragging={isDragging}
            handleDragOver={handleDragOver}
            handleDragLeave={handleDragLeave}
            handleDrop={handleDrop}
            onBrowseClick={onBrowseClick}
          />
        )}

        {!isUploading && (
          <Typography variant="caption" display="block" className="add-sources-supported-types">
            Supported file types: <Box component="span" className="add-sources-highlight">{allowedExtensions.join(', ')}</Box>
          </Typography>
        )}
      </DialogContent>
    </Dialog>
  );
};

export default AddSourcesModal;
