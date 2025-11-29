import { useMutation } from '@tanstack/react-query';
import { API_ENDPOINTS } from '../config/api';

export const useUploadSources = () => {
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

      return response.json(); // Assuming backend returns JSON, even if empty/basic
    },
    onSuccess: () => {
      console.log('Upload success');
    },
    onError: (error) => {
      console.error('Upload error:', error);
    },
  });

  return {
    uploadFiles: mutation.mutate,
    isUploading: mutation.isPending,
    isError: mutation.isError,
    error: mutation.error,
    isSuccess: mutation.isSuccess,
  };
};
