import pytest
import redis
from unittest.mock import Mock, patch
from datetime import datetime

from app.services.job_manager import JobManager
from app.models.job import Job, JobStatus, ProcessingStage, TargetLanguage

@pytest.fixture
def mock_redis():
    """Mock Redis client"""
    return Mock(spec=redis.Redis)

@pytest.fixture
def job_manager(mock_redis):
    """Create JobManager with mocked Redis"""
    with patch('app.services.job_manager.redis.from_url', return_value=mock_redis):
        return JobManager()

@pytest.fixture
def sample_job():
    """Create sample job for testing"""
    return Job(
        id="test-job-123",
        video_file_path="/tmp/test_video.mp4",
        target_language=TargetLanguage.HINDI
    )

class TestJobManager:
    
    @pytest.mark.asyncio
    async def test_create_job(self, job_manager, mock_redis, sample_job):
        """Test job creation"""
        mock_redis.set.return_value = True
        mock_redis.lpush.return_value = 1
        
        result = await job_manager.create_job(sample_job)
        
        assert result.id == sample_job.id
        mock_redis.set.assert_called_once()
        mock_redis.lpush.assert_called_once_with("job_queue", sample_job.id)
    
    @pytest.mark.asyncio
    async def test_get_job_exists(self, job_manager, mock_redis, sample_job):
        """Test retrieving existing job"""
        mock_redis.get.return_value = sample_job.model_dump_json()
        
        result = await job_manager.get_job("test-job-123")
        
        assert result is not None
        assert result.id == "test-job-123"
        mock_redis.get.assert_called_once_with("job:test-job-123")
    
    @pytest.mark.asyncio
    async def test_get_job_not_exists(self, job_manager, mock_redis):
        """Test retrieving non-existent job"""
        mock_redis.get.return_value = None
        
        result = await job_manager.get_job("non-existent")
        
        assert result is None
    
    @pytest.mark.asyncio
    async def test_update_job_status(self, job_manager, mock_redis, sample_job):
        """Test updating job status"""
        mock_redis.get.return_value = sample_job.model_dump_json()
        mock_redis.set.return_value = True
        
        result = await job_manager.update_job_status(
            "test-job-123",
            JobStatus.PROCESSING,
            ProcessingStage.AUDIO_EXTRACTION,
            25.0
        )
        
        assert result is not None
        assert result.status == JobStatus.PROCESSING
        assert result.current_stage == ProcessingStage.AUDIO_EXTRACTION
        assert result.progress_percentage == 25.0
    
    @pytest.mark.asyncio
    async def test_get_next_job(self, job_manager, mock_redis):
        """Test getting next job from queue"""
        mock_redis.rpop.return_value = "test-job-123"
        
        result = await job_manager.get_next_job()
        
        assert result == "test-job-123"
        mock_redis.rpop.assert_called_once_with("job_queue")
    
    @pytest.mark.asyncio
    async def test_get_job_queue_length(self, job_manager, mock_redis):
        """Test getting queue length"""
        mock_redis.llen.return_value = 5
        
        result = await job_manager.get_job_queue_length()
        
        assert result == 5
        mock_redis.llen.assert_called_once_with("job_queue")
    
    @pytest.mark.asyncio
    async def test_delete_job(self, job_manager, mock_redis):
        """Test job deletion"""
        mock_redis.delete.return_value = 1
        
        result = await job_manager.delete_job("test-job-123")
        
        assert result is True
        mock_redis.delete.assert_called_once_with("job:test-job-123")