import React from 'react';
import { Box, Paper, Typography, Divider } from '@mui/material';
import './LeftPanel.css';

interface LeftPanelProps {
  isOpen: boolean;
  width: number;
}

const LeftPanel: React.FC<LeftPanelProps> = ({ isOpen, width }) => {
  if (!isOpen) return null;

  return (
    <Paper
      elevation={0}
      className="left-panel-container"
      sx={{ width: width }}
    >
      <Box className="left-panel-header">
        <Typography variant="h6" className="left-panel-title">
          Sources
        </Typography>
      </Box>
      <Divider sx={{ borderColor: 'rgba(255, 255, 255, 0.12)' }} />
      <Box className="left-panel-content">
        {/* Content will go here */}
      </Box>
    </Paper>
  );
};

export default LeftPanel;
