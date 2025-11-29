import { Box, CircularProgress, Typography, List, ListItem, ListItemText } from '@mui/material';
import type { GroupedThreadResponse } from '../../types/thread';

type RightPanelBodyProps = {
  loading: boolean;
  error: string | null;
  groupedThreads: GroupedThreadResponse;
  filterText: string;
};

const RightPanelBody = ({ loading, error, groupedThreads, filterText }: RightPanelBodyProps) => {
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
      <List className="right-panel-list">
        {groups.map(([groupName, threads]) => {
          // Filter threads within the group based on search text
          const filteredGroupThreads = threads.filter(thread => {
             const searchLower = filterText.toLowerCase();
             return (
               (thread.project_name?.toLowerCase().includes(searchLower) || false) ||
               (thread.client_name?.toLowerCase().includes(searchLower) || false) ||
               (thread.summary?.toLowerCase().includes(searchLower) || false)
             );
          });

          if (filteredGroupThreads.length === 0) return null;

          return (
            <Box key={groupName}>
              <Typography 
                variant="overline" 
                sx={{ 
                  px: 3, 
                  py: 1, 
                  display: 'block', 
                  color: 'rgba(255, 255, 255, 0.4)',
                  fontWeight: 600,
                  letterSpacing: '0.1em'
                }}
              >
                {groupName === 'None' ? 'Uncategorized' : groupName}
              </Typography>
              {filteredGroupThreads.map((thread) => (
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
            </Box>
          );
        })}
      </List>
    );
  };

  return (
    <Box className="right-panel-body">
      {renderContent()}
    </Box>
  );
};

export default RightPanelBody;
