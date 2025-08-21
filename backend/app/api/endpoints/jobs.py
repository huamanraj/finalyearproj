from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.responses import FileResponse
from typing import Dict, Any
import os

from app.models.job import JobResponse, JobStatus
from app.core.exceptions import JobNotFoundException
from app.services.job_manager import JobManager
from app.services.file_manager import FileManager

router = APIRouter()

def get_job_manager() -> JobManager:
    return JobManager()

def get_file_manager() -> FileManager:
    return FileManager()

@router.get("/{job_id}/status", response_model=JobResponse)
async def get_job_status(
    job_id: str,
    job_manager: JobManager = Depends(get_job_manager)
) -> JobResponse:
    """
    Get job status and progress updates
    """
    job = await job_manager.get_job(job_id)
    if not job:
        raise JobNotFoundException(job_id)
    
    return JobResponse(
        id=job.id,
        status=job.status,
        target_language=job.target_language,
        current_stage=job.current_stage,
        progress_percentage=job.progress_percentage,
        created_at=job.created_at,
        completed_at=job.completed_at,
        error_message=job.error_message,
        output_file_path=job.output_file_path
    )

@router.get("/{job_id}/download")
async def download_result(
    job_id: str,
    job_manager: JobManager = Depends(get_job_manager),
    file_manager: FileManager = Depends(get_file_manager)
):
    """
    Download completed dubbed video file
    """
    job = await job_manager.get_job(job_id)
    if not job:
        raise JobNotFoundException(job_id)
    
    if job.status != JobStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Job is not completed. Current status: {job.status}"
        )
    
    if not job.output_file_path or not file_manager.file_exists(job.output_file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Output file not found"
        )
    
    filename = f"dubbed_video_{job.target_language.value}.mp4"
    return FileResponse(
        path=job.output_file_path,
        filename=filename,
        media_type="video/mp4"
    )

@router.get("/statistics")
async def get_job_statistics(
    job_manager: JobManager = Depends(get_job_manager)
) -> Dict[str, Any]:
    """
    Get job processing statistics
    """
    return await job_manager.get_job_statistics()

@router.delete("/{job_id}")
async def delete_job(
    job_id: str,
    job_manager: JobManager = Depends(get_job_manager),
    file_manager: FileManager = Depends(get_file_manager)
) -> Dict[str, str]:
    """
    Delete job and cleanup associated files
    """
    job = await job_manager.get_job(job_id)
    if not job:
        raise JobNotFoundException(job_id)
    
    # Cleanup files
    file_manager.cleanup_job_files(job_id)
    
    # Delete job from Redis
    await job_manager.delete_job(job_id)
    
    return {"message": f"Job {job_id} deleted successfully"}