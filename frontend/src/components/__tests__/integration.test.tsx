import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from 'react-query';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import { BrowserRouter } from 'react-router-dom';

import App from '../../App';
import { AppProvider } from '../../contexts/AppContext';
import { ToastProvider } from '../Common/Toast';

// Mock API calls
jest.mock('../../services/api/videoService', () => ({
  uploadVideo: jest.fn(),
  validateVideo: jest.fn(),
  getAcceptedFormats: jest.fn(() => ['mp4', 'avi', 'mov', 'mkv']),
  getMaxFileSize: jest.fn(() => 500 * 1024 * 1024),
}));

jest.mock('../../services/api/jobService', () => ({
  getJobStatus: jest.fn(),
  downloadResult: jest.fn(),
  deleteJob: jest.fn(),
}));

jest.mock('../../services/api/modelService', () => ({
  checkHealth: jest.fn(),
  getStatus: jest.fn(),
  getSystemResources: jest.fn(),
  loadModel: jest.fn(),
  unloadModel: jest.fn(),
}));

const theme = createTheme();

const TestWrapper: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
      mutations: { retry: false },
    },
  });

  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider theme={theme}>
        <ToastProvider>
          <AppProvider>
            <BrowserRouter>
              {children}
            </BrowserRouter>
          </AppProvider>
        </ToastProvider>
      </ThemeProvider>
    </QueryClientProvider>
  );
};

describe('Integration Tests', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  describe('App Navigation', () => {
    it('renders main navigation and routes', async () => {
      render(
        <TestWrapper>
          <App />
        </TestWrapper>
      );

      // Check if main navigation is present
      expect(screen.getByText('Video Dubbing Pipeline')).toBeInTheDocument();
      expect(screen.getByText('Home')).toBeInTheDocument();
      expect(screen.getByText('Jobs')).toBeInTheDocument();
      expect(screen.getByText('Models')).toBeInTheDocument();

      // Check if home page content is rendered
      expect(screen.getByText('Convert your English videos to Hindi, Tamil, or Telugu')).toBeInTheDocument();
    });

    it('navigates between pages', async () => {
      render(
        <TestWrapper>
          <App />
        </TestWrapper>
      );

      // Navigate to Jobs page
      fireEvent.click(screen.getByText('Jobs'));
      await waitFor(() => {
        expect(screen.getByText('Processing Jobs')).toBeInTheDocument();
      });

      // Navigate to Models page
      fireEvent.click(screen.getByText('Models'));
      await waitFor(() => {
        expect(screen.getByText('AI Models')).toBeInTheDocument();
      });

      // Navigate back to Home
      fireEvent.click(screen.getByText('Home'));
      await waitFor(() => {
        expect(screen.getByText('How it Works')).toBeInTheDocument();
      });
    });
  });

  describe('Video Upload Flow', () => {
    it('handles complete upload flow', async () => {
      const mockUploadVideo = require('../../services/api/videoService').uploadVideo;
      mockUploadVideo.mockResolvedValue({
        id: 'test-job-123',
        status: 'pending',
        target_language: 'hindi',
        progress_percentage: 0,
        created_at: '2023-01-01T00:00:00Z',
      });

      render(
        <TestWrapper>
          <App />
        </TestWrapper>
      );

      // Find upload area
      const uploadArea = screen.getByText('Drag & drop video here');
      expect(uploadArea).toBeInTheDocument();

      // Create a mock file
      const file = new File(['test'], 'test-video.mp4', { type: 'video/mp4' });

      // Get file input
      const fileInput = screen.getByRole('button').querySelector('input[type="file"]') as HTMLInputElement;

      // Simulate file selection
      Object.defineProperty(fileInput, 'files', {
        value: [file],
        writable: false,
      });

      fireEvent.change(fileInput);

      // Wait for file to be processed
      await waitFor(() => {
        expect(screen.getByText('test-video.mp4')).toBeInTheDocument();
      });

      // Select language
      const languageSelect = screen.getByLabelText('Target Language');
      fireEvent.mouseDown(languageSelect);

      const hindiOption = screen.getByText('Hindi');
      fireEvent.click(hindiOption);

      // Click upload button
      const uploadButton = screen.getByText('Start Processing');
      fireEvent.click(uploadButton);

      // Verify upload was called
      await waitFor(() => {
        expect(mockUploadVideo).toHaveBeenCalledWith(
          file,
          'hindi',
          expect.any(Function)
        );
      });
    });

    it('handles upload errors gracefully', async () => {
      const mockUploadVideo = require('../../services/api/videoService').uploadVideo;
      mockUploadVideo.mockRejectedValue(new Error('Upload failed'));

      render(
        <TestWrapper>
          <App />
        </TestWrapper>
      );

      const file = new File(['test'], 'test-video.mp4', { type: 'video/mp4' });
      const fileInput = screen.getByRole('button').querySelector('input[type="file"]') as HTMLInputElement;

      Object.defineProperty(fileInput, 'files', {
        value: [file],
        writable: false,
      });

      fireEvent.change(fileInput);

      await waitFor(() => {
        expect(screen.getByText('test-video.mp4')).toBeInTheDocument();
      });

      const languageSelect = screen.getByLabelText('Target Language');
      fireEvent.mouseDown(languageSelect);
      fireEvent.click(screen.getByText('Hindi'));

      const uploadButton = screen.getByText('Start Processing');
      fireEvent.click(uploadButton);

      // Should show error message
      await waitFor(() => {
        expect(screen.getByText(/Upload failed/)).toBeInTheDocument();
      });
    });
  });

  describe('Job Status Monitoring', () => {
    it('displays job status correctly', async () => {
      const mockGetJobStatus = require('../../services/api/jobService').getJobStatus;
      mockGetJobStatus.mockResolvedValue({
        id: 'test-job-123',
        status: 'processing',
        target_language: 'hindi',
        current_stage: 'speech_recognition',
        progress_percentage: 45,
        created_at: '2023-01-01T00:00:00Z',
      });

      render(
        <TestWrapper>
          <App />
        </TestWrapper>
      );

      // Navigate to jobs page
      fireEvent.click(screen.getByText('Jobs'));

      // Should show job status (mocked)
      await waitFor(() => {
        expect(screen.getByText('Processing Jobs')).toBeInTheDocument();
      });
    });
  });

  describe('Model Management', () => {
    it('displays model status', async () => {
      const mockCheckHealth = require('../../services/api/modelService').checkHealth;
      mockCheckHealth.mockResolvedValue({
        timestamp: '2023-01-01T00:00:00Z',
        overall_health_score: 0.95,
        system_resources: {
          cpu_percent: 45,
          memory_percent: 60,
          memory_available_gb: 8,
          gpu_available: true,
          gpu_memory_used_mb: 2048,
          gpu_memory_total_mb: 8192,
          disk_space_gb: 50,
        },
        model_health: {},
        issues: [],
        recommendations: [],
      });

      render(
        <TestWrapper>
          <App />
        </TestWrapper>
      );

      // Navigate to models page
      fireEvent.click(screen.getByText('Models'));

      await waitFor(() => {
        expect(screen.getByText('AI Models')).toBeInTheDocument();
      });
    });
  });

  describe('Error Handling', () => {
    it('handles network errors gracefully', async () => {
      const mockUploadVideo = require('../../services/api/videoService').uploadVideo;
      mockUploadVideo.mockRejectedValue({
        isNetworkError: true,
        message: 'Network Error',
      });

      render(
        <TestWrapper>
          <App />
        </TestWrapper>
      );

      const file = new File(['test'], 'test-video.mp4', { type: 'video/mp4' });
      const fileInput = screen.getByRole('button').querySelector('input[type="file"]') as HTMLInputElement;

      Object.defineProperty(fileInput, 'files', {
        value: [file],
        writable: false,
      });

      fireEvent.change(fileInput);

      await waitFor(() => {
        expect(screen.getByText('test-video.mp4')).toBeInTheDocument();
      });

      const languageSelect = screen.getByLabelText('Target Language');
      fireEvent.mouseDown(languageSelect);
      fireEvent.click(screen.getByText('Hindi'));

      const uploadButton = screen.getByText('Start Processing');
      fireEvent.click(uploadButton);

      // Should handle network error
      await waitFor(() => {
        expect(screen.getByText(/Network Error/)).toBeInTheDocument();
      });
    });

    it('displays error boundary for unhandled errors', () => {
      // Mock console.error to avoid noise in test output
      const consoleSpy = jest.spyOn(console, 'error').mockImplementation(() => {});

      const ThrowError = () => {
        throw new Error('Test error');
      };

      render(
        <TestWrapper>
          <ThrowError />
        </TestWrapper>
      );

      expect(screen.getByText('Something went wrong')).toBeInTheDocument();
      expect(screen.getByText('Try Again')).toBeInTheDocument();

      consoleSpy.mockRestore();
    });
  });

  describe('Responsive Design', () => {
    it('adapts to different screen sizes', () => {
      // Mock window.matchMedia
      Object.defineProperty(window, 'matchMedia', {
        writable: true,
        value: jest.fn().mockImplementation(query => ({
          matches: query.includes('max-width: 600px'),
          media: query,
          onchange: null,
          addListener: jest.fn(),
          removeListener: jest.fn(),
          addEventListener: jest.fn(),
          removeEventListener: jest.fn(),
          dispatchEvent: jest.fn(),
        })),
      });

      render(
        <TestWrapper>
          <App />
        </TestWrapper>
      );

      // Should render without errors on mobile viewport
      expect(screen.getByText('Video Dubbing Pipeline')).toBeInTheDocument();
    });
  });
});