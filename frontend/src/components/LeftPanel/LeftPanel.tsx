import { Box, Paper } from '@mui/material';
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
        
        {isOpen && (
          <>
            <Box className="left-panel-content">
              {/* Content will go here */}
            </Box>
            <div className="resizer-handle-right" onMouseDown={handleMouseDown} />
          </>
        )}
      </Paper>
    </>
  );
};

export default LeftPanel;
