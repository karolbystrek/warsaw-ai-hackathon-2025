import { useMutation } from '@tanstack/react-query';
import { useState, useEffect, useRef } from 'react';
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
  const [uploadProgress, setUploadProgress] = useState(0);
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
        const progress = Math.min(Math.round((data.processed / data.total_count) * 100), 100);
        setUploadProgress(progress);
        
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
    setUploadProgress(0);
    // Initial check
    checkStatus();
    // Start interval
    pollInterval.current = setInterval(checkStatus, 1000);
  };

  const stopPolling = () => {
    if (pollInterval.current) {
      clearInterval(pollInterval.current);
      pollInterval.current = null;
    }
    setIsPolling(false);
    processingIds.current = [];
  };

  useEffect(() => {
    return () => {
      stopPolling();
    };
  }, []);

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
      console.log('Upload success, starting polling for IDs:', data.email_ids);
      if (data.email_ids && data.email_ids.length > 0) {
        startPolling(data.email_ids);
      } else {
        // Fallback if no IDs returned (shouldn't happen with new backend)
        startPolling([]); 
      }
    },
    onError: (error) => {
      console.error('Upload error:', error);
      stopPolling();
    },
  });

  return {
    uploadFiles: mutation.mutate,
    isUploading: mutation.isPending || isPolling,
    isError: mutation.isError,
    error: mutation.error,
    isSuccess: mutation.isSuccess && !isPolling && uploadProgress === 100,
    uploadProgress,
  };
};
