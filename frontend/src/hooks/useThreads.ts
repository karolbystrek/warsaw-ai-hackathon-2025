import { useState, useEffect } from 'react';
import { API_ENDPOINTS } from '../config/api';
import type { Thread, LimitedResponse } from '../types/thread';

export const useThreads = () => {
  const [threads, setThreads] = useState<Thread[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchThreads = async () => {
      try {
        setLoading(true);
        const response = await fetch(API_ENDPOINTS.THREAD.GET_ALL);
        
        if (!response.ok) {
          throw new Error('Failed to fetch threads');
        }

        const data: LimitedResponse<Thread> = await response.json();
        setThreads(data.content);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'An unknown error occurred');
      } finally {
        setLoading(false);
      }
    };

    fetchThreads();
  }, []);

  return { threads, loading, error };
};
