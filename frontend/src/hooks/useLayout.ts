import { useState, useEffect, useCallback } from 'react';

const MIN_PANEL_WIDTH = 200;
const MAX_PANEL_WIDTH = 600;
const COLLAPSED_WIDTH = 60;
const MIN_MAIN_PANEL_WIDTH = 400; // Minimum width for the chat interface
const LAYOUT_PADDING = 32; // p: 2 (16px) * 2
const LAYOUT_GAP = 32; // gap: 2 (16px) * 2
const TOTAL_LAYOUT_OVERHEAD = LAYOUT_PADDING + LAYOUT_GAP;

export const useLayout = () => {
  const [isLeftOpen, setIsLeftOpen] = useState(true);
  const [isRightOpen, setIsRightOpen] = useState(true);
  const [leftPanelWidth, setLeftPanelWidth] = useState(280);
  const [rightPanelWidth, setRightPanelWidth] = useState(360);

  // Calculate the current width taken by the OTHER panel
  const getOtherPanelWidth = (isOtherOpen: boolean, otherWidth: number) => {
    return isOtherOpen ? otherWidth : COLLAPSED_WIDTH;
  };

  const handleLeftResize = (newWidth: number) => {
    const rightWidth = getOtherPanelWidth(isRightOpen, rightPanelWidth);
    const availableWidth = window.innerWidth - TOTAL_LAYOUT_OVERHEAD;
    const maxAllowedWidth = availableWidth - rightWidth - MIN_MAIN_PANEL_WIDTH;

    // Clamp newWidth between MIN and MAX, and also ensure it doesn't squeeze MainPanel
    const clampedWidth = Math.min(Math.max(newWidth, MIN_PANEL_WIDTH), MAX_PANEL_WIDTH);
    
    if (clampedWidth <= maxAllowedWidth) {
      setLeftPanelWidth(clampedWidth);
    }
  };

  const handleRightResize = (newWidth: number) => {
    const leftWidth = getOtherPanelWidth(isLeftOpen, leftPanelWidth);
    const availableWidth = window.innerWidth - TOTAL_LAYOUT_OVERHEAD;
    const maxAllowedWidth = availableWidth - leftWidth - MIN_MAIN_PANEL_WIDTH;

    const clampedWidth = Math.min(Math.max(newWidth, MIN_PANEL_WIDTH), MAX_PANEL_WIDTH);

    if (clampedWidth <= maxAllowedWidth) {
      setRightPanelWidth(clampedWidth);
    }
  };

  // Handle window resize to ensure panels don't overlap/squeeze MainPanel
  const handleWindowResize = useCallback(() => {
    const availableWidth = window.innerWidth - TOTAL_LAYOUT_OVERHEAD;
    const currentLeftWidth = isLeftOpen ? leftPanelWidth : COLLAPSED_WIDTH;
    const currentRightWidth = isRightOpen ? rightPanelWidth : COLLAPSED_WIDTH;
    
    const totalUsedWidth = currentLeftWidth + currentRightWidth;
    const remainingForMain = availableWidth - totalUsedWidth;

    if (remainingForMain < MIN_MAIN_PANEL_WIDTH) {
      // We need to shrink panels. Strategy: Shrink the larger one first, or proportionally?
      // Simple strategy: Shrink right panel first, then left.
      
      let widthToRecover = MIN_MAIN_PANEL_WIDTH - remainingForMain;
      
      if (isRightOpen) {
        const newRightWidth = Math.max(MIN_PANEL_WIDTH, rightPanelWidth - widthToRecover);
        const recoveredFromRight = rightPanelWidth - newRightWidth;
        setRightPanelWidth(newRightWidth);
        widthToRecover -= recoveredFromRight;
      }

      if (widthToRecover > 0 && isLeftOpen) {
        const newLeftWidth = Math.max(MIN_PANEL_WIDTH, leftPanelWidth - widthToRecover);
        setLeftPanelWidth(newLeftWidth);
      }
    }
  }, [isLeftOpen, isRightOpen, leftPanelWidth, rightPanelWidth]);

  useEffect(() => {
    window.addEventListener('resize', handleWindowResize);
    return () => window.removeEventListener('resize', handleWindowResize);
  }, [handleWindowResize]);

  // Trigger resize check when panels toggle
  useEffect(() => {
    handleWindowResize();
  }, [isLeftOpen, isRightOpen]);

  const toggleLeftPanel = () => setIsLeftOpen(prev => !prev);
  const toggleRightPanel = () => setIsRightOpen(prev => !prev);

  return {
    isLeftOpen,
    isRightOpen,
    leftPanelWidth,
    rightPanelWidth,
    handleLeftResize,
    handleRightResize,
    toggleLeftPanel,
    toggleRightPanel
  };
};
