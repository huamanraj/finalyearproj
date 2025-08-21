import json
import redis
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

from app.models.job import Job, JobStatus, ProcessingStage
from app.core.config import settings

class JobManager:
    def __init__(self):
        self.redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
        self.job_prefix = "job:"
        self.job_queue = "job_queue"
    
    async def create_job(self, job: Job) -> Job:
        """Create and store a new job"""
        job_key = f"{self.job_prefix}{job.id}"
        job_data = job.model_dump_json()
        
        # Store job data
        self.redis_client.set(job_key, job_data)
        
        # Add job to processing queue
        self.redis_client.lpush(self.job_queue, job.id)
        
        return job
    
    async def get_job(self, job_id: str) -> Optional[Job]:
        """Retrieve job by ID"""
        job_key = f"{self.job_prefix}{job_id}"
        job_data = self.redis_client.get(job_key)
        
        if not job_data:
            return None
        
        return Job.model_validate_json(job_data)
    
    async def update_job(self, job: Job) -> Job:
        """Update job data"""
        job_key = f"{self.job_prefix}{job.id}"
        job_data = job.model_dump_json()
        self.redis_client.set(job_key, job_data)
        return job
    
    async def update_job_status(
        self, 
        job_id: str, 
        status: JobStatus, 
        current_stage: Optional[ProcessingStage] = None,
        progress_percentage: Optional[float] = None,
        error_message: Optional[str] = None
    ) -> Optional[Job]:
        """Update job status and progress"""
        job = await self.get_job(job_id)
        if not job:
            return None
        
        job.status = status
        if current_stage:
            job.current_stage = current_stage
        if progress_percentage is not None:
            job.progress_percentage = progress_percentage
        if error_message:
            job.error_message = error_message
        
        if status == JobStatus.COMPLETED:
            job.completed_at = datetime.utcnow()
        
        return await self.update_job(job)
    
    async def set_job_output_path(self, job_id: str, output_path: str) -> Optional[Job]:
        """Set the output file path for completed job"""
        job = await self.get_job(job_id)
        if not job:
            return None
        
        job.output_file_path = output_path
        return await self.update_job(job)
    
    async def get_next_job(self) -> Optional[str]:
        """Get next job ID from the queue"""
        job_id = self.redis_client.rpop(self.job_queue)
        return job_id
    
    async def get_job_queue_length(self) -> int:
        """Get current queue length"""
        return self.redis_client.llen(self.job_queue)
    
    async def delete_job(self, job_id: str) -> bool:
        """Delete job data"""
        job_key = f"{self.job_prefix}{job_id}"
        result = self.redis_client.delete(job_key)
        return result > 0
    
    async def cleanup_old_jobs(self, days: int = 7) -> int:
        """Clean up jobs older than specified days"""
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        deleted_count = 0
        
        # Get all job keys
        job_keys = self.redis_client.keys(f"{self.job_prefix}*")
        
        for job_key in job_keys:
            job_data = self.redis_client.get(job_key)
            if job_data:
                try:
                    job = Job.model_validate_json(job_data)
                    if job.created_at < cutoff_date:
                        self.redis_client.delete(job_key)
                        deleted_count += 1
                except Exception:
                    # If job data is corrupted, delete it
                    self.redis_client.delete(job_key)
                    deleted_count += 1
        
        return deleted_count
    
    async def get_job_statistics(self) -> Dict[str, Any]:
        """Get job processing statistics"""
        job_keys = self.redis_client.keys(f"{self.job_prefix}*")
        
        stats = {
            "total_jobs": len(job_keys),
            "pending": 0,
            "processing": 0,
            "completed": 0,
            "failed": 0,
            "queue_length": await self.get_job_queue_length()
        }
        
        for job_key in job_keys:
            job_data = self.redis_client.get(job_key)
            if job_data:
                try:
                    job = Job.model_validate_json(job_data)
                    stats[job.status.value] += 1
                except Exception:
                    continue
        
        return stats