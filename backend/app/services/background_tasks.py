import asyncio
import logging
from typing import Optional

from app.services.processing_pipeline import ProcessingPipeline
from app.services.job_manager import JobManager

logger = logging.getLogger(__name__)

class BackgroundTaskManager:
    def __init__(self):
        self.pipeline = ProcessingPipeline()
        self.job_manager = JobManager()
        self.is_running = False
    
    async def start_processing_loop(self):
        """Start the background job processing loop"""
        self.is_running = True
        logger.info("Starting background job processing loop")
        
        while self.is_running:
            try:
                # Get next job from queue
                job_id = await self.job_manager.get_next_job()
                
                if job_id:
                    logger.info(f"Processing job: {job_id}")
                    await self.pipeline.process_job(job_id)
                    
                    # Clean up temporary files after processing
                    await self.pipeline.cleanup_job_files(job_id)
                else:
                    # No jobs in queue, wait before checking again
                    await asyncio.sleep(5)
                    
            except Exception as e:
                logger.error(f"Error in processing loop: {str(e)}")
                await asyncio.sleep(10)  # Wait longer on error
    
    def stop_processing_loop(self):
        """Stop the background processing loop"""
        self.is_running = False
        logger.info("Stopping background job processing loop")
    
    async def get_pipeline_status(self):
        """Get pipeline status"""
        return await self.pipeline.get_pipeline_status()
    
    async def cancel_job(self, job_id: str) -> bool:
        """Cancel a job"""
        return await self.pipeline.cancel_job(job_id)

# Global instance
background_task_manager = BackgroundTaskManager()