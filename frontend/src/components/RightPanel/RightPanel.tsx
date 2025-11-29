import { Paper, Box, IconButton, Icon, Select, MenuItem, TextField, InputAdornment, List, ListItem, ListItemText, Typography, CircularProgress } from '@mui/material';
import { useState } from 'react';
import { useThreads } from '../../hooks/useThreads';
import './RightPanel.css';

type RightPanelProps = {
  isOpen: boolean;
  width: number;
  onToggle: () => void;
  onResize: (newWidth: number) => void;
};

const RightPanel = ({ isOpen, width, onToggle, onResize }: RightPanelProps) => {
  const COLLAPSED_WIDTH = 60;
  const currentWidth = isOpen ? width : COLLAPSED_WIDTH;
  const [selectedView, setSelectedView] = useState('Projects');
  const [filterText, setFilterText] = useState('');
  const { threads, loading, error } = useThreads();

  const handleMouseDown = (e: React.MouseEvent) => {
    e.preventDefault();
    document.addEventListener('mousemove', handleMouseMove);
    document.addEventListener('mouseup', handleMouseUp);
  };

  const handleMouseMove = (e: MouseEvent) => {
    // Calculate width from the right side of the screen
    const newWidth = window.innerWidth - e.clientX;
    onResize(newWidth);
  };

  const handleMouseUp = () => {
    document.removeEventListener('mousemove', handleMouseMove);
    document.removeEventListener('mouseup', handleMouseUp);
  };

  const filteredThreads = threads.filter(thread => {
    const searchLower = filterText.toLowerCase();
    return (
      (thread.project_name?.toLowerCase().includes(searchLower) || false) ||
      (thread.client_name?.toLowerCase().includes(searchLower) || false) ||
      (thread.summary?.toLowerCase().includes(searchLower) || false)
    );
  });

  return (
    <Paper
      elevation={0}
      className={`right-panel-container right-panel-paper ${!isOpen ? 'collapsed' : ''}`}
      sx={{ 
        width: currentWidth,
      }}
    >
      {isOpen && <div className="resizer-handle-left" onMouseDown={handleMouseDown} />}
      
      {isOpen ? (
        <Box className="right-panel-content-container">
          <Box className="right-panel-header right-panel-header-container">
            <Select
              value={selectedView}
              onChange={(e) => setSelectedView(e.target.value)}
              variant="standard"
              disableUnderline
              className="right-panel-select"
              MenuProps={{
                PaperProps: {
                  sx: {
                    borderRadius: '12px',
                    marginTop: '8px',
                    backgroundColor: '#1e1e1e',
                    color: '#e0e0e0',
                    backgroundImage: 'none',
                    '& .MuiList-root': {
                      padding: 0,
                    },
                    '& .MuiMenuItem-root': {
                      padding: '10px 16px',
                      fontSize: '0.95rem',
                      '&:hover': {
                        backgroundColor: 'rgba(255, 255, 255, 0.08)',
                      },
                      '&.Mui-selected': {
                        backgroundColor: 'rgba(138, 180, 248, 0.12)',
                        color: '#8ab4f8',
                        '&:hover': {
                          backgroundColor: 'rgba(138, 180, 248, 0.20)',
                        },
                      },
                    },
                  },
                },
              }}
              sx={{ 
                fontSize: '1.25rem', 
                fontWeight: 500,
                color: '#e0e0e0',
                '& .MuiSelect-select': { 
                  padding: 0,
                  display: 'flex',
                  alignItems: 'center',
                },
                '& .MuiSvgIcon-root': {
                  color: '#e0e0e0',
                }
              }}
            >
              <MenuItem value="Projects">Projects</MenuItem>
              <MenuItem value="Clients">Clients</MenuItem>
              <MenuItem value="Category">Category</MenuItem>
              <MenuItem value="Summary">Summary</MenuItem>
            </Select>
            <IconButton onClick={onToggle} color="inherit">
              <Icon baseClassName="material-symbols-outlined">dock_to_right</Icon>
            </IconButton>
          </Box>
          
          <Box className="right-panel-body">
            {loading ? (
              <Box display="flex" justifyContent="center" alignItems="center" height="100%">
                <CircularProgress size={24} sx={{ color: 'rgba(255, 255, 255, 0.3)' }} />
              </Box>
            ) : error ? (
              <Box p={2}>
                <Typography color="error" variant="body2">{error}</Typography>
              </Box>
            ) : (
              <List className="right-panel-list">
                {filteredThreads.map((thread) => (
                  <ListItem key={thread.thread_id} className="right-panel-list-item">
                    <ListItemText
                      primary={
                        <Typography variant="subtitle2" className="thread-title">
                          {thread.project_name || 'Untitled Project'}
                        </Typography>
                      }
                      secondary={
                        <Typography variant="body2" className="thread-summary">
                          {thread.summary || 'No summary available'}
                        </Typography>
                      }
                    />
                  </ListItem>
                ))}
                {filteredThreads.length === 0 && (
                  <Box p={2} textAlign="center">
                    <Typography variant="body2" sx={{ color: 'rgba(255, 255, 255, 0.5)' }}>
                      No items found
                    </Typography>
                  </Box>
                )}
              </List>
            )}
          </Box>

          <Box className="right-panel-filter-container">
            <Paper
              component="form"
              className="right-panel-filter-paper"
              elevation={0}
              onSubmit={(e) => e.preventDefault()}
            >
              <TextField
                fullWidth
                placeholder="Filter items..."
                variant="standard"
                value={filterText}
                onChange={(e) => setFilterText(e.target.value)}
                InputProps={{
                  disableUnderline: true,
                  startAdornment: (
                    <InputAdornment position="start">
                      <Icon baseClassName="material-symbols-outlined" sx={{ color: 'text.secondary' }}>search</Icon>
                    </InputAdornment>
                  ),
                  className: "right-panel-filter-input"
                }}
              />
            </Paper>
          </Box>
        </Box>
      ) : (
        <Box className="right-panel-collapsed-container">
          <IconButton onClick={onToggle} color="inherit">
            <Icon baseClassName="material-symbols-outlined">dock_to_right</Icon>
          </IconButton>
        </Box>
      )}
    </Paper>
  );
};

export default RightPanel;
