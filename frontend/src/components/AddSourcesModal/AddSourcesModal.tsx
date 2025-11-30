import { useRef, useEffect } from 'react';
import { 
  Dialog, 
  DialogContent, 
  IconButton, 
  Typography, 
  Box, 
  Alert,
  Collapse,
  CircularProgress,
  Icon,
  Button
} from '@mui/material';
import CloseIcon from '@mui/icons-material/Close';
import { useFileUpload } from '../../hooks/useFileUpload';
import { useUploadSources } from '../../hooks/useUploadSources';
import FileUploadArea from './FileUploadArea';
import { useThreadsContext } from '../../context/ThreadsContext';
import './AddSourcesModal.css';

const allowedExtensions = ['.txt'];

type AddSourcesModalProps = {
  open: boolean;
  onClose: () => void;
}

const AddSourcesModal = ({ open, onClose }: AddSourcesModalProps) => {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const { uploadFiles, isUploading, isSuccess, reset } = useUploadSources();

  const { triggerRefresh } = useThreadsContext();
  const triggeredRef = useRef(false);

  useEffect(() => {
    if (isSuccess && !triggeredRef.current) {
      triggerRefresh();
      triggeredRef.current = true;
    }
  }, [isSuccess, triggerRefresh]);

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
    reset();
    triggeredRef.current = false;
    onClose();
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
            <CircularProgress size={40} sx={{ mb: 2 }} />
            <Typography variant="h6" gutterBottom>
              Processing files...
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Please wait while we process your documents.
            </Typography>
          </Box>
        ) : isSuccess ? (
          <Box sx={{ width: '100%', mt: 4, mb: 4, textAlign: 'center' }}>
            <Icon baseClassName="material-symbols-outlined" sx={{ fontSize: 48, color: '#4caf50', mb: 2 }}>check_circle</Icon>
            <Typography variant="h6" gutterBottom>
              Upload Complete!
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
              Your sources have been successfully added.
            </Typography>
            <Box sx={{ display: 'flex', gap: 2, justifyContent: 'center' }}>
              <Button 
                variant="outlined" 
                onClick={() => {
                  reset();
                  triggeredRef.current = false;
                }}
              >
                Upload more
              </Button>
            </Box>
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
