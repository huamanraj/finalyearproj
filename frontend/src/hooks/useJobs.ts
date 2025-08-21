import { useQuery, useMutation, useQueryClient } from 'react-query';
import { jobService } from '../services';
import { Job } from '../types';

export function useJobs() {
  return useQuery<Job[]>('jobs', jobService.getAllJobs, {
    refetchInterval: 5000, // Refetch every 5 seconds
  });
}

export function useJob(jobId: string) {
  return useQuery<Job>(
    ['job', jobId],
    () => jobService.getJobStatus(jobId),
    {
      refetchInterval: 2000, // Refetch every 2 seconds for active jobs
      enabled: !!jobId,
    }
  );
}

export function useDeleteJob() {
  const queryClient = useQueryClient();

  return useMutation(jobService.deleteJob, {
    onSuccess: () => {
      queryClient.invalidateQueries('jobs');
    },
  });
}

export function useDownloadJob() {
  return useMutation(jobService.downloadResult);
}