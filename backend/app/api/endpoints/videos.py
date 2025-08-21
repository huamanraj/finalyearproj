from fastapi import APIRouter, HTTPException, status, UploadFile, File, Form, Depends
from typing import Dict, Any
import os
import uuid
import aiofiles
from pathlib import Path

from app.models.job import JobCreate, JobResponse, Job, TargetLanguage
from app.core.config import settings
from app.core.exceptions import FileValidationException
from app.services.file_manager import FileManager
from app.services.job_manager import JobManager

router = APIRouter()

def get_file_manager() -> FileManager:
    return FileManager()

def get_job_manager() -> JobManager:
    return JobManager()

@router.post("/upload", response_model=JobResponse)
async def upload_video(
    file: UploadFile = File(...),
    target_language: TargetLanguage = Form(...),
    file_manager: FileManager = Depends(get_file_manager),
    job_manager: JobManager = Depends(get_job_manager)
) -> JobResponse:
    """
    Upload video file and initiate processing
    """
    # Validate file
    await file_manager.validate_video_file(file)
    
    # Save uploaded file
    job_id = str(uuid.uuid4())
    file_path = await file_manager.save_uploaded_file(file, job_id)
    
    # Create job
    job = Job(
        id=job_id,
        video_file_path=file_path,
        target_language=target_language
    )
    
    # Store job in Redis
    job = await job_manager.create_job(job)
    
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