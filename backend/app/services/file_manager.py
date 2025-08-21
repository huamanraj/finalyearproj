import os
import uuid
import aiofiles
from pathlib import Path
from typing import Optional
from fastapi import UploadFile
import ffmpeg

from app.core.config import settings
from app.core.exceptions import FileValidationException
from app.models.job import AudioMetadata

class FileManager:
    def __init__(self):
        self.temp_files_path = Path(settings.TEMP_FILES_PATH)
        self.output_files_path = Path(settings.OUTPUT_FILES_PATH)
        self.models_path = Path(settings.MODELS_PATH)
        
        # Create directories if they don't exist
        self.temp_files_path.mkdir(parents=True, exist_ok=True)
        self.output_files_path.mkdir(parents=True, exist_ok=True)
        self.models_path.mkdir(parents=True, exist_ok=True)
    
    async def validate_video_file(self, file: UploadFile) -> None:
        """Validate uploaded video file"""
        # Check file size
        if file.size and file.size > settings.MAX_FILE_SIZE_MB * 1024 * 1024:
            raise FileValidationException(
                f"File size exceeds maximum allowed size of {settings.MAX_FILE_SIZE_MB}MB"
            )
        
        # Check file extension
        if not file.filename:
            raise FileValidationException("No filename provided")
        
        file_extension = file.filename.split('.')[-1].lower()
        if file_extension not in settings.ALLOWED_VIDEO_FORMATS:
            raise FileValidationException(
                f"File format '{file_extension}' not supported. "
                f"Allowed formats: {', '.join(settings.ALLOWED_VIDEO_FORMATS)}"
            )
    
    async def save_uploaded_file(self, file: UploadFile, job_id: str) -> str:
        """Save uploaded file to temporary storage"""
        file_extension = file.filename.split('.')[-1].lower()
        filename = f"{job_id}_input.{file_extension}"
        file_path = self.temp_files_path / filename
        
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        return str(file_path)
    
    def get_audio_file_path(self, job_id: str) -> str:
        """Get path for extracted audio file"""
        return str(self.temp_files_path / f"{job_id}_audio.wav")
    
    def get_translated_audio_path(self, job_id: str, language: str) -> str:
        """Get path for synthesized audio file"""
        return str(self.temp_files_path / f"{job_id}_audio_{language}.wav")
    
    def get_output_video_path(self, job_id: str, language: str) -> str:
        """Get path for final output video"""
        return str(self.output_files_path / f"{job_id}_dubbed_{language}.mp4")
    
    def get_file_metadata(self, file_path: str) -> dict:
        """Extract file metadata using ffmpeg"""
        try:
            probe = ffmpeg.probe(file_path)
            video_info = next(s for s in probe['streams'] if s['codec_type'] == 'video')
            audio_info = next((s for s in probe['streams'] if s['codec_type'] == 'audio'), None)
            
            metadata = {
                'duration': float(probe['format']['duration']),
                'size': int(probe['format']['size']),
                'format': probe['format']['format_name'],
                'video': {
                    'codec': video_info['codec_name'],
                    'width': video_info['width'],
                    'height': video_info['height'],
                    'fps': eval(video_info['r_frame_rate'])
                }
            }
            
            if audio_info:
                metadata['audio'] = {
                    'codec': audio_info['codec_name'],
                    'sample_rate': int(audio_info['sample_rate']),
                    'channels': audio_info['channels']
                }
            
            return metadata
        except Exception as e:
            raise FileValidationException(f"Failed to extract file metadata: {str(e)}")
    
    def get_audio_metadata(self, audio_path: str) -> AudioMetadata:
        """Extract audio metadata"""
        try:
            probe = ffmpeg.probe(audio_path)
            audio_info = next(s for s in probe['streams'] if s['codec_type'] == 'audio')
            
            return AudioMetadata(
                duration=float(probe['format']['duration']),
                sample_rate=int(audio_info['sample_rate']),
                channels=audio_info['channels'],
                format=audio_info['codec_name'],
                bitrate=int(audio_info.get('bit_rate', 0)),
                file_size=int(probe['format']['size'])
            )
        except Exception as e:
            raise FileValidationException(f"Failed to extract audio metadata: {str(e)}")
    
    def cleanup_job_files(self, job_id: str) -> None:
        """Clean up temporary files for a job"""
        patterns = [
            f"{job_id}_input.*",
            f"{job_id}_audio.*",
            f"{job_id}_*.txt",  # transcription/translation files
        ]
        
        for pattern in patterns:
            for file_path in self.temp_files_path.glob(pattern):
                try:
                    file_path.unlink()
                except Exception:
                    pass  # Ignore cleanup errors
    
    def file_exists(self, file_path: str) -> bool:
        """Check if file exists"""
        return Path(file_path).exists()
    
    def get_file_size(self, file_path: str) -> int:
        """Get file size in bytes"""
        return Path(file_path).stat().st_size if self.file_exists(file_path) else 0