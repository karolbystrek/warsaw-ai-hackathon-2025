import { 
  Dialog, 
  DialogContent, 
  IconButton, 
  Typography, 
  Box, 
  Paper,
  Stack
} from '@mui/material';
import CloseIcon from '@mui/icons-material/Close';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';

type AddSourcesModalProps = {
  open: boolean;
  onClose: () => void;
}

const AddSourcesModal = ({ open, onClose }: AddSourcesModalProps) => {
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
        <Paper
          variant="outlined"
          sx={{
            border: '1px dashed #5F6368',
            borderRadius: 2,
            bgcolor: 'transparent',
            p: 6,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            cursor: 'pointer',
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

        <Typography variant="caption" display="block" sx={{ mt: 2, color: '#9AA0A6', textAlign: 'center' }}>
          Supported file types: <Box component="span" sx={{ color: '#8AB4F8' }}>.txt</Box>
        </Typography>

        {/* Bottom cards area - Visual only as per screenshot */}
        <Stack direction="row" spacing={2} sx={{ mt: 4 }}>
            {/* We can add the bottom cards later if needed, user focused on upload area */}
        </Stack>
      </DialogContent>
    </Dialog>
  );
};

export default AddSourcesModal;
