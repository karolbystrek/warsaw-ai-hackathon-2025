import { Box, Typography, Paper } from '@mui/material';
import ChatInterface from '../ChatInterface/ChatInterface';
import './MainPanel.css';

const MainPanel = () => {
  return (
    <Paper
      elevation={0}
      className="main-panel-container"
    >
      {/* Header / Toolbar */}
      <Box className="main-panel-header">
        <Box className="main-panel-header-left">
          <Typography variant="h6" className="main-panel-title">
            Untitled notebook
          </Typography>
        </Box>
        
        <Box>
          {/* Right side actions if any */}
        </Box>
      </Box>

      {/* Content Area */}
      <Box className="main-panel-content" sx={{ p: 0, overflow: 'hidden' }}>
        <ChatInterface />
      </Box>
    </Paper>
  );
};

export default MainPanel;
