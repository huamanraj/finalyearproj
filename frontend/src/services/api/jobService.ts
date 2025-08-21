import apiClient from './apiClient';
import { Job } from '../../types';

class JobService {
  async getAllJobs(): Promise<Job[]> {
    // For now, return empty array since we don't have a list endpoint
    // In a real implementation, you might have GET /api/jobs
    return [];
  }

  async getJobStatus(jobId: string): Promise<Job> {
    return apiClient.get<Job>(`/api/jobs/${jobId}/status`);
  }

  async downloadResult(jobId: string): Promise<void> {
    return apiClient.downloadFile(`/api/jobs/${jobId}/download`, `dubbed_video_${jobId}.mp4`);
  }

  async deleteJob(jobId: string): Promise<void> {
    return apiClient.delete(`/api/jobs/${jobId}`);
  }

  async getJobStatistics(): Promise<any> {
    return apiClient.get('/api/jobs/statistics');
  }

  async cancelJob(jobId: string): Promise<void> {
    // This would be a custom endpoint for cancelling jobs
    return apiClient.post(`/api/jobs/${jobId}/cancel`);
  }

  // Helper method to poll job status
  async pollJobStatus(
    jobId: string,
    onUpdate: (job: Job) => void,
    onComplete: (job: Job) => void,
    onError: (error: string) => void,
    interval: number = 2000
  ): Promise<() => void> {
    let isPolling = true;

    const poll = async () => {
      if (!isPolling) return;

      try {
        const job = await this.getJobStatus(jobId);
        onUpdate(job);

        if (job.status === 'completed') {
          isPolling = false;
          onComplete(job);
        } else if (job.status === 'failed') {
          isPolling = false;
          onError(job.error_message || 'Job failed');
        } else if (job.status === 'processing' || job.status === 'pending') {
          // Continue polling
          setTimeout(poll, interval);
        }
      } catch (error) {
        isPolling = false;
        onError((error as any)?.message || 'Failed to get job status');
      }
    };

    // Start polling
    poll();

    // Return stop function
    return () => {
      isPolling = false;
    };
  }
}

const jobService = new JobService();
export default jobService;