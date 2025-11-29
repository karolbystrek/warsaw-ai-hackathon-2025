import { Paper, Box, Typography } from '@mui/material';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';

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
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      onClick={onBrowseClick}
      sx={{
        border: '1px dashed',
        borderColor: isDragging ? '#8AB4F8' : '#5F6368',
        borderRadius: 2,
        bgcolor: isDragging ? 'rgba(138, 180, 248, 0.08)' : 'transparent',
        p: 6,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        cursor: 'pointer',
        transition: 'all 0.2s ease-in-out',
        '&:hover': {
          borderColor: '#8AB4F8',
          bgcolor: 'rgba(138, 180, 248, 0.04)'
        }
      }}
    >
      <Box 
        sx={{ 
          width: 48, 
          height: 48, 
          borderRadius: '50%', 
          bgcolor: 'rgba(138, 180, 248, 0.1)', 
          display: 'flex', 
          alignItems: 'center', 
          justifyContent: 'center',
          mb: 2
        }}
      >
        <CloudUploadIcon sx={{ color: '#8AB4F8', fontSize: 28 }} />
      </Box>
      <Typography variant="h6" sx={{ color: 'white', mb: 1 }}>
        Upload sources
      </Typography>
      <Typography variant="body2" sx={{ color: '#9AA0A6' }}>
        Drag & drop or <Box component="span" sx={{ color: '#8AB4F8' }}>choose file</Box> to upload
      </Typography>
    </Paper>
  );
};

export default FileUploadArea;
