import { Box, Paper, Chip, Stack } from '@mui/material';
import LeftPanelHeader from './LeftPanelHeader';
import './LeftPanel.css';
import { useState } from 'react';

type LeftPanelProps = {
  isOpen: boolean;
  width: number;
  onToggle: () => void;
  onResize: (newWidth: number) => void;
};

const LeftPanel = ({ isOpen, width, onToggle, onResize }: LeftPanelProps) => {
  const COLLAPSED_WIDTH = 60;
  const currentWidth = isOpen ? width : COLLAPSED_WIDTH;
  const [selectedChip, setSelectedChip] = useState<string | null>(null);

  const chips = ['decisions', 'clients_requirements', 'tasks', 'deadlines'];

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

  const handleChipClick = (chip: string) => {
    setSelectedChip(prev => prev === chip ? null : chip);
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
            <Box sx={{ px: 2, py: 1 }}>
              <Stack direction="row" spacing={1} sx={{ flexWrap: 'wrap', gap: 1 }}>
                {chips.map((chip) => (
                  <Chip
                    key={chip}
                    label={chip.replace('_', ' ')}
                    onClick={() => handleChipClick(chip)}
                    variant={selectedChip === chip ? "filled" : "outlined"}
                    color={selectedChip === chip ? "primary" : "default"}
                    sx={{ 
                      textTransform: 'capitalize',
                      '&:hover': {
                        backgroundColor: selectedChip === chip ? 'primary.dark' : 'rgba(0, 0, 0, 0.04)'
                      }
                    }}
                  />
                ))}
              </Stack>
            </Box>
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
