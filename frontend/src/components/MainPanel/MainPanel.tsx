import { Box, Typography, Paper, IconButton, Icon, Tooltip } from '@mui/material';
import ChatInterface from '../ChatInterface/ChatInterface';
import { useChat } from '../../hooks/useChat';
import './MainPanel.css';

const MainPanel = () => {
  const { messages, isLoading, error, sendMessage } = useChat();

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
          <Typography variant="h6" className="main-panel-title">
            Mail2Knowledge
          </Typography>
        </Box>
        
        <Box>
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
