import pytest
from unittest.mock import Mock, patch, AsyncMock
import asyncio

from app.services.processing_pipeline import ProcessingPipeline
from app.models.job import Job, JobStatus, ProcessingStage, TargetLanguage, AudioMetadata, TranscriptionResult, TranslationResult
from app.core.exceptions import VideoProcessingException

@pytest.fixture
def pipeline():
    """Create ProcessingPipeline instance with mocked services"""
    pipeline = ProcessingPipeline()
    
    # Mock all services
    pipeline.job_manager = Mock()
    pipeline.file_manager = Mock()
    pipeline.audio_extraction = Mock()
    pipeline.speech_recognition = Mock()
    pipeline.translation = Mock()
    pipeline.text_to_speech = Mock()
    pipeline.video_merge = Mock()
    
    return pipeline

@pytest.fixture
def sample_job():
    """Create sample job for testing"""
    return Job(
        id="test-job-123",
        video_file_path="/fake/video.mp4",
        target_language=TargetLanguage.HINDI
    )

@pytest.fixture
def sample_audio_metadata():
    """Create sample audio metadata"""
    return AudioMetadata(
        duration=120.5,
        sample_rate=16000,
        channels=1,
        format="wav",
        bitrate=256000,
        file_size=1024000
    )

@pytest.fixture
def sample_transcription_result():
    """Create sample transcription result"""
    return TranscriptionResult(
        text="Hello, this is a test transcription.",
        confidence=0.95,
        segments=[],
        language_detected="en",
        processing_time=5.2
    )

@pytest.fixture
def sample_translation_result():
    """Create sample translation result"""
    return TranslationResult(
        translated_text="नमस्ते, यह एक परीक्षण अनुवाद है।",
        source_language="en",
        target_language="hindi",
        confidence_score=0.92,
        processing_time=3.1
    )

class TestProcessingPipeline:
    
    @pytest.mark.asyncio
    async def test_process_job_success(
        self, 
        pipeline, 
        sample_job,
        sample_audio_metadata,
        sample_transcription_result,
        sample_translation_result
    ):
        """Test successful job processing through entire pipeline"""
        # Setup mocks
        pipeline.job_manager.get_job = AsyncMock(return_value=sample_job)
        pipeline.job_manager.update_job_status = AsyncMock()
        pipeline.job_manager.update_job = AsyncMock()
        pipeline.job_manager.set_job_output_path = AsyncMock()
        
        pipeline.file_manager.get_audio_file_path.return_value = "/fake/audio.wav"
        pipeline.file_manager.get_translated_audio_path.return_value = "/fake/translated.wav"
        pipeline.file_manager.get_output_video_path.return_value = "/fake/output.mp4"
        
        pipeline.audio_extraction.extract_audio.return_value = sample_audio_metadata
        pipeline.speech_recognition.transcribe_audio.return_value = sample_transcription_result
        pipeline.translation.translate_text.return_value = sample_translation_result
        
        mock_audio_file = Mock()
        mock_audio_file.save.return_value = "/fake/translated.wav"
        pipeline.text_to_speech.synthesize_with_timing.return_value = mock_audio_file
        
        pipeline.video_merge.merge_audio_video.return_value = "/fake/output.mp4"
        pipeline.video_merge.preserve_video_metadata = Mock()
        
        # Test processing
        result = await pipeline.process_job("test-job-123")
        
        # Verify result
        assert result is True
        
        # Verify all stages were called
        pipeline.audio_extraction.extract_audio.assert_called_once()
        pipeline.speech_recognition.transcribe_audio.assert_called_once()
        pipeline.translation.translate_text.assert_called_once()
        pipeline.text_to_speech.synthesize_with_timing.assert_called_once()
        pipeline.video_merge.merge_audio_video.assert_called_once()
        
        # Verify job status updates
        assert pipeline.job_manager.update_job_status.call_count >= 5  # At least one per stage
    
    @pytest.mark.asyncio
    async def test_process_job_not_found(self, pipeline):
        """Test processing non-existent job"""
        pipeline.job_manager.get_job = AsyncMock(return_value=None)
        
        result = await pipeline.process_job("non-existent-job")
        
        assert result is False
    
    @pytest.mark.asyncio
    async def test_stage_audio_extraction_success(
        self, 
        pipeline, 
        sample_job, 
        sample_audio_metadata
    ):
        """Test successful audio extraction stage"""
        pipeline.job_manager.update_job_status = AsyncMock()
        pipeline.job_manager.update_job = AsyncMock()
        pipeline.file_manager.get_audio_file_path.return_value = "/fake/audio.wav"
        pipeline.audio_extraction.extract_audio.return_value = sample_audio_metadata
        
        result = await pipeline._stage_audio_extraction(sample_job)
        
        assert result is True
        pipeline.audio_extraction.extract_audio.assert_called_once_with(
            sample_job.video_file_path,
            "/fake/audio.wav"
        )
        assert pipeline.job_manager.update_job_status.call_count >= 2
    
    @pytest.mark.asyncio
    async def test_stage_audio_extraction_failure(self, pipeline, sample_job):
        """Test audio extraction stage failure"""
        pipeline.job_manager.update_job_status = AsyncMock()
        pipeline.file_manager.get_audio_file_path.return_value = "/fake/audio.wav"
        pipeline.audio_extraction.extract_audio.side_effect = Exception("Extraction failed")
        
        result = await pipeline._stage_audio_extraction(sample_job)
        
        assert result is False
        # Should update status to failed
        pipeline.job_manager.update_job_status.assert_called_with(
            sample_job.id,
            JobStatus.FAILED,
            error_message="Audio extraction failed: Extraction failed"
        )
    
    @pytest.mark.asyncio
    async def test_stage_speech_recognition_success(
        self, 
        pipeline, 
        sample_job, 
        sample_transcription_result
    ):
        """Test successful speech recognition stage"""
        pipeline.job_manager.update_job_status = AsyncMock()
        pipeline.job_manager.update_job = AsyncMock()
        pipeline.file_manager.get_audio_file_path.return_value = "/fake/audio.wav"
        pipeline.speech_recognition.transcribe_audio.return_value = sample_transcription_result
        
        result = await pipeline._stage_speech_recognition(sample_job)
        
        assert result is True
        pipeline.speech_recognition.transcribe_audio.assert_called_once_with("/fake/audio.wav")
        assert pipeline.job_manager.update_job_status.call_count >= 2
    
    @pytest.mark.asyncio
    async def test_stage_translation_success(
        self, 
        pipeline, 
        sample_job, 
        sample_transcription_result,
        sample_translation_result
    ):
        """Test successful translation stage"""
        sample_job.transcription_result = sample_transcription_result
        
        pipeline.job_manager.update_job_status = AsyncMock()
        pipeline.job_manager.update_job = AsyncMock()
        pipeline.translation.translate_text.return_value = sample_translation_result
        
        result = await pipeline._stage_translation(sample_job)
        
        assert result is True
        pipeline.translation.translate_text.assert_called_once_with(
            sample_transcription_result.text,
            sample_job.target_language
        )
        assert pipeline.job_manager.update_job_status.call_count >= 2
    
    @pytest.mark.asyncio
    async def test_stage_translation_no_transcription(self, pipeline, sample_job):
        """Test translation stage with no transcription"""
        sample_job.transcription_result = None
        
        pipeline.job_manager.update_job_status = AsyncMock()
        
        result = await pipeline._stage_translation(sample_job)
        
        assert result is False
        # Should update status to failed
        pipeline.job_manager.update_job_status.assert_called_with(
            sample_job.id,
            JobStatus.FAILED,
            error_message="Translation failed: No transcription text available for translation"
        )
    
    @pytest.mark.asyncio
    async def test_stage_text_to_speech_success(
        self, 
        pipeline, 
        sample_job, 
        sample_translation_result,
        sample_audio_metadata
    ):
        """Test successful text-to-speech stage"""
        sample_job.translation_result = sample_translation_result
        sample_job.audio_metadata = sample_audio_metadata
        
        pipeline.job_manager.update_job_status = AsyncMock()
        pipeline.file_manager.get_translated_audio_path.return_value = "/fake/translated.wav"
        
        mock_audio_file = Mock()
        mock_audio_file.save.return_value = "/fake/translated.wav"
        pipeline.text_to_speech.synthesize_with_timing.return_value = mock_audio_file
        
        result = await pipeline._stage_text_to_speech(sample_job)
        
        assert result is True
        pipeline.text_to_speech.synthesize_with_timing.assert_called_once()
        mock_audio_file.save.assert_called_once_with("/fake/translated.wav")
        assert pipeline.job_manager.update_job_status.call_count >= 2
    
    @pytest.mark.asyncio
    async def test_stage_video_merge_success(
        self, 
        pipeline, 
        sample_job
    ):
        """Test successful video merge stage"""
        pipeline.job_manager.update_job_status = AsyncMock()
        pipeline.job_manager.set_job_output_path = AsyncMock()
        
        pipeline.file_manager.get_translated_audio_path.return_value = "/fake/translated.wav"
        pipeline.file_manager.get_output_video_path.return_value = "/fake/output.mp4"
        
        pipeline.video_merge.merge_audio_video.return_value = "/fake/output.mp4"
        pipeline.video_merge.preserve_video_metadata = Mock()
        
        result = await pipeline._stage_video_merge(sample_job)
        
        assert result is True
        pipeline.video_merge.merge_audio_video.assert_called_once()
        pipeline.video_merge.preserve_video_metadata.assert_called_once()
        pipeline.job_manager.set_job_output_path.assert_called_once_with(
            sample_job.id, 
            "/fake/output.mp4"
        )
        assert pipeline.job_manager.update_job_status.call_count >= 2
    
    @pytest.mark.asyncio
    async def test_cleanup_job_files_completed(self, pipeline, sample_job):
        """Test cleanup for completed job"""
        sample_job.status = JobStatus.COMPLETED
        pipeline.job_manager.get_job = AsyncMock(return_value=sample_job)
        pipeline.file_manager.cleanup_job_files = Mock()
        
        await pipeline.cleanup_job_files("test-job-123")
        
        pipeline.file_manager.cleanup_job_files.assert_called_once_with("test-job-123")
    
    @pytest.mark.asyncio
    async def test_cleanup_job_files_failed(self, pipeline, sample_job):
        """Test cleanup for failed job"""
        sample_job.status = JobStatus.FAILED
        pipeline.job_manager.get_job = AsyncMock(return_value=sample_job)
        pipeline.file_manager.cleanup_job_files = Mock()
        
        await pipeline.cleanup_job_files("test-job-123")
        
        pipeline.file_manager.cleanup_job_files.assert_called_once_with("test-job-123")
    
    @pytest.mark.asyncio
    async def test_get_pipeline_status(self, pipeline):
        """Test getting pipeline status"""
        mock_job_stats = {
            "total_jobs": 10,
            "pending": 2,
            "processing": 1,
            "completed": 6,
            "failed": 1
        }
        
        pipeline.job_manager.get_job_statistics = AsyncMock(return_value=mock_job_stats)
        pipeline.speech_recognition.get_model_info.return_value = {"model": "whisper-small"}
        pipeline.translation.get_model_info.return_value = {"model": "indictrans2"}
        pipeline.text_to_speech.get_model_info.return_value = {"model": "indic-tts"}
        
        result = await pipeline.get_pipeline_status()
        
        assert "job_statistics" in result
        assert "services" in result
        assert "pipeline_stages" in result
        assert result["job_statistics"] == mock_job_stats
        assert len(result["services"]) == 5  # All services
    
    @pytest.mark.asyncio
    async def test_cancel_job(self, pipeline):
        """Test job cancellation"""
        pipeline.job_manager.update_job_status = AsyncMock()
        pipeline.cleanup_job_files = AsyncMock()
        
        result = await pipeline.cancel_job("test-job-123")
        
        assert result is True
        pipeline.job_manager.update_job_status.assert_called_once_with(
            "test-job-123",
            JobStatus.FAILED,
            error_message="Job cancelled by user"
        )
        pipeline.cleanup_job_files.assert_called_once_with("test-job-123")