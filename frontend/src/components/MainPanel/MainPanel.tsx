import { Box, Typography, Paper, IconButton, Icon, Tooltip, CircularProgress } from '@mui/material';
import { useState } from 'react';
import ChatInterface from '../ChatInterface/ChatInterface';
import { useChat } from '../../hooks/useChat';
import { API_ENDPOINTS } from '../../config/api';
import './MainPanel.css';

type MainPanelProps = {
  selectedGroup: { field: string; value: string } | null;
};

const MainPanel = ({ selectedGroup }: MainPanelProps) => {
  const { messages, isLoading, error, sendMessage, resetChat } = useChat();
  const [isGeneratingSummary, setIsGeneratingSummary] = useState(false);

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

  const handleProjectSummaryExport = async () => {
    if (!selectedGroup || selectedGroup.field !== 'project_name') {
      alert('Wybierz projekt aby wygenerować podsumowanie');
      return;
    }

    setIsGeneratingSummary(true);

    try {
      const response = await fetch(API_ENDPOINTS.CHAT.PROJECT_SUMMARY, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 
          project_name: selectedGroup.value
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      // Eksportuj dane do JSON
      const exportData = {
        project_name: data.project_name,
        generated_at: new Date().toISOString(),
        threads_analyzed: data.threads_analyzed,
        summary: data.summary,
        next_actions: data.next_actions,
        metadata: data.metadata
      };

      const dataStr = JSON.stringify(exportData, null, 2);
      const blob = new Blob([dataStr], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `project_summary_${selectedGroup.value}_${new Date().toISOString()}.json`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);

    } catch (err) {
      console.error('Error generating project summary:', err);
      alert(`Nie udało się wygenerować podsumowania: ${err instanceof Error ? err.message : 'Nieznany błąd'}`);
    } finally {
      setIsGeneratingSummary(false);
    }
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
          <Tooltip title="Export project summarisation">
            <IconButton 
              onClick={handleProjectSummaryExport} 
              color="inherit"
              disabled={isGeneratingSummary || !selectedGroup || selectedGroup.field !== 'project_name'}
              sx={{ mr: 1 }}
            >
              {isGeneratingSummary ? (
                <CircularProgress size={24} color="inherit" />
              ) : (
                <Icon baseClassName="material-symbols-outlined">summarize</Icon>
              )}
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
