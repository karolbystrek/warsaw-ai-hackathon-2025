import { Paper, Box, IconButton, Icon, Typography } from '@mui/material';
import './RightPanel.css';

type RightPanelProps = {
  isOpen: boolean;
  width: number;
  onToggle: () => void;
  onResize: (newWidth: number) => void;
};

const RightPanel = ({ isOpen, width, onToggle, onResize }: RightPanelProps) => {
  const COLLAPSED_WIDTH = 60;
  const currentWidth = isOpen ? width : COLLAPSED_WIDTH;

  const handleMouseDown = (e: React.MouseEvent) => {
    e.preventDefault();
    document.addEventListener('mousemove', handleMouseMove);
    document.addEventListener('mouseup', handleMouseUp);
  };

  const handleMouseMove = (e: MouseEvent) => {
    // Calculate width from the right side of the screen
    const newWidth = window.innerWidth - e.clientX;
    onResize(newWidth);
  };

  const handleMouseUp = () => {
    document.removeEventListener('mousemove', handleMouseMove);
    document.removeEventListener('mouseup', handleMouseUp);
  };

  return (
    <Paper
      elevation={0}
      className={`right-panel-container ${!isOpen ? 'collapsed' : ''}`}
      sx={{ 
        width: currentWidth,
        position: 'relative',
      }}
    >
      {isOpen && <div className="resizer-handle-left" onMouseDown={handleMouseDown} />}
      
      {isOpen ? (
        <Box sx={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
          <Box className="right-panel-header" sx={{ justifyContent: 'space-between' }}>
            <Typography variant="h6">Studio</Typography>
            <IconButton onClick={onToggle} color="inherit">
              <Icon baseClassName="material-symbols-outlined">dock_to_right</Icon>
            </IconButton>
          </Box>
          <Box sx={{ flex: 1 }}>
            {/* Empty content as requested */}
          </Box>
        </Box>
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
