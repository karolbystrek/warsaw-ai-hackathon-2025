import React, { createContext, useContext, useState, useCallback } from 'react';

type ThreadsContextType = {
  refreshTrigger: number;
  triggerRefresh: () => void;
};

const ThreadsContext = createContext<ThreadsContextType | undefined>(undefined);

export const ThreadsProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  const triggerRefresh = useCallback(() => {
    setRefreshTrigger(prev => prev + 1);
  }, []);

  return (
    <ThreadsContext.Provider value={{ refreshTrigger, triggerRefresh }}>
      {children}
    </ThreadsContext.Provider>
  );
};

export const useThreadsContext = () => {
  const context = useContext(ThreadsContext);
  if (context === undefined) {
    throw new Error('useThreadsContext must be used within a ThreadsProvider');
  }
  return context;
};
