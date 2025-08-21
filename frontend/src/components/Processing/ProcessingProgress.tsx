import React, { useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  LinearProgress,
  Stepper,
  Step,
  StepLabel,
  StepContent,
  Chip,
  Alert,
  Button,
  Stack,
} from '@mui/material';
import {
  AudioFile as AudioIcon,
  RecordVoiceOver as SpeechIcon,
  Translate as TranslateIcon,
  VoiceOverOff as TTSIcon,
  VideoFile as VideoIcon,
  CheckCircle as CheckIcon,
  Error as ErrorIcon,
  Refresh as RefreshIcon,
} from '@mui/icons-material';

import { useJob } from '../../hooks/useJobs';
import { Job } from '../../types';
import LoadingSpinner from '../Common/LoadingSpinner';

interface ProcessingProgressProps {
  jobId: string;
  onComplete: (job: Job) => void;
  onError: (error: string) => void;
}

const processingSteps = [
  {
    key: 'audio_extraction',
    label: 'Audio Extraction',
    description: 'Extracting audio from video file',
    icon: <AudioIcon />,
  },
  {
    key: 'speech_recognition',
    label: 'Speech Recognition',
    description: 'Converting speech to text using AI',
    icon: <SpeechIcon />,
  },
  {
    key: 'translation',
    label: 'Translation',
    description: 'Translating text to target language',
    icon: <TranslateIcon />,
  },
  {
    key: 'text_to_speech',
    label: 'Text-to-Speech',
    description: 'Generating speech in target language',
    icon: <TTSIcon />,
  },
  {
    key: 'video_merge',
    label: 'Video Merge',
    description: 'Combining new audio with original video',
    icon: <VideoIcon />,
  },
];

function ProcessingProgress({ jobId, onComplete, onError }: ProcessingProgressProps) {
  const { data: job, error, isLoading, refetch } = useJob(jobId);

  useEffect(() => {
    if (job?.status === 'completed') {
      onComplete(job);
    } else if (job?.status === 'failed') {
      onError(job.error_message || 'Processing failed');
    }
  }, [job, onComplete, onError]);

  if (isLoading) {
    return <LoadingSpinner message="Loading job status..." />;
  }

  if (error) {
    return (
      <Alert severity="error" action={
        <Button color="inherit" size="small" onClick={() => refetch()}>
          <RefreshIcon />
        </Button>
      }>
        Failed to load job status: {(error as any)?.message || 'Unknown error'}
      </Alert>
    );
  }

  if (!job) {
    return (
      <Alert severity="warning">
        Job not found
      </Alert>
    );
  }

  const getCurrentStepIndex = () => {
    if (!job.current_stage) return -1;
    return processingSteps.findIndex(step => step.key === job.current_stage);
  };

  const getStepStatus = (stepIndex: number) => {
    const currentStepIndex = getCurrentStepIndex();
    
    if (job.status === 'failed') {
      if (stepIndex < currentStepIndex) return 'completed';
      if (stepIndex === currentStepIndex) return 'error';
      return 'pending';
    }
    
    if (job.status === 'completed') return 'completed';
    
    if (stepIndex < currentStepIndex) return 'completed';
    if (stepIndex === currentStepIndex) return 'active';
    return 'pending';
  };

  const formatDuration = (startTime: string, endTime?: string) => {
    const start = new Date(startTime);
    const end = endTime ? new Date(endTime) : new Date();
    const duration = Math.floor((end.getTime() - start.getTime()) / 1000);
    
    if (duration < 60) return `${duration}s`;
    const minutes = Math.floor(duration / 60);
    const seconds = duration % 60;
    return `${minutes}m ${seconds}s`;
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'success';
      case 'processing': return 'primary';
      case 'failed': return 'error';
      default: return 'default';
    }
  };

  return (
    <Card>
      <CardContent>
        <Box sx={{ mb: 3 }}>
          <Stack direction="row" spacing={2} alignItems="center" sx={{ mb: 2 }}>
            <Typography variant="h6">
              Processing Status
            </Typography>
            <Chip
              label={job.status.toUpperCase()}
              color={getStatusColor(job.status) as any}
              size="small"
            />
          </Stack>

          <Typography variant="body2" color="text.secondary" gutterBottom>
            Job ID: {job.id}
          </Typography>
          
          <Typography variant="body2" color="text.secondary" gutterBottom>
            Target Language: {job.target_language.charAt(0).toUpperCase() + job.target_language.slice(1)}
          </Typography>
          
          <Typography variant="body2" color="text.secondary">
            Duration: {formatDuration(job.created_at, job.completed_at)}
          </Typography>
        </Box>

        {/* Overall Progress */}
        <Box sx={{ mb: 3 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
            <Typography variant="body2">
              Overall Progress
            </Typography>
            <Typography variant="body2">
              {Math.round(job.progress_percentage)}%
            </Typography>
          </Box>
          <LinearProgress
            variant="determinate"
            value={job.progress_percentage}
            sx={{ height: 8, borderRadius: 4 }}
            color={job.status === 'failed' ? 'error' : 'primary'}
          />
        </Box>

        {/* Error Message */}
        {job.status === 'failed' && job.error_message && (
          <Alert severity="error" sx={{ mb: 3 }}>
            <Typography variant="body2">
              {job.error_message}
            </Typography>
          </Alert>
        )}

        {/* Processing Steps */}
        <Stepper orientation="vertical" activeStep={getCurrentStepIndex()}>
          {processingSteps.map((step, index) => {
            const stepStatus = getStepStatus(index);
            
            return (
              <Step key={step.key} completed={stepStatus === 'completed'}>
                <StepLabel
                  error={stepStatus === 'error'}
                  StepIconComponent={() => (
                    <Box
                      sx={{
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        width: 32,
                        height: 32,
                        borderRadius: '50%',
                        bgcolor: 
                          stepStatus === 'completed' ? 'success.main' :
                          stepStatus === 'active' ? 'primary.main' :
                          stepStatus === 'error' ? 'error.main' :
                          'grey.300',
                        color: stepStatus === 'pending' ? 'text.secondary' : 'white',
                      }}
                    >
                      {stepStatus === 'completed' ? (
                        <CheckIcon fontSize="small" />
                      ) : stepStatus === 'error' ? (
                        <ErrorIcon fontSize="small" />
                      ) : (
                        React.cloneElement(step.icon, { fontSize: 'small' })
                      )}
                    </Box>
                  )}
                >
                  <Typography variant="subtitle2">
                    {step.label}
                  </Typography>
                </StepLabel>
                <StepContent>
                  <Typography variant="body2" color="text.secondary">
                    {step.description}
                  </Typography>
                  
                  {stepStatus === 'active' && (
                    <Box sx={{ mt: 1 }}>
                      <LinearProgress size="small" />
                    </Box>
                  )}
                </StepContent>
              </Step>
            );
          })}
        </Stepper>

        {/* Completion Message */}
        {job.status === 'completed' && (
          <Alert severity="success" sx={{ mt: 3 }}>
            <Typography variant="body2">
              Video dubbing completed successfully! Your dubbed video is ready for download.
            </Typography>
          </Alert>
        )}
      </CardContent>
    </Card>
  );
}

export default ProcessingProgress;