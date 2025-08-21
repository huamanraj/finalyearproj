import ffmpeg
import os
import logging
import shutil
from typing import Optional, Dict, Any
from pathlib import Path

from app.core.exceptions import VideoProcessingException, FileValidationException

logger = logging.getLogger(__name__)

class VideoMergeService:
    def __init__(self):
        self.supported_video_formats = ['mp4', 'avi', 'mov', 'mkv', 'webm']
        self.supported_audio_formats = ['wav', 'mp3', 'aac', 'flac']
        self.output_format = 'mp4'
        self.video_codec = 'libx264'
        self.audio_codec = 'aac'
    
    def merge_audio_video(self, video_path: str, audio_path: str, output_path: str) -> str:
        """Merge audio and video files using FFmpeg"""
        try:
            # Validate input files
            self._validate_input_files(video_path, audio_path)
            
            # Validate merge compatibility
            self.validate_merge_compatibility(video_path, audio_path)
            
            logger.info(f"Merging video {video_path} with audio {audio_path}")
            
            # Create output directory if it doesn't exist
            output_dir = Path(output_path).parent
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Get video and audio streams
            video_input = ffmpeg.input(video_path)
            audio_input = ffmpeg.input(audio_path)
            
            # Configure output with video from first input and audio from second
            output = ffmpeg.output(
                video_input['v'],  # Video stream from video file
                audio_input['a'],  # Audio stream from audio file
                output_path,
                vcodec=self.video_codec,  # Video codec
                acodec=self.audio_codec,  # Audio codec
                video_bitrate='2M',       # Video bitrate
                audio_bitrate='128k',     # Audio bitrate
                strict='experimental'     # Allow experimental codecs if needed
            )
            
            # Run the merge operation
            ffmpeg.run(output, overwrite_output=True, quiet=True)
            
            # Verify output file was created
            if not os.path.exists(output_path):
                raise VideoProcessingException("Video merge failed - output file not created")
            
            # Verify output file is valid
            self._verify_output_file(output_path)
            
            logger.info(f"Video merge completed successfully: {output_path}")
            return output_path
            
        except ffmpeg.Error as e:
            error_msg = f"FFmpeg error during video merge: {str(e)}"
            logger.error(error_msg)
            raise VideoProcessingException(error_msg)
        except Exception as e:
            error_msg = f"Unexpected error during video merge: {str(e)}"
            logger.error(error_msg)
            raise VideoProcessingException(error_msg)
    
    def _validate_input_files(self, video_path: str, audio_path: str):
        """Validate input video and audio files"""
        # Check if files exist
        if not os.path.exists(video_path):
            raise FileValidationException(f"Video file not found: {video_path}")
        
        if not os.path.exists(audio_path):
            raise FileValidationException(f"Audio file not found: {audio_path}")
        
        # Check file sizes
        video_size = os.path.getsize(video_path)
        audio_size = os.path.getsize(audio_path)
        
        if video_size == 0:
            raise FileValidationException("Video file is empty")
        
        if audio_size == 0:
            raise FileValidationException("Audio file is empty")
    
    def validate_merge_compatibility(self, video_path: str, audio_path: str) -> bool:
        """Validate that video and audio files are compatible for merging"""
        try:
            # Get video information
            video_probe = ffmpeg.probe(video_path)
            video_info = next(s for s in video_probe['streams'] if s['codec_type'] == 'video')
            video_duration = float(video_probe['format']['duration'])
            
            # Get audio information
            audio_probe = ffmpeg.probe(audio_path)
            audio_info = next(s for s in audio_probe['streams'] if s['codec_type'] == 'audio')
            audio_duration = float(audio_probe['format']['duration'])
            
            # Check duration compatibility (allow some tolerance)
            duration_diff = abs(video_duration - audio_duration)
            max_allowed_diff = max(video_duration * 0.1, 2.0)  # 10% or 2 seconds, whichever is larger
            
            if duration_diff > max_allowed_diff:
                logger.warning(
                    f"Duration mismatch: video={video_duration:.2f}s, audio={audio_duration:.2f}s, "
                    f"diff={duration_diff:.2f}s"
                )
                # Don't fail, just warn - FFmpeg can handle duration mismatches
            
            # Log compatibility info
            logger.info(
                f"Compatibility check passed - Video: {video_duration:.2f}s, Audio: {audio_duration:.2f}s"
            )
            
            return True
            
        except Exception as e:
            error_msg = f"Error checking merge compatibility: {str(e)}"
            logger.error(error_msg)
            raise VideoProcessingException(error_msg)
    
    def _verify_output_file(self, output_path: str):
        """Verify that the output file is valid"""
        try:
            probe = ffmpeg.probe(output_path)
            
            # Check if file has both video and audio streams
            video_streams = [s for s in probe['streams'] if s['codec_type'] == 'video']
            audio_streams = [s for s in probe['streams'] if s['codec_type'] == 'audio']
            
            if not video_streams:
                raise VideoProcessingException("Output file has no video stream")
            
            if not audio_streams:
                raise VideoProcessingException("Output file has no audio stream")
            
            # Check duration
            duration = float(probe['format']['duration'])
            if duration <= 0:
                raise VideoProcessingException("Output file has invalid duration")
            
            logger.info(f"Output file verification passed: {duration:.2f}s duration")
            
        except ffmpeg.Error as e:
            raise VideoProcessingException(f"Output file verification failed: {str(e)}")
    
    def preserve_video_metadata(self, source_path: str, target_path: str) -> None:
        """Preserve video metadata from source to target file"""
        try:
            logger.info(f"Preserving metadata from {source_path} to {target_path}")
            
            # Get source metadata
            source_probe = ffmpeg.probe(source_path)
            source_format = source_probe.get('format', {})
            source_tags = source_format.get('tags', {})
            
            if not source_tags:
                logger.info("No metadata to preserve")
                return
            
            # Create a temporary file for the operation
            temp_path = target_path + '.temp'
            
            # Copy the target file to temp
            shutil.copy2(target_path, temp_path)
            
            # Apply metadata to the original file
            input_stream = ffmpeg.input(temp_path)
            
            # Build metadata arguments
            metadata_args = {}
            for key, value in source_tags.items():
                if key.lower() in ['title', 'artist', 'album', 'date', 'genre', 'comment']:
                    metadata_args[f'metadata:{key}'] = value
            
            if metadata_args:
                output = ffmpeg.output(
                    input_stream,
                    target_path,
                    vcodec='copy',  # Copy video without re-encoding
                    acodec='copy',  # Copy audio without re-encoding
                    **metadata_args
                )
                
                ffmpeg.run(output, overwrite_output=True, quiet=True)
                logger.info(f"Metadata preserved: {list(metadata_args.keys())}")
            
            # Clean up temp file
            if os.path.exists(temp_path):
                os.remove(temp_path)
                
        except Exception as e:
            logger.warning(f"Failed to preserve metadata: {str(e)}")
            # Clean up temp file if it exists
            temp_path = target_path + '.temp'
            if os.path.exists(temp_path):
                os.remove(temp_path)
    
    def merge_with_fade_transition(
        self, 
        video_path: str, 
        audio_path: str, 
        output_path: str,
        fade_duration: float = 0.5
    ) -> str:
        """Merge audio and video with fade in/out transitions"""
        try:
            logger.info(f"Merging with fade transitions (duration: {fade_duration}s)")
            
            # Validate inputs
            self._validate_input_files(video_path, audio_path)
            
            # Create output directory
            output_dir = Path(output_path).parent
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Get video and audio inputs
            video_input = ffmpeg.input(video_path)
            audio_input = ffmpeg.input(audio_path)
            
            # Apply fade in and fade out to audio
            audio_with_fade = audio_input.filter('afade', type='in', duration=fade_duration)
            audio_with_fade = audio_with_fade.filter('afade', type='out', duration=fade_duration)
            
            # Merge video with processed audio
            output = ffmpeg.output(
                video_input['v'],
                audio_with_fade,
                output_path,
                vcodec=self.video_codec,
                acodec=self.audio_codec,
                video_bitrate='2M',
                audio_bitrate='128k'
            )
            
            ffmpeg.run(output, overwrite_output=True, quiet=True)
            
            # Verify output
            self._verify_output_file(output_path)
            
            logger.info(f"Video merge with fade completed: {output_path}")
            return output_path
            
        except Exception as e:
            error_msg = f"Error during fade merge: {str(e)}"
            logger.error(error_msg)
            raise VideoProcessingException(error_msg)
    
    def adjust_audio_volume(
        self, 
        video_path: str, 
        audio_path: str, 
        output_path: str,
        volume_factor: float = 1.0
    ) -> str:
        """Merge audio and video with volume adjustment"""
        try:
            logger.info(f"Merging with volume adjustment (factor: {volume_factor})")
            
            # Validate inputs
            self._validate_input_files(video_path, audio_path)
            
            # Create output directory
            output_dir = Path(output_path).parent
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Get inputs
            video_input = ffmpeg.input(video_path)
            audio_input = ffmpeg.input(audio_path)
            
            # Adjust audio volume
            if volume_factor != 1.0:
                audio_adjusted = audio_input.filter('volume', volume_factor)
            else:
                audio_adjusted = audio_input
            
            # Merge
            output = ffmpeg.output(
                video_input['v'],
                audio_adjusted,
                output_path,
                vcodec=self.video_codec,
                acodec=self.audio_codec,
                video_bitrate='2M',
                audio_bitrate='128k'
            )
            
            ffmpeg.run(output, overwrite_output=True, quiet=True)
            
            # Verify output
            self._verify_output_file(output_path)
            
            logger.info(f"Video merge with volume adjustment completed: {output_path}")
            return output_path
            
        except Exception as e:
            error_msg = f"Error during volume-adjusted merge: {str(e)}"
            logger.error(error_msg)
            raise VideoProcessingException(error_msg)
    
    def get_video_info(self, video_path: str) -> Dict[str, Any]:
        """Get detailed information about video file"""
        try:
            probe = ffmpeg.probe(video_path)
            
            video_stream = next(s for s in probe['streams'] if s['codec_type'] == 'video')
            audio_streams = [s for s in probe['streams'] if s['codec_type'] == 'audio']
            
            info = {
                'duration': float(probe['format']['duration']),
                'size': int(probe['format']['size']),
                'format': probe['format']['format_name'],
                'video': {
                    'codec': video_stream['codec_name'],
                    'width': video_stream['width'],
                    'height': video_stream['height'],
                    'fps': eval(video_stream['r_frame_rate']),
                    'bitrate': int(video_stream.get('bit_rate', 0))
                },
                'audio_streams': len(audio_streams)
            }
            
            if audio_streams:
                audio_stream = audio_streams[0]  # Use first audio stream
                info['audio'] = {
                    'codec': audio_stream['codec_name'],
                    'sample_rate': int(audio_stream['sample_rate']),
                    'channels': audio_stream['channels'],
                    'bitrate': int(audio_stream.get('bit_rate', 0))
                }
            
            return info
            
        except Exception as e:
            error_msg = f"Error getting video info: {str(e)}"
            logger.error(error_msg)
            raise VideoProcessingException(error_msg)
    
    def cleanup_temp_files(self, *file_paths: str):
        """Clean up temporary files"""
        for file_path in file_paths:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    logger.info(f"Cleaned up temp file: {file_path}")
            except Exception as e:
                logger.warning(f"Failed to clean up {file_path}: {str(e)}")