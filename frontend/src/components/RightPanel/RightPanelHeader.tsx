import { Box, IconButton, Icon, Select, MenuItem } from '@mui/material';

type RightPanelHeaderProps = {
  selectedView: string;
  onViewChange: (view: string) => void;
  onToggle: () => void;
};

const RightPanelHeader = ({ selectedView, onViewChange, onToggle }: RightPanelHeaderProps) => {
  return (
    <Box className="right-panel-header right-panel-header-container">
      <Select
        value={selectedView}
        onChange={(e) => onViewChange(e.target.value)}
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
  );
};

export default RightPanelHeader;
