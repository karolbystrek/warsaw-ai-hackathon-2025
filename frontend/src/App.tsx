import { Box, CssBaseline, ThemeProvider } from '@mui/material';
import LeftPanel from './components/LeftPanel/LeftPanel';
import MainPanel from './components/MainPanel/MainPanel';
import RightPanel from './components/RightPanel/RightPanel';
import { theme } from './theme';
import { useLayout } from './hooks/useLayout';

function App() {
  const {
    isLeftOpen,
    isRightOpen,
    leftPanelWidth,
    rightPanelWidth,
    handleLeftResize,
    handleRightResize,
    toggleLeftPanel,
    toggleRightPanel
  } = useLayout();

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
          p: 2,
          gap: 2,
        }}
      >
        <LeftPanel 
          isOpen={isLeftOpen} 
          width={leftPanelWidth} 
          onToggle={toggleLeftPanel}
          onResize={handleLeftResize}
        />
        
        <MainPanel />
        
        <RightPanel 
          isOpen={isRightOpen} 
          width={rightPanelWidth} 
          onToggle={toggleRightPanel}
          onResize={handleRightResize}
        />
      </Box>
    </ThemeProvider>
  );
}

export default App;
