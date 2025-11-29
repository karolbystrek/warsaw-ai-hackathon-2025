import { Box, Typography } from '@mui/material';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';

type ChatPlaceholderProps = {
  onOpenModal: () => void;
};

const ChatPlaceholder = ({ onOpenModal }: ChatPlaceholderProps) => {
  return (
    <Box className="chat-placeholder">
      <Box className="chat-placeholder-icon-container" onClick={onOpenModal}>
        <CloudUploadIcon className="chat-placeholder-icon" />
      </Box>
      <Typography variant="h4" sx={{ fontWeight: 400, color: '#E3E3E3' }}>
        Add sources to get started
      </Typography>
    </Box>
  );
};

export default ChatPlaceholder;
