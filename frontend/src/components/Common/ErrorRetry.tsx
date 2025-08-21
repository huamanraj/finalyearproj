import React from 'react';
import {
  Box,
  Typography,
  Button,
  Alert,
  AlertTitle,
  Stack,
} from '@mui/material';
import {
  Refresh as RefreshIcon,
  Error as ErrorIcon,
} from '@mui/icons-material';

interface ErrorRetryProps {
  error: Error | string;
  onRetry: () => void;
  title?: string;
  showDetails?: boolean;
}

function ErrorRetry({ 
  error, 
  onRetry, 
  title = 'Something went wrong',
  showDetails = false 
}: ErrorRetryProps) {
  const errorMessage = typeof error === 'string' ? error : error.message;
  const errorStack = typeof error === 'object' && error.stack ? error.stack : null;

  return (
    <Alert severity="error" sx={{ width: '100%' }}>
      <AlertTitle>{title}</AlertTitle>
      
      <Typography variant="body2" sx={{ mb: 2 }}>
        {errorMessage}
      </Typography>

      {showDetails && errorStack && process.env.NODE_ENV === 'development' && (
        <Box sx={{ mt: 2, p: 2, bgcolor: 'grey.100', borderRadius: 1 }}>
          <Typography variant="caption" component="pre" sx={{ whiteSpace: 'pre-wrap' }}>
            {errorStack}
          </Typography>
        </Box>
      )}

      <Stack direction="row" spacing={1} sx={{ mt: 2 }}>
        <Button
          variant="contained"
          startIcon={<RefreshIcon />}
          onClick={onRetry}
          size="small"
        >
          Try Again
        </Button>
      </Stack>
    </Alert>
  );
}

export default ErrorRetry;