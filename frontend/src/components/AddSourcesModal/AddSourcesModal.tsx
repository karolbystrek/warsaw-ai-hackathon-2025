import { useRef } from 'react';
import { 
  Dialog, 
  DialogContent, 
  IconButton, 
  Typography, 
  Box, 
  Alert,
  Collapse,
  CircularProgress,
  Backdrop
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
  const { uploadFiles, isUploading } = useUploadSources();

  const handleUpload = (files: File[]) => {
    console.log('Uploading files:', files.map(f => f.name));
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
        <Backdrop
          sx={{ 
            color: '#fff', 
            zIndex: (theme) => theme.zIndex.drawer + 1,
            position: 'absolute',
            borderRadius: 1
          }}
          open={isUploading}
        >
          <CircularProgress color="inherit" />
        </Backdrop>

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

        <FileUploadArea
          isDragging={isDragging}
          handleDragOver={handleDragOver}
          handleDragLeave={handleDragLeave}
          handleDrop={handleDrop}
          onBrowseClick={onBrowseClick}
        />

        <Typography variant="caption" display="block" className="add-sources-supported-types">
          Supported file types: <Box component="span" className="add-sources-highlight">{allowedExtensions.join(', ')}</Box>
        </Typography>
      </DialogContent>
    </Dialog>
  );
};

export default AddSourcesModal;
