import React from 'react';
import { Box, Typography, IconButton, Paper } from '@mui/material';
import MenuIcon from '@mui/icons-material/Menu';
import ChatBubbleOutlineIcon from '@mui/icons-material/ChatBubbleOutline';
import './MainPanel.css';

interface MainPanelProps {
  isLeftOpen: boolean;
  isRightOpen: boolean;
  onToggleLeft: () => void;
  onToggleRight: () => void;
}

const MainPanel: React.FC<MainPanelProps> = ({ isLeftOpen, isRightOpen, onToggleLeft, onToggleRight }) => {
  return (
    <Paper
      elevation={0}
      className="main-panel-container"
    >
      {/* Header / Toolbar */}
      <Box className="main-panel-header">
        <Box className="main-panel-header-left">
          {!isLeftOpen && (
            <IconButton onClick={onToggleLeft} size="small">
              <MenuIcon />
            </IconButton>
          )}
          <Typography variant="h6" className="main-panel-title">
            Untitled notebook
          </Typography>
        </Box>
        
        <Box>
          {!isRightOpen && (
            <IconButton onClick={onToggleRight} color="inherit">
              <ChatBubbleOutlineIcon />
            </IconButton>
          )}
        </Box>
      </Box>

      {/* Content Area */}
      <Box className="main-panel-content">
        <Typography variant="body1" color="text.secondary">
          Select a source to view content
        </Typography>
      </Box>
    </Paper>
  );
};

export default MainPanel;
