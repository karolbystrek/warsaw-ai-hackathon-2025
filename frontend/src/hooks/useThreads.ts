import { useState, useEffect } from 'react';
import { API_ENDPOINTS } from '../config/api';
import type { GroupedThreadResponse } from '../types/thread';
import { useThreadsContext } from '../context/ThreadsContext';

import { SearchBy } from '../types/thread';

export const useThreads = (searchBy: SearchBy = SearchBy.PROJECTS) => {
  const [groupedThreads, setGroupedThreads] = useState<GroupedThreadResponse>({});
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const { refreshTrigger } = useThreadsContext();

  useEffect(() => {
    const fetchThreads = async () => {
      try {
        setLoading(true);
        const response = await fetch(`${API_ENDPOINTS.THREAD.GET_GROUPED}?search_by=${searchBy}`);
        
        if (!response.ok) {
          throw new Error('Failed to fetch threads');
        }

        const data: GroupedThreadResponse = await response.json();
        console.log(data);
        setGroupedThreads(data);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'An unknown error occurred');
      } finally {
        setLoading(false);
      }
    };

    fetchThreads();
  }, [refreshTrigger, searchBy]);

  return { groupedThreads, loading, error };
};
