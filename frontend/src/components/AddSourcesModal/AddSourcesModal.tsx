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
import './AddSourcesModal.css';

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
        <IconButton onClick={onClose} className="add-sources-close-button">
          <CloseIcon />
        </IconButton>
      </Box>

      <DialogContent className="add-sources-content">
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
