import React from 'react';
import { 
  Box, 
  Typography, 
  Chip, 
  Card,
  CardContent
} from '@mui/material';
import EventIcon from '@mui/icons-material/Event';
import AssignmentIcon from '@mui/icons-material/Assignment';
import GavelIcon from '@mui/icons-material/Gavel';
import PersonIcon from '@mui/icons-material/Person';
import DescriptionIcon from '@mui/icons-material/Description';

type ItemRendererProps = {
  item: any; // Actually ThreadGrouped
  category: string;
  onItemClick: (threadId: number) => void;
};

export const ItemRenderer: React.FC<ItemRendererProps> = ({ item, category, onItemClick }) => {
  // item is now { thread_id: number, content: any }
  const { content, thread_id } = item;

  // Helper to ensure we have an array if expected
  const asArray = (val: any) => Array.isArray(val) ? val : [val];

  const handleCardClick = () => {
    onItemClick(thread_id);
  };

  const cardStyle = { 
    mb: 1, 
    bgcolor: 'background.paper', 
    cursor: 'pointer',
    transition: 'background-color 0.2s',
    '&:hover': {
      bgcolor: 'action.hover'
    }
  };

  // 1. Deadlines
  if (category === 'deadlines') {
    // Expected: [{'date': '...', 'description': '...'}]
    const deadlines = asArray(content);
    return (
      <Box sx={{ mb: 1 }}>
        {deadlines.map((deadline: any, i: number) => {
           const dateStr = deadline?.date || deadline;
           const desc = deadline?.description || '';
           const date = new Date(dateStr);
           const isValidDate = !isNaN(date.getTime());

           return (
            <Card key={i} variant="outlined" sx={cardStyle} onClick={handleCardClick}>
              <CardContent sx={{ p: 1.5, '&:last-child': { pb: 1.5 } }}>
                <Box sx={{ display: 'flex', alignItems: 'flex-start', gap: 1.5 }}>
                  <EventIcon color="primary" fontSize="small" sx={{ mt: 0.3 }} />
                  <Box>
                    <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                      {isValidDate ? date.toLocaleDateString(undefined, { weekday: 'short', year: 'numeric', month: 'short', day: 'numeric' }) : String(dateStr)}
                    </Typography>
                    {desc && (
                      <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
                        {desc}
                      </Typography>
                    )}
                  </Box>
                </Box>
              </CardContent>
            </Card>
           );
        })}
      </Box>
    );
  }

  // 2. Tasks
  if (category === 'tasks') {
    // Expected: [{'task': '...', 'owner': '...', 'due': ..., 'status': ...}]
    const tasks = asArray(content);
    return (
      <Box sx={{ mb: 1 }}>
        {tasks.map((task: any, i: number) => (
          <Card key={i} variant="outlined" sx={cardStyle} onClick={handleCardClick}>
            <CardContent sx={{ p: 1.5, '&:last-child': { pb: 1.5 } }}>
              <Box sx={{ display: 'flex', alignItems: 'flex-start', gap: 1.5 }}>
                <AssignmentIcon color="secondary" fontSize="small" sx={{ mt: 0.3 }} />
                <Box>
                  <Typography variant="body2" sx={{ fontWeight: 500, lineHeight: 1.4 }}>
                    {task?.task || String(task)}
                  </Typography>
                  {task?.owner && (
                    <Box sx={{ mt: 1 }}>
                      <Chip 
                        icon={<PersonIcon style={{ fontSize: '1rem' }} />} 
                        label={task.owner} 
                        size="small" 
                        sx={{ 
                          height: 24, 
                          fontSize: '0.75rem',
                          bgcolor: 'rgba(66, 133, 244, 0.1)',
                          color: '#8ab4f8',
                          border: '1px solid rgba(66, 133, 244, 0.2)',
                          '& .MuiChip-icon': { color: '#8ab4f8' }
                        }} 
                      />
                    </Box>
                  )}
                </Box>
              </Box>
            </CardContent>
          </Card>
        ))}
      </Box>
    );
  }

  // 3. Decisions
  if (category === 'decisions') {
    // Expected: [{'decision': '...', 'by': '...', 'date': '...'}]
    const decisions = asArray(content);
    return (
      <Box sx={{ mb: 1 }}>
        {decisions.map((decision: any, i: number) => (
          <Card key={i} variant="outlined" sx={cardStyle} onClick={handleCardClick}>
            <CardContent sx={{ p: 1.5, '&:last-child': { pb: 1.5 } }}>
              <Box sx={{ display: 'flex', alignItems: 'flex-start', gap: 1.5 }}>
                <GavelIcon color="warning" fontSize="small" sx={{ mt: 0.3 }} />
                <Box>
                  <Typography variant="body2" sx={{ lineHeight: 1.4 }}>
                    {decision?.decision || String(decision)}
                  </Typography>
                  {(decision?.by || decision?.date) && (
                    <Box sx={{ display: 'flex', gap: 1, mt: 1, flexWrap: 'wrap' }}>
                      {decision?.by && (
                        <Chip 
                          label={decision.by} 
                          size="small" 
                          variant="outlined" 
                          sx={{ 
                            height: 20, 
                            fontSize: '0.7rem',
                            bgcolor: 'rgba(66, 133, 244, 0.1)',
                            color: '#8ab4f8',
                            borderColor: 'rgba(66, 133, 244, 0.3)'
                          }} 
                        />
                      )}
                      {decision?.date && (
                        <Typography variant="caption" color="text.secondary" sx={{ alignSelf: 'center' }}>
                          {decision.date}
                        </Typography>
                      )}
                    </Box>
                  )}
                </Box>
              </Box>
            </CardContent>
          </Card>
        ))}
      </Box>
    );
  }

  // 5. Requirements
  if (category === 'requirements') {
    // Expected: ['Req 1', 'Req 2']
    const reqs = asArray(content);
    return (
      <Card variant="outlined" sx={cardStyle} onClick={handleCardClick}>
        <CardContent sx={{ p: 1.5, '&:last-child': { pb: 1.5 } }}>
          <Box sx={{ display: 'flex', alignItems: 'flex-start', gap: 1.5 }}>
             <DescriptionIcon color="info" fontSize="small" sx={{ mt: 0.3 }} />
             <Box>
               {reqs.map((req: any, i: number) => (
                 <Box key={i} sx={{ display: 'flex', alignItems: 'flex-start', gap: 1, mb: 0.5 }}>
                   <Typography variant="body2" sx={{ lineHeight: 1.4 }}>
                     • {String(req)}
                   </Typography>
                 </Box>
               ))}
             </Box>
          </Box>
        </CardContent>
      </Card>
    );
  }

  // Default Renderer (e.g. project_name, summary)
  return (
    <Card variant="outlined" sx={cardStyle} onClick={handleCardClick}>
      <CardContent sx={{ p: 1.5, '&:last-child': { pb: 1.5 } }}>
        <Typography variant="body2" sx={{ lineHeight: 1.4, wordBreak: 'break-word' }}>
           {typeof content === 'object' ? JSON.stringify(content, null, 2) : String(content)}
        </Typography>
      </CardContent>
    </Card>
  );
};
