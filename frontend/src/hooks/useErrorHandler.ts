import { useCallback } from 'react';
import { useToast } from '../components/Common/Toast';

interface ApiError {
  response?: {
    data?: {
      detail?: string;
      message?: string;
    };
    status?: number;
  };
  message?: string;
}

export function useErrorHandler() {
  const { showError, showWarning } = useToast();

  const handleError = useCallback((error: ApiError | Error | string, context?: string) => {
    let errorMessage = 'An unexpected error occurred';
    let title = 'Error';

    if (typeof error === 'string') {
      errorMessage = error;
    } else if (error instanceof Error) {
      errorMessage = error.message;
    } else if (error.response?.data) {
      // API error response
      errorMessage = error.response.data.detail || error.response.data.message || errorMessage;
      
      // Set title based on status code
      if (error.response.status === 400) {
        title = 'Bad Request';
      } else if (error.response.status === 401) {
        title = 'Unauthorized';
      } else if (error.response.status === 403) {
        title = 'Forbidden';
      } else if (error.response.status === 404) {
        title = 'Not Found';
      } else if (error.response.status === 429) {
        title = 'Too Many Requests';
        showWarning('Please wait before trying again', title);
        return;
      } else if (error.response.status >= 500) {
        title = 'Server Error';
        errorMessage = 'The server encountered an error. Please try again later.';
      }
    } else if (error.message) {
      errorMessage = error.message;
    }

    // Add context if provided
    if (context) {
      title = `${context} - ${title}`;
    }

    // Log error for debugging
    console.error('Error handled:', error);

    showError(errorMessage, title);
  }, [showError, showWarning]);

  const handleNetworkError = useCallback(() => {
    showError(
      'Unable to connect to the server. Please check your internet connection and try again.',
      'Network Error'
    );
  }, [showError]);

  const handleTimeoutError = useCallback(() => {
    showError(
      'The request took too long to complete. Please try again.',
      'Timeout Error'
    );
  }, [showError]);

  return {
    handleError,
    handleNetworkError,
    handleTimeoutError,
  };
}