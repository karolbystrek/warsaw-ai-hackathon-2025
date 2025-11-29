import { useState } from 'react';
import { Box, CssBaseline, ThemeProvider } from '@mui/material';
import LeftPanel from './components/LeftPanel/LeftPanel';
import MainPanel from './components/MainPanel/MainPanel';
import RightPanel from './components/RightPanel/RightPanel';
import { theme } from './theme';

function App() {
  const [isLeftOpen, setIsLeftOpen] = useState(true);
  const [isRightOpen, setIsRightOpen] = useState(true);

  const LEFT_PANEL_WIDTH = 280;
  const RIGHT_PANEL_WIDTH = 360;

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
          width={LEFT_PANEL_WIDTH} 
          onToggle={() => setIsLeftOpen(!isLeftOpen)}
        />
        
        <MainPanel />
        
        <RightPanel 
          isOpen={isRightOpen} 
          width={RIGHT_PANEL_WIDTH} 
          onToggle={() => setIsRightOpen(!isRightOpen)}
        />
      </Box>
    </ThemeProvider>
  );
}

export default App;
