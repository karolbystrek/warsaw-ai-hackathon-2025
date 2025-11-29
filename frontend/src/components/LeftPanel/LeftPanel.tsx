import { Box, Paper, Typography, IconButton, Icon } from '@mui/material';
import './LeftPanel.css';

type LeftPanelProps = {
  isOpen: boolean;
  width: number;
  onToggle: () => void;
};

const LeftPanel = ({ isOpen, width, onToggle }: LeftPanelProps) => {
  const COLLAPSED_WIDTH = 60;
  const currentWidth = isOpen ? width : COLLAPSED_WIDTH;

  return (
    <Paper
      elevation={0}
      className={`left-panel-container ${!isOpen ? 'collapsed' : ''}`}
      sx={{ 
        width: currentWidth,
        transition: 'width 0.3s ease',
      }}
    >
      <Box className="left-panel-header" sx={{ justifyContent: isOpen ? 'space-between' : 'center', display: 'flex' }}>
        {isOpen && (
          <Typography variant="h6" className="left-panel-title">
            Sources
          </Typography>
        )}
        <IconButton onClick={onToggle} color="inherit">
          <Icon baseClassName="material-symbols-outlined">dock_to_left</Icon>
        </IconButton>
      </Box>
      
      {isOpen && (
        <>
          <Box className="left-panel-content">
            {/* Content will go here */}
          </Box>
        </>
      )}
    </Paper>
  );
};

export default LeftPanel;
