import { useState } from 'react';
import { Box, Paper, IconButton, Icon, Button } from '@mui/material';
import AddSourcesModal from '../AddSourcesModal/AddSourcesModal';
import LeftPanelHeader from './LeftPanelHeader';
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
        className={`left-panel-container left-panel-paper ${!isOpen ? 'collapsed' : ''}`}
        sx={{ 
          width: currentWidth,
        }}
      >
        <LeftPanelHeader isOpen={isOpen} onToggle={onToggle} />
        
        {isOpen ? (
          <>
            <Box className="left-panel-button-container">
              <Button
                fullWidth
                variant="outlined"
                startIcon={<Icon baseClassName="material-symbols-outlined">add</Icon>}
                onClick={() => setIsModalOpen(true)}
                className="left-panel-add-button"
              >
                Add sources
              </Button>
            </Box>
            <Box className="left-panel-content">
              {/* Content will go here */}
            </Box>
            <div className="resizer-handle-right" onMouseDown={handleMouseDown} />
          </>
        ) : (
          <Box className="left-panel-collapsed-button-container">
            <IconButton size="small" onClick={() => setIsModalOpen(true)} className="left-panel-collapsed-icon-button">
              <Icon baseClassName="material-symbols-outlined">add_circle</Icon>
            </IconButton>
          </Box>
        )}
      </Paper>
      <AddSourcesModal open={isModalOpen} onClose={() => setIsModalOpen(false)} />
    </>
  );
};

export default LeftPanel;
