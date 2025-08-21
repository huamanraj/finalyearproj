import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  LinearProgress,
  Alert,
  Chip,
  Stack,
} from '@mui/material';
import {
  CloudUpload as UploadIcon,
  VideoFile as VideoIcon,
  CheckCircle as CheckIcon,
} from '@mui/icons-material';

import LanguageSelector from './LanguageSelector';
import { useVideoUpload } from '../../hooks/useVideoUpload';
import { useApp } from '../../contexts/AppContext';

const ACCEPTED_FORMATS = ['mp4', 'avi', 'mov', 'mkv'];
const MAX_FILE_SIZE = 500 * 1024 * 1024; // 500MB

function VideoUploadComponent() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [selectedLanguage, setSelectedLanguage] = useState<string>('');
  const [validationErrors, setValidationErrors] = useState<string[]>([]);

  const { state } = useApp();
  const { uploadVideo, isUploading, uploadProgress, error, isSuccess } = useVideoUpload();

  const validateFile = useCallback((file: File): string[] => {
    const errors: string[] = [];

    // Check file size
    if (file.size > MAX_FILE_SIZE) {
      errors.push(`File size exceeds ${MAX_FILE_SIZE / (1024 * 1024)}MB limit`);
    }

    // Check file format
    const fileExtension = file.name.split('.').pop()?.toLowerCase();
    if (!fileExtension || !ACCEPTED_FORMATS.includes(fileExtension)) {
      errors.push(`Unsupported format. Accepted formats: ${ACCEPTED_FORMATS.join(', ')}`);
    }

    return errors;
  }, []);

  const onDrop = useCallback((acceptedFiles: File[], rejectedFiles: any[]) => {
    setValidationErrors([]);

    if (rejectedFiles.length > 0) {
      const errors = rejectedFiles.map(rejection => 
        rejection.errors.map((error: any) => error.message).join(', ')
      );
      setValidationErrors(errors);
      return;
    }

    if (acceptedFiles.length > 0) {
      const file = acceptedFiles[0];
      const errors = validateFile(file);

      if (errors.length > 0) {
        setValidationErrors(errors);
        return;
      }

      setSelectedFile(file);
      setValidationErrors([]);
    }
  }, [validateFile]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'video/*': ACCEPTED_FORMATS.map(format => `.${format}`)
    },
    maxFiles: 1,
    disabled: isUploading || isSuccess,
  });

  const handleUpload = () => {
    if (!selectedFile || !selectedLanguage) {
      return;
    }

    uploadVideo({ file: selectedFile, targetLanguage: selectedLanguage });
  };

  const handleReset = () => {
    setSelectedFile(null);
    setSelectedLanguage('');
    setValidationErrors([]);
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <Card sx={{ mb: 3 }}>
      <CardContent>
        <Typography variant="h6" gutterBottom>
          Upload Video
        </Typography>

        {/* File Drop Zone */}
        <Box
          {...getRootProps()}
          sx={{
            border: '2px dashed',
            borderColor: isDragActive ? 'primary.main' : 'grey.300',
            borderRadius: 2,
            p: 4,
            textAlign: 'center',
            cursor: isUploading || isSuccess ? 'default' : 'pointer',
            bgcolor: isDragActive ? 'action.hover' : 'background.paper',
            transition: 'all 0.2s ease-in-out',
            mb: 2,
          }}
        >
          <input {...getInputProps()} />
          
          {selectedFile ? (
            <Box>
              <VideoIcon sx={{ fontSize: 48, color: 'success.main', mb: 1 }} />
              <Typography variant="h6" gutterBottom>
                {selectedFile.name}
              </Typography>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                {formatFileSize(selectedFile.size)}
              </Typography>
              <Stack direction="row" spacing={1} justifyContent="center" sx={{ mt: 1 }}>
                <Chip 
                  label={selectedFile.name.split('.').pop()?.toUpperCase()} 
                  size="small" 
                  color="primary" 
                />
                <Chip 
                  icon={<CheckIcon />}
                  label="Valid" 
                  size="small" 
                  color="success" 
                />
              </Stack>
            </Box>
          ) : (
            <Box>
              <UploadIcon sx={{ fontSize: 48, color: 'text.secondary', mb: 1 }} />
              <Typography variant="h6" gutterBottom>
                {isDragActive ? 'Drop video here' : 'Drag & drop video here'}
              </Typography>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                or click to browse files
              </Typography>
              <Typography variant="caption" color="text.secondary">
                Supported formats: {ACCEPTED_FORMATS.join(', ').toUpperCase()} • Max size: {MAX_FILE_SIZE / (1024 * 1024)}MB
              </Typography>
            </Box>
          )}
        </Box>

        {/* Validation Errors */}
        {validationErrors.length > 0 && (
          <Alert severity="error" sx={{ mb: 2 }}>
            <Typography variant="body2">
              {validationErrors.map((error, index) => (
                <div key={index}>{error}</div>
              ))}
            </Typography>
          </Alert>
        )}

        {/* Upload Error */}
        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            Upload failed: {(error as any)?.message || 'Unknown error'}
          </Alert>
        )}

        {/* Success Message */}
        {isSuccess && (
          <Alert severity="success" sx={{ mb: 2 }}>
            Video uploaded successfully! Processing has started.
          </Alert>
        )}

        {/* Language Selection */}
        {selectedFile && !isSuccess && (
          <Box sx={{ mb: 2 }}>
            <LanguageSelector
              availableLanguages={['hindi', 'tamil', 'telugu']}
              selectedLanguage={selectedLanguage}
              onLanguageChange={setSelectedLanguage}
            />
          </Box>
        )}

        {/* Upload Progress */}
        {isUploading && (
          <Box sx={{ mb: 2 }}>
            <Typography variant="body2" gutterBottom>
              Uploading... {Math.round(uploadProgress)}%
            </Typography>
            <LinearProgress 
              variant="determinate" 
              value={uploadProgress} 
              sx={{ height: 8, borderRadius: 4 }}
            />
          </Box>
        )}

        {/* Action Buttons */}
        <Stack direction="row" spacing={2} justifyContent="flex-end">
          {(selectedFile || isSuccess) && (
            <Button
              variant="outlined"
              onClick={handleReset}
              disabled={isUploading}
            >
              {isSuccess ? 'Upload Another' : 'Reset'}
            </Button>
          )}
          
          {selectedFile && !isSuccess && (
            <Button
              variant="contained"
              onClick={handleUpload}
              disabled={!selectedLanguage || isUploading}
              startIcon={<UploadIcon />}
            >
              {isUploading ? 'Uploading...' : 'Start Processing'}
            </Button>
          )}
        </Stack>
      </CardContent>
    </Card>
  );
}

export default VideoUploadComponent;