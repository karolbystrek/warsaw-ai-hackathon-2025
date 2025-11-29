import { Box, Typography, Paper } from '@mui/material';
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
      <Box className="main-panel-content">
        <Typography variant="body1" color="text.secondary">
          Select a source to view content
        </Typography>
      </Box>
    </Paper>
  );
};

export default MainPanel;
