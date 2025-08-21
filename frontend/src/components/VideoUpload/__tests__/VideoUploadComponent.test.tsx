import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from 'react-query';
import { ThemeProvider, createTheme } from '@mui/material/styles';

import VideoUploadComponent from '../VideoUploadComponent';
import { AppProvider } from '../../../contexts/AppContext';

// Mock the hooks
jest.mock('../../../hooks/useVideoUpload', () => ({
  useVideoUpload: () => ({
    uploadVideo: jest.fn(),
    isUploading: false,
    uploadProgress: 0,
    error: null,
    isSuccess: false,
  }),
}));

const theme = createTheme();
const queryClient = new QueryClient({
  defaultOptions: {
    queries: { retry: false },
    mutations: { retry: false },
  },
});

const TestWrapper: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <QueryClientProvider client={queryClient}>
    <ThemeProvider theme={theme}>
      <AppProvider>
        {children}
      </AppProvider>
    </ThemeProvider>
  </QueryClientProvider>
);

describe('VideoUploadComponent', () => {
  beforeEach(() => {
    queryClient.clear();
  });

  it('renders upload area', () => {
    render(
      <TestWrapper>
        <VideoUploadComponent />
      </TestWrapper>
    );

    expect(screen.getByText('Upload Video')).toBeInTheDocument();
    expect(screen.getByText('Drag & drop video here')).toBeInTheDocument();
    expect(screen.getByText(/Supported formats:/)).toBeInTheDocument();
  });

  it('shows file information when file is selected', async () => {
    render(
      <TestWrapper>
        <VideoUploadComponent />
      </TestWrapper>
    );

    // Create a mock file
    const file = new File(['test'], 'test-video.mp4', { type: 'video/mp4' });

    // Get the file input
    const fileInput = screen.getByRole('button').querySelector('input[type="file"]') as HTMLInputElement;

    // Simulate file selection
    Object.defineProperty(fileInput, 'files', {
      value: [file],
      writable: false,
    });

    fireEvent.change(fileInput);

    await waitFor(() => {
      expect(screen.getByText('test-video.mp4')).toBeInTheDocument();
      expect(screen.getByText('Valid')).toBeInTheDocument();
    });
  });

  it('shows validation errors for invalid files', async () => {
    render(
      <TestWrapper>
        <VideoUploadComponent />
      </TestWrapper>
    );

    // Create a mock file with invalid extension
    const file = new File(['test'], 'test-video.txt', { type: 'text/plain' });

    const fileInput = screen.getByRole('button').querySelector('input[type="file"]') as HTMLInputElement;

    Object.defineProperty(fileInput, 'files', {
      value: [file],
      writable: false,
    });

    fireEvent.change(fileInput);

    await waitFor(() => {
      expect(screen.getByText(/Unsupported format/)).toBeInTheDocument();
    });
  });

  it('shows language selector when valid file is selected', async () => {
    render(
      <TestWrapper>
        <VideoUploadComponent />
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
      expect(screen.getByText('Select Target Language')).toBeInTheDocument();
    });
  });

  it('enables upload button when file and language are selected', async () => {
    render(
      <TestWrapper>
        <VideoUploadComponent />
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
      const languageSelect = screen.getByLabelText('Target Language');
      fireEvent.mouseDown(languageSelect);
    });

    const hindiOption = screen.getByText('Hindi');
    fireEvent.click(hindiOption);

    await waitFor(() => {
      const uploadButton = screen.getByText('Start Processing');
      expect(uploadButton).not.toBeDisabled();
    });
  });
});