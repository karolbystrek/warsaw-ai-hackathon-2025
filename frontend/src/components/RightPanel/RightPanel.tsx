import { Paper, Box, IconButton, Icon, Select, MenuItem, TextField, InputAdornment } from '@mui/material';
import { useState } from 'react';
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
  const [selectedView, setSelectedView] = useState('Projects');
  const [filterText, setFilterText] = useState('');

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
      className={`right-panel-container right-panel-paper ${!isOpen ? 'collapsed' : ''}`}
      sx={{ 
        width: currentWidth,
      }}
    >
      {isOpen && <div className="resizer-handle-left" onMouseDown={handleMouseDown} />}
      
      {isOpen ? (
        <Box className="right-panel-content-container">
          <Box className="right-panel-header right-panel-header-container">
            <Select
              value={selectedView}
              onChange={(e) => setSelectedView(e.target.value)}
              variant="standard"
              disableUnderline
              className="right-panel-select"
              sx={{ 
                fontSize: '1.25rem', 
                fontWeight: 500,
                '& .MuiSelect-select': { padding: 0 }
              }}
            >
              <MenuItem value="Projects">Projects</MenuItem>
              <MenuItem value="Clients">Clients</MenuItem>
              <MenuItem value="Category">Category</MenuItem>
            </Select>
            <IconButton onClick={onToggle} color="inherit">
              <Icon baseClassName="material-symbols-outlined">dock_to_right</Icon>
            </IconButton>
          </Box>
          
          <Box className="right-panel-body">
            {/* Empty content as requested */}
          </Box>

          <Box className="right-panel-filter-container">
            <Paper
              component="form"
              className="right-panel-filter-paper"
              elevation={0}
              onSubmit={(e) => e.preventDefault()}
            >
              <TextField
                fullWidth
                placeholder="Filter items..."
                variant="standard"
                value={filterText}
                onChange={(e) => setFilterText(e.target.value)}
                InputProps={{
                  disableUnderline: true,
                  startAdornment: (
                    <InputAdornment position="start">
                      <Icon baseClassName="material-symbols-outlined" sx={{ color: 'text.secondary' }}>search</Icon>
                    </InputAdornment>
                  ),
                  className: "right-panel-filter-input"
                }}
              />
            </Paper>
          </Box>
        </Box>
      ) : (
        <Box className="right-panel-collapsed-container">
          <IconButton onClick={onToggle} color="inherit">
            <Icon baseClassName="material-symbols-outlined">dock_to_right</Icon>
          </IconButton>
        </Box>
      )}
    </Paper>
  );
};

export default RightPanel;
