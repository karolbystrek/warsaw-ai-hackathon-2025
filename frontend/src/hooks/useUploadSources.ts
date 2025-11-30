import { useMutation } from '@tanstack/react-query';
import { useState, useEffect, useRef, useCallback } from 'react';
import { API_ENDPOINTS } from '../config/api';

type UploadStatus = {
  processed: number;
  total_count: number;
};

type UploadResponse = {
  status: string;
  inserted: number;
  email_ids: number[];
};

export const useUploadSources = () => {
  const [isPolling, setIsPolling] = useState(false);
  const pollInterval = useRef<ReturnType<typeof setInterval> | null>(null);
  const processingIds = useRef<number[]>([]);

  const checkStatus = async () => {
    try {
      let url = API_ENDPOINTS.MAIL.UPLOAD_STATUS;
      if (processingIds.current.length > 0) {
        const params = new URLSearchParams();
        processingIds.current.forEach(id => params.append('ids', id.toString()));
        url += `?${params.toString()}`;
      }

      const response = await fetch(url);
      if (!response.ok) return;
      
      const data: UploadStatus = await response.json();
      
      if (data.total_count > 0) {
        if (data.processed === data.total_count) {
          stopPolling();
        }
      }
    } catch (error) {
      console.error('Error fetching status:', error);
    }
  };

  const startPolling = (ids: number[]) => {
    processingIds.current = ids;
    setIsPolling(true);
    // Initial check
    checkStatus();
    // Start interval
    pollInterval.current = setInterval(checkStatus, 1000);
  };

  const stopPolling = useCallback(() => {
    if (pollInterval.current) {
      clearInterval(pollInterval.current);
      pollInterval.current = null;
    }
    setIsPolling(false);
    processingIds.current = [];
  }, []);

  useEffect(() => {
    return () => {
      stopPolling();
    };
  }, [stopPolling]);

  const mutation = useMutation({
    mutationFn: async (files: File[]) => {
      const formData = new FormData();
      files.forEach((file) => {
        formData.append('files', file);
      });

      const response = await fetch(API_ENDPOINTS.MAIL.UPLOAD, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Network response was not ok');
      }

      return response.json() as Promise<UploadResponse>;
    },
    onSuccess: (data) => {
      if (data.email_ids && data.email_ids.length > 0) {
        startPolling(data.email_ids);
      } else {
        startPolling([]); 
      }
    },
    onError: (error) => {
      console.error('Upload error:', error);
      stopPolling();
    },
  });

  const reset = useCallback(() => {
    stopPolling();
    mutation.reset();
  }, [stopPolling, mutation]);

  return {
    uploadFiles: mutation.mutate,
    isUploading: mutation.isPending || isPolling,
    isError: mutation.isError,
    error: mutation.error,
    isSuccess: mutation.isSuccess && !isPolling,
    reset,
  };
};
