import { Box, Typography, Paper, IconButton, Icon, Tooltip } from '@mui/material';
import ChatInterface from '../ChatInterface/ChatInterface';
import { useChat } from '../../hooks/useChat';
import './MainPanel.css';

type MainPanelProps = {
  selectedGroup: { field: string; value: string } | null;
};

const MainPanel = ({ selectedGroup }: MainPanelProps) => {
  const { messages, isLoading, error, sendMessage, resetChat } = useChat();

  const handleExport = () => {
    const exportData = messages.map(msg => ({
      role: msg.role,
      content: msg.content,
      citations: msg.citations?.map(c => ({
        source: c.source_file,
        quote: c.exact_quote,
        explanation: c.explanation
      })),
      threads: msg.threads?.map(t => ({
        emails: t.emails.map(e => ({
          from: e.from_address,
          to: e.to_address,
          cc: e.cc_addresses,
          date: e.date,
          subject: e.topic,
          body: e.content
        }))
      }))
    }));

    const dataStr = JSON.stringify(exportData, null, 2);
    const blob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `conversation_${new Date().toISOString()}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  return (
    <Paper
      elevation={0}
      className="main-panel-container"
    >
      {/* Header / Toolbar */}
      <Box className="main-panel-header">
        <Box className="main-panel-header-left">
          <Typography 
            variant="h5" 
            className="main-panel-title"
            key={selectedGroup ? selectedGroup.value : 'default'}
            sx={{
              fontWeight: 700,
              background: 'linear-gradient(90deg, #4285F4, #9B72CB, #5B5FC7, #4285F4)',
              backgroundSize: '300% 300%',
              backgroundPosition: '0% 50%',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              letterSpacing: '0.5px',
              textShadow: '0px 2px 4px rgba(0,0,0,0.1)',
              animation: 'gradient-shift 3s ease'
            }}
          >
            {selectedGroup ? selectedGroup.value : 'Select a project'}
          </Typography>
        </Box>
        
        <Box>
          <Tooltip title="Reset conversation">
            <IconButton onClick={resetChat} color="inherit" sx={{ mr: 1 }}>
              <Icon baseClassName="material-symbols-outlined">restart_alt</Icon>
            </IconButton>
          </Tooltip>
          <Tooltip title="Export conversation">
            <IconButton onClick={handleExport} color="inherit">
              <Icon baseClassName="material-symbols-outlined">ios_share</Icon>
            </IconButton>
          </Tooltip>
        </Box>
      </Box>

      {/* Content Area */}
      <Box className="main-panel-content main-panel-content-area">
        <ChatInterface 
          messages={messages}
          isLoading={isLoading}
          error={error}
          sendMessage={sendMessage}
        />
      </Box>
    </Paper>
  );
};

export default MainPanel;
