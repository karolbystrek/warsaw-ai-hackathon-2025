import { Box, CssBaseline, ThemeProvider } from '@mui/material';
import LeftPanel from './components/LeftPanel/LeftPanel';
import MainPanel from './components/MainPanel/MainPanel';
import RightPanel from './components/RightPanel/RightPanel';
import { theme } from './theme';
import { useLayout } from './hooks/useLayout';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ThreadsProvider } from './context/ThreadsContext';
import './App.css';

const queryClient = new QueryClient();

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
    <QueryClientProvider client={queryClient}>
      <ThreadsProvider>
        <ThemeProvider theme={theme}>
          <CssBaseline />
          <Box className="app">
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
      </ThreadsProvider>
    </QueryClientProvider>
  );
}

export default App;
