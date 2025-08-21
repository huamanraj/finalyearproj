import React, { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  Grid,
  Chip,
  Stack,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Alert,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  Download as DownloadIcon,
  PlayArrow as PlayIcon,
  Delete as DeleteIcon,
  Info as InfoIcon,
  CheckCircle as CheckIcon,
} from '@mui/icons-material';

import { Job } from '../../types';
import { useDownloadJob, useDeleteJob } from '../../hooks/useJobs';
import { formatUtils } from '../../services';

interface ResultsPanelProps {
  completedJobs: Job[];
  onDownload: (jobId: string) => void;
}

function ResultsPanel({ completedJobs, onDownload }: ResultsPanelProps) {
  const [selectedJob, setSelectedJob] = useState<Job | null>(null);
  const [previewDialogOpen, setPreviewDialogOpen] = useState(false);
  
  const downloadMutation = useDownloadJob();
  const deleteMutation = useDeleteJob();

  const handleDownload = async (job: Job) => {
    try {
      await downloadMutation.mutateAsync(job.id);
      onDownload(job.id);
    } catch (error) {
      console.error('Download failed:', error);
    }
  };

  const handleDelete = async (jobId: string) => {
    if (window.confirm('Are you sure you want to delete this job? This action cannot be undone.')) {
      try {
        await deleteMutation.mutateAsync(jobId);
      } catch (error) {
        console.error('Delete failed:', error);
      }
    }
  };

  const handlePreview = (job: Job) => {
    setSelectedJob(job);
    setPreviewDialogOpen(true);
  };

  const formatDuration = (startTime: string, endTime?: string) => {
    if (!endTime) return 'N/A';
    const start = new Date(startTime);
    const end = new Date(endTime);
    const duration = Math.floor((end.getTime() - start.getTime()) / 1000);
    
    if (duration < 60) return `${duration}s`;
    const minutes = Math.floor(duration / 60);
    const seconds = duration % 60;
    return `${minutes}m ${seconds}s`;
  };

  const getLanguageFlag = (language: string) => {
    const flags = {
      hindi: '🇮🇳',
      tamil: '🇮🇳',
      telugu: '🇮🇳',
    };
    return flags[language as keyof typeof flags] || '🌐';
  };

  const getLanguageNativeName = (language: string) => {
    const names = {
      hindi: 'हिन्दी',
      tamil: 'தமிழ்',
      telugu: 'తెలుగు',
    };
    return names[language as keyof typeof names] || language;
  };

  if (completedJobs.length === 0) {
    return (
      <Card>
        <CardContent sx={{ textAlign: 'center', py: 6 }}>
          <CheckIcon sx={{ fontSize: 64, color: 'text.secondary', mb: 2 }} />
          <Typography variant="h6" gutterBottom>
            No completed jobs yet
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Your completed video dubbing jobs will appear here
          </Typography>
        </CardContent>
      </Card>
    );
  }

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Completed Jobs ({completedJobs.length})
      </Typography>

      <Grid container spacing={2}>
        {completedJobs.map((job) => (
          <Grid item xs={12} md={6} lg={4} key={job.id}>
            <Card sx={{ height: '100%' }}>
              <CardContent>
                <Stack spacing={2}>
                  {/* Job Header */}
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                    <Box>
                      <Typography variant="subtitle1" gutterBottom>
                        Job #{job.id.slice(-8)}
                      </Typography>
                      <Stack direction="row" spacing={1} alignItems="center">
                        <span style={{ fontSize: '1.2em' }}>
                          {getLanguageFlag(job.target_language)}
                        </span>
                        <Typography variant="body2" color="text.secondary">
                          {getLanguageNativeName(job.target_language)}
                        </Typography>
                      </Stack>
                    </Box>
                    <Chip
                      label="Completed"
                      color="success"
                      size="small"
                      icon={<CheckIcon />}
                    />
                  </Box>

                  {/* Job Details */}
                  <Box>
                    <Typography variant="caption" color="text.secondary" display="block">
                      Completed: {formatUtils.formatDateTime(job.completed_at!)}
                    </Typography>
                    <Typography variant="caption" color="text.secondary" display="block">
                      Processing Time: {formatDuration(job.created_at, job.completed_at)}
                    </Typography>
                  </Box>

                  {/* Actions */}
                  <Stack direction="row" spacing={1}></Stack>                 <Button
                      variant="contained"
                      startIcon={<DownloadIcon />}
                      onClick={() => handleDownload(job)}
                      disabled={downloadMutation.isLoading}
                      size="small"
                      fullWidth
                    >
                      {downloadMutation.isLoading ? 'Downloading...' : 'Download'}
                    </Button>
                    
                    <Tooltip title="Job Details">
                      <IconButton
                        onClick={() => handlePreview(job)}
                        size="small"
                      >
                        <InfoIcon />
                      </IconButton>
                    </Tooltip>
                    
                    <Tooltip title="Delete Job">
                      <IconButton
                        onClick={() => handleDelete(job.id)}
                        disabled={deleteMutation.isLoading}
                        size="small"
                        color="error"
                      >
                        <DeleteIcon />
                      </IconButton>
                    </Tooltip>
                  </Stack>
                </Stack>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Job Details Dialog */}
      <Dialog
        open={previewDialogOpen}
        onClose={() => setPreviewDialogOpen(false)}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle>
          Job Details
        </DialogTitle>
        <DialogContent>
          {selectedJob && (
            <Stack spacing={2}>
              <Box>
                <Typography variant="subtitle2" gutterBottom>
                  Job ID
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  {selectedJob.id}
                </Typography>
              </Box>

              <Box>
                <Typography variant="subtitle2" gutterBottom>
                  Target Language
                </Typography>
                <Stack direction="row" spacing={1} alignItems="center">
                  <span style={{ fontSize: '1.2em' }}>
                    {getLanguageFlag(selectedJob.target_language)}
                  </span>
                  <Typography variant="body2">
                    {selectedJob.target_language.charAt(0).toUpperCase() + selectedJob.target_language.slice(1)}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    ({getLanguageNativeName(selectedJob.target_language)})
                  </Typography>
                </Stack>
              </Box>

              <Box>
                <Typography variant="subtitle2" gutterBottom>
                  Processing Timeline
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Started: {formatUtils.formatDateTime(selectedJob.created_at)}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Completed: {formatUtils.formatDateTime(selectedJob.completed_at!)}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Duration: {formatDuration(selectedJob.created_at, selectedJob.completed_at)}
                </Typography>
              </Box>

              <Box>
                <Typography variant="subtitle2" gutterBottom>
                  Status
                </Typography>
                <Chip
                  label="Completed Successfully"
                  color="success"
                  icon={<CheckIcon />}
                />
              </Box>

              {selectedJob.output_file_path && (
                <Alert severity="success">
                  Your dubbed video is ready for download!
                </Alert>
              )}
            </Stack>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setPreviewDialogOpen(false)}>
            Close
          </Button>
          {selectedJob && (
            <Button
              variant="contained"
              startIcon={<DownloadIcon />}
              onClick={() => {
                handleDownload(selectedJob);
                setPreviewDialogOpen(false);
              }}
              disabled={downloadMutation.isLoading}
            >
              Download Video
            </Button>
          )}
        </DialogActions>
      </Dialog>
    </Box>
  );
}

export default ResultsPanel;