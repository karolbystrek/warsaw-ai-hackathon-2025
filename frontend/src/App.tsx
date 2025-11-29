import { useState } from 'react';
import { Box, CssBaseline, ThemeProvider } from '@mui/material';
import LeftPanel from './components/LeftPanel/LeftPanel';
import MainPanel from './components/MainPanel/MainPanel';
import RightPanel from './components/RightPanel/RightPanel';
import { theme } from './theme';

const MIN_PANEL_WIDTH = 200;
const MAX_PANEL_WIDTH = 600;

function App() {
  const [isLeftOpen, setIsLeftOpen] = useState(true);
  const [isRightOpen, setIsRightOpen] = useState(true);
  const [leftPanelWidth, setLeftPanelWidth] = useState(280);
  const [rightPanelWidth, setRightPanelWidth] = useState(360);

  const handleLeftResize = (newWidth: number) => {
    if (newWidth >= MIN_PANEL_WIDTH && newWidth <= MAX_PANEL_WIDTH) {
      setLeftPanelWidth(newWidth);
    }
  };

  const handleRightResize = (newWidth: number) => {
    if (newWidth >= MIN_PANEL_WIDTH && newWidth <= MAX_PANEL_WIDTH) {
      setRightPanelWidth(newWidth);
    }
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Box 
        sx={{ 
          display: 'flex', 
          height: '100vh', 
          width: '100vw', 
          overflow: 'hidden',
          bgcolor: 'background.default',
          p: 2, // Padding around the whole app to float the islands
          gap: 2, // Gap between islands
        }}
      >
        <LeftPanel 
          isOpen={isLeftOpen} 
          width={leftPanelWidth} 
          onToggle={() => setIsLeftOpen(!isLeftOpen)}
          onResize={handleLeftResize}
        />
        
        <MainPanel />
        
        <RightPanel 
          isOpen={isRightOpen} 
          width={rightPanelWidth} 
          onToggle={() => setIsRightOpen(!isRightOpen)}
          onResize={handleRightResize}
        />
      </Box>
    </ThemeProvider>
  );
}

export default App;
