import { Box, Typography, IconButton, Icon } from '@mui/material';

type LeftPanelHeaderProps = {
  isOpen: boolean;
  onToggle: () => void;
};

const LeftPanelHeader = ({ isOpen, onToggle }: LeftPanelHeaderProps) => {
  return (
    <Box className={`left-panel-header ${isOpen ? 'expanded' : 'collapsed'}`}>
      {isOpen && (
        <Typography variant="h6" className="left-panel-title">
          Execution & Delivery
        </Typography>
      )}
      <IconButton onClick={onToggle} color="inherit">
        <Icon baseClassName="material-symbols-outlined">dock_to_left</Icon>
      </IconButton>
    </Box>
  );
};

export default LeftPanelHeader;
