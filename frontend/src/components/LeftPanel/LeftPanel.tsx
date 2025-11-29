import { useState } from 'react';
import { Box, Paper, Typography, IconButton, Icon } from '@mui/material';
import AddSourcesModal from '../AddSourcesModal/AddSourcesModal';
import './LeftPanel.css';

type LeftPanelProps = {
  isOpen: boolean;
  width: number;
  onToggle: () => void;
  onResize: (newWidth: number) => void;
};

const LeftPanel = ({ isOpen, width, onToggle, onResize }: LeftPanelProps) => {
  const COLLAPSED_WIDTH = 60;
  const currentWidth = isOpen ? width : COLLAPSED_WIDTH;

  const [isModalOpen, setIsModalOpen] = useState(false);

  const handleMouseDown = (e: React.MouseEvent) => {
    e.preventDefault();
    document.addEventListener('mousemove', handleMouseMove);
    document.addEventListener('mouseup', handleMouseUp);
  };

  const handleMouseMove = (e: MouseEvent) => {
    onResize(e.clientX);
  };

  const handleMouseUp = () => {
    document.removeEventListener('mousemove', handleMouseMove);
    document.removeEventListener('mouseup', handleMouseUp);
  };

  return (
    <>
      <Paper
        elevation={0}
        className={`left-panel-container ${!isOpen ? 'collapsed' : ''}`}
        sx={{ 
          width: currentWidth,
          position: 'relative',
        }}
      >
        <Box className="left-panel-header" sx={{ justifyContent: isOpen ? 'space-between' : 'center', display: 'flex', alignItems: 'center' }}>
          {isOpen && (
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <Typography variant="h6" className="left-panel-title">
                Sources
              </Typography>
              <IconButton size="small" onClick={() => setIsModalOpen(true)} sx={{ color: 'inherit' }}>
                <Icon baseClassName="material-symbols-outlined">add_circle</Icon>
              </IconButton>
            </Box>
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
            <div className="resizer-handle-right" onMouseDown={handleMouseDown} />
          </>
        )}
      </Paper>
      <AddSourcesModal open={isModalOpen} onClose={() => setIsModalOpen(false)} />
    </>
  );
};

export default LeftPanel;
