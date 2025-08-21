import React from 'react';
import {
  Typography,
  Box,
  Grid,
  Card,
  CardContent,
  Button,
} from '@mui/material';
import {
  CloudUpload as UploadIcon,
  Translate as TranslateIcon,
  RecordVoiceOver as VoiceIcon,
  VideoFile as VideoIcon,
} from '@mui/icons-material';

import VideoUploadComponent from '../components/VideoUpload/VideoUploadComponent';

function HomePage() {
  return (
    <Box>
      {/* Header */}
      <Box sx={{ mb: 4 }}>
        <Typography variant="h4" component="h1" gutterBottom>
          Video Dubbing Pipeline
        </Typography>
        <Typography variant="body1" color="text.secondary">
          Convert your English videos to Hindi, Tamil, or Telugu with AI-powered dubbing
        </Typography>
      </Box>

      {/* Upload Section */}
      <Box sx={{ mb: 6 }}>
        <VideoUploadComponent />
      </Box>

      {/* How it Works */}
      <Box sx={{ mb: 4 }}>
        <Typography variant="h5" component="h2" gutterBottom>
          How it Works
        </Typography>
        <Grid container spacing={3}>
          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ height: '100%', textAlign: 'center' }}>
              <CardContent>
                <UploadIcon sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
                <Typography variant="h6" gutterBottom>
                  1. Upload Video
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Upload your English video file (MP4, AVI, MOV, MKV)
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ height: '100%', textAlign: 'center' }}>
              <CardContent>
                <TranslateIcon sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
                <Typography variant="h6" gutterBottom>
                  2. AI Translation
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Our AI extracts speech and translates it to your chosen language
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ height: '100%', textAlign: 'center' }}>
              <CardContent>
                <VoiceIcon sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
                <Typography variant="h6" gutterBottom>
                  3. Voice Synthesis
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Generate natural-sounding speech in the target language
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ height: '100%', textAlign: 'center' }}>
              <CardContent>
                <VideoIcon sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
                <Typography variant="h6" gutterBottom>
                  4. Final Video
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Download your dubbed video with synchronized audio
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      </Box>

      {/* Features */}
      <Box>
        <Typography variant="h5" component="h2" gutterBottom>
          Features
        </Typography>
        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  🎯 High Accuracy
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  State-of-the-art AI models ensure accurate speech recognition and translation
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  🔒 Privacy First
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  All processing happens locally - your videos never leave your system
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  🌐 Multiple Languages
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Support for Hindi, Tamil, and Telugu with native script output
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={6}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  ⚡ Fast Processing
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Optimized pipeline for efficient processing on local hardware
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      </Box>
    </Box>
  );
}

export default HomePage;