import React from 'react';
import {
  Typography,
  Box,
} from '@mui/material';

import JobsList from '../components/Jobs/JobsList';

function JobsPage() {
  return (
    <Box>
      <Typography variant="h4" component="h1" gutterBottom>
        Processing Jobs
      </Typography>
      <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
        Monitor the status of your video dubbing jobs
      </Typography>
      
      <JobsList />
    </Box>
  );
}

export default JobsPage;