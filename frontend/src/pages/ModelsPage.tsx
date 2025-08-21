import React from 'react';
import {
  Typography,
  Box,
} from '@mui/material';

import ModelStatus from '../components/Models/ModelStatus';

function ModelsPage() {
  return (
    <Box>
      <Typography variant="h4" component="h1" gutterBottom>
        AI Models
      </Typography>
      <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
        Monitor and manage the AI models used in the dubbing pipeline
      </Typography>
      
      <ModelStatus />
    </Box>
  );
}

export default ModelsPage;