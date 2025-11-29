import { Paper, Box, Typography } from '@mui/material';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import './FileUploadArea.css';

type FileUploadAreaProps = {
  isDragging: boolean;
  handleDragOver: (e: React.DragEvent) => void;
  handleDragLeave: (e: React.DragEvent) => void;
  handleDrop: (e: React.DragEvent) => void;
  onBrowseClick: () => void;
};

const FileUploadArea = ({
  isDragging,
  handleDragOver,
  handleDragLeave,
  handleDrop,
  onBrowseClick
}: FileUploadAreaProps) => {
  return (
    <Paper
      variant="outlined"
      className={`file-upload-area ${isDragging ? 'dragging' : ''}`}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      onClick={onBrowseClick}
    >
      <Box className="file-upload-icon-container">
        <CloudUploadIcon className="file-upload-icon" />
      </Box>
      <Typography variant="h6" className="file-upload-title">
        Upload sources
      </Typography>
      <Typography variant="body2" className="file-upload-subtitle">
        Drag & drop or <Box component="span" className="file-upload-highlight">choose file</Box> to upload
      </Typography>
    </Paper>
  );
};

export default FileUploadArea;
