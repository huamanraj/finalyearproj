import asyncio
import logging
import time
from typing import Optional, Dict, Any, List
from pathlib import Path

from app.models.job import Job, JobStatus, ProcessingStage, TranscriptionSegment
from app.services.job_manager import JobManager
from app.services.file_manager import FileManager
from app.services.audio_extraction import AudioExtractionService
from app.services.speech_recognition import SpeechRecognitionService
from app.services.translation import TranslationService
from app.services.text_to_speech import TextToSpeechService
from app.services.video_merge import VideoMergeService
from app.core.exceptions import VideoProcessingException

logger = logging.getLogger(__name__)

class ProcessingPipeline:
    def __init__(self):
        self.job_manager = JobManager()
        self.file_manager = FileManager()
        self.audio_extraction = AudioExtractionService()
        self.speech_recognition = SpeechRecognitionService()
        self.translation = TranslationService()
        self.text_to_speech = TextToSpeechService()
        self.video_merge = VideoMergeService()
        
        # Pipeline stage configurations
        self.stage_progress = {
            ProcessingStage.AUDIO_EXTRACTION: 20.0,
            ProcessingStage.SPEECH_RECOGNITION: 40.0,
            ProcessingStage.TRANSLATION: 60.0,
            ProcessingStage.TEXT_TO_SPEECH: 80.0,
            ProcessingStage.VIDEO_MERGE: 100.0
        }
    
    async def process_job(self, job_id: str) -> bool:
        """Process a complete job through the entire pipeline"""
        try:
            logger.info(f"Starting pipeline processing for job: {job_id}")
            
            # Get job details
            job = await self.job_manager.get_job(job_id)
            if not job:
                logger.error(f"Job {job_id} not found")
                return False
            
            # Update job status to processing
            await self.job_manager.update_job_status(
                job_id, 
                JobStatus.PROCESSING,
                ProcessingStage.AUDIO_EXTRACTION,
                0.0
            )
            
            # Execute pipeline stages
            success = await self._execute_pipeline_stages(job)
            
            if success:
                # Mark job as completed
                await self.job_manager.update_job_status(
                    job_id,
                    JobStatus.COMPLETED,
                    ProcessingStage.VIDEO_MERGE,
                    100.0
                )
                logger.info(f"Job {job_id} completed successfully")
            else:
                # Mark job as failed
                await self.job_manager.update_job_status(
                    job_id,
                    JobStatus.FAILED,
                    error_message="Pipeline processing failed"
                )
                logger.error(f"Job {job_id} failed")
            
            return success
            
        except Exception as e:
            error_msg = f"Error processing job {job_id}: {str(e)}"
            logger.error(error_msg)
            
            # Update job status to failed
            await self.job_manager.update_job_status(
                job_id,
                JobStatus.FAILED,
                error_message=error_msg
            )
            
            return False
    
    async def _execute_pipeline_stages(self, job: Job) -> bool:
        """Execute all pipeline stages sequentially"""
        try:
            # Stage 1: Audio Extraction
            success = await self._stage_audio_extraction(job)
            if not success:
                return False
            
            # Stage 2: Speech Recognition
            success = await self._stage_speech_recognition(job)
            if not success:
                return False
            
            # Stage 3: Translation
            success = await self._stage_translation(job)
            if not success:
                return False
            
            # Stage 4: Text-to-Speech
            success = await self._stage_text_to_speech(job)
            if not success:
                return False
            
            # Stage 5: Video Merge
            success = await self._stage_video_merge(job)
            if not success:
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error in pipeline stages: {str(e)}")
            return False
    
    async def _stage_audio_extraction(self, job: Job) -> bool:
        """Execute audio extraction stage"""
        try:
            logger.info(f"Job {job.id}: Starting audio extraction")
            
            # Update progress
            await self.job_manager.update_job_status(
                job.id,
                JobStatus.PROCESSING,
                ProcessingStage.AUDIO_EXTRACTION,
                5.0
            )
            
            # Get file paths
            audio_path = self.file_manager.get_audio_file_path(job.id)
            
            # Extract audio from video
            audio_metadata = self.audio_extraction.extract_audio(
                job.video_file_path,
                audio_path
            )
            
            # Update job with audio metadata
            job.audio_metadata = audio_metadata
            await self.job_manager.update_job(job)
            
            # Update progress
            await self.job_manager.update_job_status(
                job.id,
                JobStatus.PROCESSING,
                ProcessingStage.AUDIO_EXTRACTION,
                self.stage_progress[ProcessingStage.AUDIO_EXTRACTION]
            )
            
            logger.info(f"Job {job.id}: Audio extraction completed")
            return True
            
        except Exception as e:
            error_msg = f"Audio extraction failed: {str(e)}"
            logger.error(f"Job {job.id}: {error_msg}")
            await self.job_manager.update_job_status(
                job.id,
                JobStatus.FAILED,
                error_message=error_msg
            )
            return False
    
    async def _stage_speech_recognition(self, job: Job) -> bool:
        """Execute speech recognition stage"""
        try:
            logger.info(f"Job {job.id}: Starting speech recognition")
            
            # Update progress
            await self.job_manager.update_job_status(
                job.id,
                JobStatus.PROCESSING,
                ProcessingStage.SPEECH_RECOGNITION,
                25.0
            )
            
            # Get audio file path
            audio_path = self.file_manager.get_audio_file_path(job.id)
            
            # Transcribe audio to text
            transcription_result = self.speech_recognition.transcribe_audio(audio_path)
            
            # Update job with transcription result
            job.transcription_result = transcription_result
            await self.job_manager.update_job(job)
            
            # Update progress
            await self.job_manager.update_job_status(
                job.id,
                JobStatus.PROCESSING,
                ProcessingStage.SPEECH_RECOGNITION,
                self.stage_progress[ProcessingStage.SPEECH_RECOGNITION]
            )
            
            logger.info(f"Job {job.id}: Speech recognition completed")
            return True
            
        except Exception as e:
            error_msg = f"Speech recognition failed: {str(e)}"
            logger.error(f"Job {job.id}: {error_msg}")
            await self.job_manager.update_job_status(
                job.id,
                JobStatus.FAILED,
                error_message=error_msg
            )
            return False
    
    async def _stage_translation(self, job: Job) -> bool:
        """Execute translation stage"""
        try:
            logger.info(f"Job {job.id}: Starting translation to {job.target_language.value}")
            
            # Update progress
            await self.job_manager.update_job_status(
                job.id,
                JobStatus.PROCESSING,
                ProcessingStage.TRANSLATION,
                45.0
            )
            
            # Get transcribed text
            if not job.transcription_result or not job.transcription_result.text:
                raise VideoProcessingException("No transcription text available for translation")
            
            # Translate text
            translation_result = self.translation.translate_text(
                job.transcription_result.text,
                job.target_language
            )
            
            # Update job with translation result
            job.translation_result = translation_result
            await self.job_manager.update_job(job)
            
            # Update progress
            await self.job_manager.update_job_status(
                job.id,
                JobStatus.PROCESSING,
                ProcessingStage.TRANSLATION,
                self.stage_progress[ProcessingStage.TRANSLATION]
            )
            
            logger.info(f"Job {job.id}: Translation completed")
            return True
            
        except Exception as e:
            error_msg = f"Translation failed: {str(e)}"
            logger.error(f"Job {job.id}: {error_msg}")
            await self.job_manager.update_job_status(
                job.id,
                JobStatus.FAILED,
                error_message=error_msg
            )
            return False
    
    async def _stage_text_to_speech(self, job: Job) -> bool:
        """Execute text-to-speech stage"""
        try:
            logger.info(f"Job {job.id}: Starting text-to-speech synthesis")
            
            # Update progress
            await self.job_manager.update_job_status(
                job.id,
                JobStatus.PROCESSING,
                ProcessingStage.TEXT_TO_SPEECH,
                65.0
            )
            
            # Get translated text
            if not job.translation_result or not job.translation_result.translated_text:
                raise VideoProcessingException("No translated text available for TTS")
            
            # Get target duration from original audio
            target_duration = job.audio_metadata.duration if job.audio_metadata else None
            
            # Synthesize speech
            if target_duration and job.transcription_result and job.transcription_result.segments:
                # Use segment-based synthesis for better timing
                segments_data = [
                    {
                        "text": segment.text,
                        "start": segment.start,
                        "end": segment.end
                    }
                    for segment in job.transcription_result.segments
                ]
                
                # Translate each segment
                translated_segments = []
                for segment_data in segments_data:
                    segment_translation = self.translation.translate_text(
                        segment_data["text"],
                        job.target_language
                    )
                    translated_segments.append({
                        "text": segment_translation.translated_text,
                        "start": segment_data["start"],
                        "end": segment_data["end"]
                    })
                
                # Synthesize with timing
                audio_file = self.text_to_speech.synthesize_segments(
                    translated_segments,
                    job.target_language
                )
            else:
                # Simple synthesis with duration matching
                if target_duration:
                    audio_file = self.text_to_speech.synthesize_with_timing(
                        job.translation_result.translated_text,
                        job.target_language,
                        target_duration
                    )
                else:
                    audio_file = self.text_to_speech.synthesize_speech(
                        job.translation_result.translated_text,
                        job.target_language
                    )
            
            # Save synthesized audio
            synthesized_audio_path = self.file_manager.get_translated_audio_path(
                job.id,
                job.target_language.value
            )
            audio_file.save(synthesized_audio_path)
            
            # Update progress
            await self.job_manager.update_job_status(
                job.id,
                JobStatus.PROCESSING,
                ProcessingStage.TEXT_TO_SPEECH,
                self.stage_progress[ProcessingStage.TEXT_TO_SPEECH]
            )
            
            logger.info(f"Job {job.id}: Text-to-speech synthesis completed")
            return True
            
        except Exception as e:
            error_msg = f"Text-to-speech synthesis failed: {str(e)}"
            logger.error(f"Job {job.id}: {error_msg}")
            await self.job_manager.update_job_status(
                job.id,
                JobStatus.FAILED,
                error_message=error_msg
            )
            return False
    
    async def _stage_video_merge(self, job: Job) -> bool:
        """Execute video merge stage"""
        try:
            logger.info(f"Job {job.id}: Starting video merge")
            
            # Update progress
            await self.job_manager.update_job_status(
                job.id,
                JobStatus.PROCESSING,
                ProcessingStage.VIDEO_MERGE,
                85.0
            )
            
            # Get file paths
            synthesized_audio_path = self.file_manager.get_translated_audio_path(
                job.id,
                job.target_language.value
            )
            output_video_path = self.file_manager.get_output_video_path(
                job.id,
                job.target_language.value
            )
            
            # Merge video with new audio
            final_video_path = self.video_merge.merge_audio_video(
                job.video_file_path,
                synthesized_audio_path,
                output_video_path
            )
            
            # Preserve original video metadata
            try:
                self.video_merge.preserve_video_metadata(
                    job.video_file_path,
                    final_video_path
                )
            except Exception as e:
                logger.warning(f"Failed to preserve metadata: {str(e)}")
            
            # Update job with output path
            await self.job_manager.set_job_output_path(job.id, final_video_path)
            
            # Update progress
            await self.job_manager.update_job_status(
                job.id,
                JobStatus.PROCESSING,
                ProcessingStage.VIDEO_MERGE,
                self.stage_progress[ProcessingStage.VIDEO_MERGE]
            )
            
            logger.info(f"Job {job.id}: Video merge completed")
            return True
            
        except Exception as e:
            error_msg = f"Video merge failed: {str(e)}"
            logger.error(f"Job {job.id}: {error_msg}")
            await self.job_manager.update_job_status(
                job.id,
                JobStatus.FAILED,
                error_message=error_msg
            )
            return False
    
    async def cleanup_job_files(self, job_id: str):
        """Clean up temporary files for a job"""
        try:
            logger.info(f"Cleaning up files for job: {job_id}")
            
            # Get job to check if it's completed
            job = await self.job_manager.get_job(job_id)
            if job and job.status == JobStatus.COMPLETED:
                # Only clean up temp files, keep the output
                self.file_manager.cleanup_job_files(job_id)
                logger.info(f"Temporary files cleaned up for job: {job_id}")
            else:
                # Clean up all files for failed/cancelled jobs
                self.file_manager.cleanup_job_files(job_id)
                logger.info(f"All files cleaned up for job: {job_id}")
                
        except Exception as e:
            logger.error(f"Error cleaning up files for job {job_id}: {str(e)}")
    
    async def get_pipeline_status(self) -> Dict[str, Any]:
        """Get overall pipeline status and statistics"""
        try:
            job_stats = await self.job_manager.get_job_statistics()
            
            # Add service-specific information
            pipeline_status = {
                "job_statistics": job_stats,
                "services": {
                    "audio_extraction": {"status": "ready"},
                    "speech_recognition": {
                        "status": "ready",
                        "model_info": self.speech_recognition.get_model_info()
                    },
                    "translation": {
                        "status": "ready",
                        "model_info": self.translation.get_model_info()
                    },
                    "text_to_speech": {
                        "status": "ready",
                        "model_info": self.text_to_speech.get_model_info()
                    },
                    "video_merge": {"status": "ready"}
                },
                "pipeline_stages": list(self.stage_progress.keys())
            }
            
            return pipeline_status
            
        except Exception as e:
            logger.error(f"Error getting pipeline status: {str(e)}")
            return {"error": str(e)}
    
    async def cancel_job(self, job_id: str) -> bool:
        """Cancel a running job"""
        try:
            logger.info(f"Cancelling job: {job_id}")
            
            # Update job status to failed with cancellation message
            await self.job_manager.update_job_status(
                job_id,
                JobStatus.FAILED,
                error_message="Job cancelled by user"
            )
            
            # Clean up files
            await self.cleanup_job_files(job_id)
            
            logger.info(f"Job {job_id} cancelled successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error cancelling job {job_id}: {str(e)}")
            return False