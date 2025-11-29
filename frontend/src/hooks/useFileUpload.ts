import { useState, useCallback } from 'react';

type UseFileUploadProps = {
  allowedExtensions: string[];
  onUpload?: (files: File[]) => void;
};

type UseFileUploadReturn = {
  isDragging: boolean;
  error: string | null;
  handleDragOver: (e: React.DragEvent) => void;
  handleDragLeave: (e: React.DragEvent) => void;
  handleDrop: (e: React.DragEvent) => void;
  handleFileSelect: (e: React.ChangeEvent<HTMLInputElement>) => void;
  resetError: () => void;
};

export const useFileUpload = ({ allowedExtensions, onUpload }: UseFileUploadProps): UseFileUploadReturn => {
  const [isDragging, setIsDragging] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const validateFiles = (files: File[]): File[] => {
    const validFiles: File[] = [];
    let hasInvalidFile = false;

    files.forEach(file => {
      const extension = '.' + file.name.split('.').pop()?.toLowerCase();
      if (allowedExtensions.includes(extension)) {
        validFiles.push(file);
      } else {
        hasInvalidFile = true;
      }
    });

    if (hasInvalidFile) {
      setError(`Only ${allowedExtensions.join(', ')} files are supported.`);
    } else {
      setError(null);
    }

    return validFiles;
  };

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    const files = Array.from(e.dataTransfer.files);
    const validFiles = validateFiles(files);

    if (validFiles.length > 0 && onUpload) {
      onUpload(validFiles);
    }
  }, [allowedExtensions, onUpload]);

  const handleFileSelect = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      const files = Array.from(e.target.files);
      const validFiles = validateFiles(files);

      if (validFiles.length > 0 && onUpload) {
        onUpload(validFiles);
      }
    }
    // Reset input value to allow selecting the same file again
    e.target.value = '';
  }, [allowedExtensions, onUpload]);

  const resetError = useCallback(() => {
    setError(null);
  }, []);

  return {
    isDragging,
    error,
    handleDragOver,
    handleDragLeave,
    handleDrop,
    handleFileSelect,
    resetError,
  };
};
