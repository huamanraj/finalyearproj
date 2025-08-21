import ffmpeg
import os
import logging
from typing import Optional
from pathlib import Path

from app.models.job import AudioMetadata
from app.core.exceptions import VideoProcessingException, FileValidationException

logger = logging.getLogger(__name__)

class AudioExtractionService:
    def __init__(self):
        self.supported_formats = ['mp4', 'avi', 'mov', 'mkv', 'webm', 'flv']
        self.output_format = 'wav'
        self.sample_rate = 16000  # 16kHz for Whisper compatibility
        self.channels = 1  # Mono for better speech recognition
    
    def validate_video_format(self, file_path: str) -> bool:
        """Validate if video file format is supported"""
        if not os.path.exists(file_path):
            raise FileValidationException(f"Video file not found: {file_path}")
        
        try:
            # Use ffprobe to check if file is a valid video
            probe = ffmpeg.probe(file_path)
            
            # Check if file has video stream
            video_streams = [s for s in probe['streams'] if s['codec_type'] == 'video']
            if not video_streams:
                raise FileValidationException("File does not contain video stream")
            
            return True
            
        except ffmpeg.Error as e:
            logger.error(f"FFmpeg validation error for {file_path}: {str(e)}")
            raise FileValidationException(f"Invalid video file: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error validating {file_path}: {str(e)}")
            raise VideoProcessingException(f"Failed to validate video file: {str(e)}")
    
    def extract_audio(self, video_path: str, output_path: str) -> AudioMetadata:
        """Extract audio from video file using FFmpeg"""
        try:
            # Validate input video
            self.validate_video_format(video_path)
            
            # Create output directory if it doesn't exist
            output_dir = Path(output_path).parent
            output_dir.mkdir(parents=True, exist_ok=True)
            
            logger.info(f"Extracting audio from {video_path} to {output_path}")
            
            # Extract audio using ffmpeg-python
            stream = ffmpeg.input(video_path)
            audio = stream.audio
            
            # Configure audio output settings
            out = ffmpeg.output(
                audio,
                output_path,
                acodec='pcm_s16le',  # 16-bit PCM for compatibility
                ac=self.channels,    # Mono
                ar=self.sample_rate, # 16kHz sample rate
                format=self.output_format
            )
            
            # Run the extraction
            ffmpeg.run(out, overwrite_output=True, quiet=True)
            
            # Verify output file was created
            if not os.path.exists(output_path):
                raise VideoProcessingException("Audio extraction failed - output file not created")
            
            # Get audio metadata
            metadata = self.get_audio_properties(output_path)
            
            logger.info(f"Audio extraction completed: {output_path}")
            return metadata
            
        except ffmpeg.Error as e:
            error_msg = f"FFmpeg error during audio extraction: {str(e)}"
            logger.error(error_msg)
            raise VideoProcessingException(error_msg)
        except Exception as e:
            error_msg = f"Unexpected error during audio extraction: {str(e)}"
            logger.error(error_msg)
            raise VideoProcessingException(error_msg)
    
    def get_audio_properties(self, audio_path: str) -> AudioMetadata:
        """Get audio file properties using FFprobe"""
        try:
            probe = ffmpeg.probe(audio_path)
            
            # Get audio stream info
            audio_stream = next(
                (s for s in probe['streams'] if s['codec_type'] == 'audio'),
                None
            )
            
            if not audio_stream:
                raise VideoProcessingException("No audio stream found in extracted file")
            
            # Extract metadata
            duration = float(probe['format']['duration'])
            sample_rate = int(audio_stream['sample_rate'])
            channels = int(audio_stream['channels'])
            format_name = audio_stream['codec_name']
            bitrate = int(audio_stream.get('bit_rate', 0))
            file_size = int(probe['format']['size'])
            
            return AudioMetadata(
                duration=duration,
                sample_rate=sample_rate,
                channels=channels,
                format=format_name,
                bitrate=bitrate,
                file_size=file_size
            )
            
        except ffmpeg.Error as e:
            error_msg = f"FFprobe error getting audio properties: {str(e)}"
            logger.error(error_msg)
            raise VideoProcessingException(error_msg)
        except Exception as e:
            error_msg = f"Error getting audio properties: {str(e)}"
            logger.error(error_msg)
            raise VideoProcessingException(error_msg)
    
    def get_video_duration(self, video_path: str) -> float:
        """Get video duration in seconds"""
        try:
            probe = ffmpeg.probe(video_path)
            return float(probe['format']['duration'])
        except Exception as e:
            logger.error(f"Error getting video duration: {str(e)}")
            return 0.0
    
    def check_audio_stream_exists(self, video_path: str) -> bool:
        """Check if video file has audio stream"""
        try:
            probe = ffmpeg.probe(video_path)
            audio_streams = [s for s in probe['streams'] if s['codec_type'] == 'audio']
            return len(audio_streams) > 0
        except Exception as e:
            logger.error(f"Error checking audio stream: {str(e)}")
            return False
    
    def extract_audio_segment(
        self, 
        video_path: str, 
        output_path: str, 
        start_time: float, 
        duration: float
    ) -> AudioMetadata:
        """Extract audio segment from specific time range"""
        try:
            logger.info(f"Extracting audio segment from {start_time}s for {duration}s")
            
            # Create output directory if it doesn't exist
            output_dir = Path(output_path).parent
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Extract audio segment
            stream = ffmpeg.input(video_path, ss=start_time, t=duration)
            audio = stream.audio
            
            out = ffmpeg.output(
                audio,
                output_path,
                acodec='pcm_s16le',
                ac=self.channels,
                ar=self.sample_rate,
                format=self.output_format
            )
            
            ffmpeg.run(out, overwrite_output=True, quiet=True)
            
            # Get metadata for the segment
            return self.get_audio_properties(output_path)
            
        except Exception as e:
            error_msg = f"Error extracting audio segment: {str(e)}"
            logger.error(error_msg)
            raise VideoProcessingException(error_msg)