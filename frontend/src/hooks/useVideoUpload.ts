import { useState } from 'react';
import { useMutation, useQueryClient } from 'react-query';
import { videoService } from '../services';
import { useApp } from '../contexts/AppContext';
import { useToast } from '../components/Common/Toast';
import { UploadResponse } from '../types';

export function useVideoUpload() {
  const { dispatch } = useApp();
  const queryClient = useQueryClient();
  const { showSuccess, showError } = useToast();
  const [uploadProgress, setUploadProgress] = useState(0);

  const uploadMutation = useMutation(
    ({ file, targetLanguage }: { file: File; targetLanguage: string }) =>
      videoService.uploadVideo(file, targetLanguage, (progress) => {
        setUploadProgress(progress);
        dispatch({ type: 'SET_UPLOAD_PROGRESS', payload: progress });
      }),
    {
      onMutate: () => {
        dispatch({ type: 'SET_UPLOADING', payload: true });
        dispatch({ type: 'CLEAR_ERROR' });
        setUploadProgress(0);
      },
      onSuccess: (data: UploadResponse) => {
        dispatch({ type: 'SET_UPLOADING', payload: false });
        dispatch({ type: 'SET_UPLOAD_PROGRESS', payload: 0 });
        
        // Add the new job to the jobs list
        const newJob = {
          id: data.id,
          status: data.status as any,
          target_language: data.target_language as any,
          current_stage: undefined,
          progress_percentage: data.progress_percentage,
          created_at: data.created_at,
          completed_at: undefined,
          error_message: undefined,
          output_file_path: undefined,
        };
        
        dispatch({ type: 'ADD_JOB', payload: newJob });
        dispatch({ type: 'SET_CURRENT_JOB', payload: newJob });
        
        // Show success message
        showSuccess('Video uploaded successfully! Processing has started.', 'Upload Complete');
        
        // Invalidate jobs query to refetch
        queryClient.invalidateQueries('jobs');
      },
      onError: (error: any) => {
        dispatch({ type: 'SET_UPLOADING', payload: false });
        dispatch({ type: 'SET_UPLOAD_PROGRESS', payload: 0 });
        
        const errorMessage = error.response?.data?.detail || error.message || 'Upload failed';
        dispatch({ type: 'SET_ERROR', payload: errorMessage });
        
        // Show error toast
        showError(errorMessage, 'Upload Failed');
        
        setUploadProgress(0);
      },
    }
  );

  return {
    uploadVideo: uploadMutation.mutate,
    isUploading: uploadMutation.isLoading,
    uploadProgress,
    error: uploadMutation.error,
    isSuccess: uploadMutation.isSuccess,
    reset: uploadMutation.reset,
  };
}