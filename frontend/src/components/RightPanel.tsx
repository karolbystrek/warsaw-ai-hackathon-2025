import React from 'react';
import { Paper } from '@mui/material';
import ChatInterface from './ChatInterface';
import './RightPanel.css';

interface RightPanelProps {
  isOpen: boolean;
  width: number;
}

const RightPanel: React.FC<RightPanelProps> = ({ isOpen, width }) => {
  if (!isOpen) return null;

  return (
    <Paper
      elevation={0}
      className="right-panel-container"
      sx={{ width: width }}
    >
      <ChatInterface />
    </Paper>
  );
};

export default RightPanel;
