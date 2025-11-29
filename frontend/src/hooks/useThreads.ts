import { useState, useEffect } from 'react';
import { API_ENDPOINTS } from '../config/api';
import type { GroupedThreadResponse } from '../types/thread';

export const useThreads = (groupBy: string = 'project_name') => {
  const [groupedThreads, setGroupedThreads] = useState<GroupedThreadResponse>({});
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchThreads = async () => {
      try {
        setLoading(true);
        const response = await fetch(API_ENDPOINTS.THREAD.GET_GROUPED(groupBy));
        
        if (!response.ok) {
          throw new Error('Failed to fetch threads');
        }

        const data: GroupedThreadResponse = await response.json();
        setGroupedThreads(data);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'An unknown error occurred');
      } finally {
        setLoading(false);
      }
    };

    fetchThreads();
  }, [groupBy]);

  return { groupedThreads, loading, error };
};
