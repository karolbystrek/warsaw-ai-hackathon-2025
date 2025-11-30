import { Paper, Box, IconButton, Icon } from '@mui/material';
import { useState } from 'react';
import { useThreads } from '../../hooks/useThreads';
import { SearchBy, type Thread } from '../../types/thread';
import RightPanelHeader from './RightPanelHeader';
import RightPanelBody from './RightPanelBody';
import RightPanelFilter from './RightPanelFilter';
import ThreadModal from '../ChatInterface/ThreadModal';
import './RightPanel.css';

type RightPanelProps = {
  isOpen: boolean;
  width: number;
  onToggle: () => void;
  onResize: (newWidth: number) => void;
  onGroupSelect: (field: string | null, value: string | null) => void;
};

const RightPanel = ({ isOpen, width, onToggle, onResize, onGroupSelect }: RightPanelProps) => {
  const COLLAPSED_WIDTH = 60;
  const currentWidth = isOpen ? width : COLLAPSED_WIDTH;
  const [selectedView, setSelectedView] = useState('Projects');
  const [filterText, setFilterText] = useState('');
  const [selectedThread, setSelectedThread] = useState<Thread | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  const getSearchBy = (view: string): SearchBy => {
    switch (view) {
      case 'Projects': return SearchBy.PROJECTS;
      case 'Clients': return SearchBy.CLIENTS;
      case 'Category': return SearchBy.CATEGORY;
      default: return SearchBy.PROJECTS;
    }
  };

  const { groupedThreads, loading, error } = useThreads(getSearchBy(selectedView));

  const handleThreadClick = (thread: Thread) => {
    setSelectedThread(thread);
    setIsModalOpen(true);
  };

  const handleGroupExpand = (groupName: string | null) => {
    if (groupName) {
      onGroupSelect(getSearchBy(selectedView), groupName);
    } else {
      onGroupSelect(null, null);
    }
  };

  const handleCloseModal = () => {
    setIsModalOpen(false);
    setSelectedThread(null);
  };

  const handleMouseDown = (e: React.MouseEvent) => {
    e.preventDefault();
    document.addEventListener('mousemove', handleMouseMove);
    document.addEventListener('mouseup', handleMouseUp);
  };

  const handleMouseMove = (e: MouseEvent) => {
    const newWidth = window.innerWidth - e.clientX;
    onResize(newWidth);
  };

  const handleMouseUp = () => {
    document.removeEventListener('mousemove', handleMouseMove);
    document.removeEventListener('mouseup', handleMouseUp);
  };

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
          <RightPanelHeader 
            selectedView={selectedView} 
            onViewChange={setSelectedView} 
            onToggle={onToggle} 
          />
          
          <RightPanelBody 
            loading={loading} 
            error={error} 
            groupedThreads={groupedThreads} 
            filterText={filterText} 
            onThreadClick={handleThreadClick}
            onGroupExpand={handleGroupExpand}
          />

          <RightPanelFilter 
            filterText={filterText} 
            onFilterChange={setFilterText} 
          />
        </Box>
      ) : (
        <Box className="right-panel-collapsed-container">
          <IconButton onClick={onToggle} color="inherit">
            <Icon baseClassName="material-symbols-outlined">dock_to_right</Icon>
          </IconButton>
        </Box>
      )}

      <ThreadModal 
        open={isModalOpen} 
        onClose={handleCloseModal} 
        thread={selectedThread} 
      />
    </Paper>
  );
};

export default RightPanel;
