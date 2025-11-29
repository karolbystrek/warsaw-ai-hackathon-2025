import { Paper, Box, IconButton, Icon } from '@mui/material';
import ChatInterface from './ChatInterface';
import './RightPanel.css';

type RightPanelProps = {
  isOpen: boolean;
  width: number;
  onToggle: () => void;
};

const RightPanel = ({ isOpen, width, onToggle }: RightPanelProps) => {
  const COLLAPSED_WIDTH = 60;
  const currentWidth = isOpen ? width : COLLAPSED_WIDTH;

  return (
    <Paper
      elevation={0}
      className={`right-panel-container ${!isOpen ? 'collapsed' : ''}`}
      sx={{ 
        width: currentWidth,
        transition: 'width 0.3s ease',
      }}
    >
      {isOpen ? (
        <ChatInterface onToggle={onToggle} />
      ) : (
        <Box sx={{ display: 'flex', justifyContent: 'center', p: 2 }}>
          <IconButton onClick={onToggle} color="inherit">
            <Icon baseClassName="material-symbols-outlined">dock_to_right</Icon>
          </IconButton>
        </Box>
      )}
    </Paper>
  );
};

export default RightPanel;
