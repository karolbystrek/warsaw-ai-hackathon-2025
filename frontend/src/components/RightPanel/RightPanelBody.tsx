import { Box, CircularProgress, Typography, List, ListItem, ListItemText, Accordion, AccordionSummary, AccordionDetails, Icon } from '@mui/material';
import type { GroupedThreadResponse, Thread } from '../../types/thread';
import { useState } from 'react';

type RightPanelBodyProps = {
  loading: boolean;
  error: string | null;
  groupedThreads: GroupedThreadResponse;
  filterText: string;
  onThreadClick: (thread: Thread) => void;
  onGroupExpand: (groupName: string | null) => void;
};

const RightPanelBody = ({ loading, error, groupedThreads, filterText, onThreadClick, onGroupExpand }: RightPanelBodyProps) => {
  const [expanded, setExpanded] = useState<string | false>(false);

  const handleChange = (panel: string, groupName: string) => (_: React.SyntheticEvent, isExpanded: boolean) => {
    setExpanded(isExpanded ? panel : false);
    onGroupExpand(isExpanded ? groupName : null);
  };

  const renderContent = () => {
    if (loading) {
      return (
        <Box display="flex" justifyContent="center" alignItems="center" height="100%">
          <CircularProgress size={24} sx={{ color: 'rgba(255, 255, 255, 0.3)' }} />
        </Box>
      );
    }

    if (error) {
      return (
        <Box p={2}>
          <Typography color="error" variant="body2">{error}</Typography>
        </Box>
      );
    }

    const groups = Object.entries(groupedThreads);
    
    if (groups.length === 0) {
      return (
        <Box p={2} textAlign="center">
          <Typography variant="body2" sx={{ color: 'rgba(255, 255, 255, 0.5)' }}>
            No items found
          </Typography>
        </Box>
      );
    }

    return (
      <Box className="right-panel-list">
        {groups.map(([groupName, threads]) => {
          // Filter threads within the group based on search text
          const filteredGroupThreads = threads.filter(thread => {
             if (!filterText) return true;
             const searchLower = filterText.toLowerCase();
             return (
               (thread.project_name?.toLowerCase().includes(searchLower) || false) ||
               (thread.client_name?.toLowerCase().includes(searchLower) || false)
             );
          });

          if (filteredGroupThreads.length === 0) return null;

          const panelId = `panel-${groupName}`;

          return (
            <Accordion 
              key={groupName} 
              expanded={expanded === panelId} 
              onChange={handleChange(panelId, groupName)}
              disableGutters
              elevation={0}
              className="right-panel-accordion"
            >
              <AccordionSummary
                expandIcon={<Icon baseClassName="material-symbols-outlined" sx={{ color: 'rgba(255, 255, 255, 0.5)' }}>expand_more</Icon>}
                aria-controls={`${panelId}-content`}
                id={`${panelId}-header`}
                className="right-panel-accordion-summary"
                sx={{
                  '& .MuiAccordionSummary-content': {
                    alignItems: 'center',
                  }
                }}
              >
                <Typography 
                  variant="subtitle2" 
                  sx={{ 
                    fontWeight: 600,
                    color: '#e0e0e0',
                    fontSize: '0.9rem'
                  }}
                >
                  {groupName === 'None' ? 'Uncategorized' : groupName}
                </Typography>
                <Typography 
                  variant="caption" 
                  sx={{ 
                    ml: 1, 
                    color: '#000000',
                    backgroundColor: '#8ab4f8',
                    px: 1,
                    borderRadius: '8px',
                    minWidth: '16px',
                    height: '16px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontWeight: 600,
                    fontSize: '0.6rem'
                  }}
                >
                  {filteredGroupThreads.length}
                </Typography>
              </AccordionSummary>
              <AccordionDetails className="right-panel-accordion-details">
                <List disablePadding>
                  {filteredGroupThreads.map((thread) => (
                    <ListItem 
                      key={thread.thread_id} 
                      className="right-panel-list-item"
                      onClick={() => onThreadClick(thread)}
                    >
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
                </List>
              </AccordionDetails>
            </Accordion>
          );
        })}
      </Box>
    );
  };

  return (
    <Box className="right-panel-body">
      {renderContent()}
    </Box>
  );
};

export default RightPanelBody;
