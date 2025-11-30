import { 
  Box, 
  Paper, 
  Typography, 
  CircularProgress, 
  FormControl, 
  Select, 
  MenuItem, 
  InputLabel,
  type SelectChangeEvent
} from '@mui/material';
import LeftPanelHeader from './LeftPanelHeader';
import './LeftPanel.css';
import { useCategories } from '../../hooks/useCategories';
import { ItemRenderer } from './ItemRenderers';

type LeftPanelProps = {
  isOpen: boolean;
  width: number;
  onToggle: () => void;
  onResize: (newWidth: number) => void;
  selectedGroup: { field: string; value: string } | null;
};

const LeftPanel = ({ isOpen, width, onToggle, onResize, selectedGroup }: LeftPanelProps) => {
  const COLLAPSED_WIDTH = 60;
  const currentWidth = isOpen ? width : COLLAPSED_WIDTH;
  
  const { 
    categories, 
    selectedCategory, 
    setSelectedCategory, 
    items, 
    loading,
    error 
  } = useCategories(selectedGroup);

  const handleMouseDown = (e: React.MouseEvent) => {
    e.preventDefault();
    document.addEventListener('mousemove', handleMouseMove);
    document.addEventListener('mouseup', handleMouseUp);
  };

  const handleMouseMove = (e: MouseEvent) => {
    onResize(e.clientX);
  };

  const handleMouseUp = () => {
    document.removeEventListener('mousemove', handleMouseMove);
    document.removeEventListener('mouseup', handleMouseUp);
  };

  const handleCategoryChange = (event: SelectChangeEvent) => {
    setSelectedCategory(event.target.value as string);
  };

  return (
    <>
      <Paper
        elevation={0}
        className={`left-panel-container left-panel-paper ${!isOpen ? 'collapsed' : ''}`}
        sx={{ 
          width: currentWidth,
        }}
      >
        <LeftPanelHeader isOpen={isOpen} onToggle={onToggle} />
        
        {isOpen && (
          <>
            <Box sx={{ px: 2, py: 2 }}>
              <FormControl fullWidth size="small">
                <InputLabel id="category-select-label">Category</InputLabel>
                <Select
                  labelId="category-select-label"
                  id="category-select"
                  value={selectedCategory || ''}
                  label="Category"
                  onChange={handleCategoryChange}
                  sx={{ borderRadius: 2, textTransform: 'capitalize' }}
                >
                  {categories.map((category) => (
                    <MenuItem key={category} value={category} sx={{ textTransform: 'capitalize' }}>
                      {category.replace('_', ' ')}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>
            </Box>
            
            <Box className="left-panel-content" sx={{ flex: 1, overflowY: 'auto', px: 2, pb: 2 }}>
              {loading && (
                <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
                  <CircularProgress size={24} />
                </Box>
              )}

              {error && (
                <Typography color="error" variant="body2" sx={{ p: 2 }}>
                  {error}
                </Typography>
              )}

              {!loading && !error && selectedCategory && items.length === 0 && (
                <Typography variant="body2" color="text.secondary" sx={{ p: 2, textAlign: 'center' }}>
                  No items found.
                </Typography>
              )}

              {!loading && !error && selectedCategory && items.length > 0 && (
                <Box>
                  {items.map((item, index) => (
                    <ItemRenderer key={index} item={item} category={selectedCategory} />
                  ))}
                </Box>
              )}
            </Box>
            <div className="resizer-handle-right" onMouseDown={handleMouseDown} />
          </>
        )}
      </Paper>
    </>
  );
};

export default LeftPanel;
