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
        className={`left-panel-container ${!isOpen ? 'collapsed' : ''}`}
        sx={{ 
          width: currentWidth,
          position: 'relative',
        }}
      >
        <LeftPanelHeader isOpen={isOpen} onToggle={onToggle} />
        
        {isOpen ? (
          <>
            <Box sx={{ p: 2 }}>
              <Button
                fullWidth
                variant="outlined"
                startIcon={<Icon baseClassName="material-symbols-outlined">add</Icon>}
                onClick={() => setIsModalOpen(true)}
                sx={{
                  borderRadius: 28,
                  textTransform: 'none',
                  color: 'inherit',
                  borderColor: 'rgba(255, 255, 255, 0.12)',
                  justifyContent: 'center',
                  py: 1,
                  '&:hover': {
                    borderColor: 'rgba(255, 255, 255, 0.3)',
                    backgroundColor: 'rgba(255, 255, 255, 0.04)'
                  }
                }}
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
          <Box sx={{ mt: 1, display: 'flex', justifyContent: 'center' }}>
            <IconButton size="small" onClick={() => setIsModalOpen(true)} sx={{ color: 'inherit' }}>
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
