import { Paper, TextField, InputAdornment, Icon, Box } from '@mui/material';

type RightPanelFilterProps = {
  filterText: string;
  onFilterChange: (text: string) => void;
};

const RightPanelFilter = ({ filterText, onFilterChange }: RightPanelFilterProps) => {
  return (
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
          onChange={(e) => onFilterChange(e.target.value)}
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
  );
};

export default RightPanelFilter;
