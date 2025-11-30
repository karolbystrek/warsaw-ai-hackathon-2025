import { Box, Typography, Button } from '@mui/material';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';

type ChatPlaceholderProps = {
  onOpenModal: () => void;
};

const ChatPlaceholder = ({ onOpenModal }: ChatPlaceholderProps) => {
  return (
    <Box className="chat-placeholder">
      <Typography variant="h4" className="chat-placeholder-text">
        Add sources to get started
      </Typography>
      <Button
        variant="outlined"
        startIcon={<CloudUploadIcon />}
        onClick={onOpenModal}
        className="chat-placeholder-button"
      >
        Add source
      </Button>
    </Box>
  );
};

export default ChatPlaceholder;
