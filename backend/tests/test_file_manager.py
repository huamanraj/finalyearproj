import pytest
import tempfile
import os
from pathlib import Path
from fastapi import UploadFile
from io import BytesIO

from app.services.file_manager import FileManager
from app.core.exceptions import FileValidationException

@pytest.fixture
def file_manager():
    """Create FileManager instance for testing"""
    return FileManager()

@pytest.fixture
def mock_video_file():
    """Create mock video file for testing"""
    content = b"fake video content"
    return UploadFile(
        filename="test_video.mp4",
        file=BytesIO(content),
        size=len(content)
    )

@pytest.fixture
def large_mock_file():
    """Create mock file that exceeds size limit"""
    content = b"x" * (600 * 1024 * 1024)  # 600MB
    return UploadFile(
        filename="large_video.mp4",
        file=BytesIO(content),
        size=len(content)
    )

@pytest.fixture
def invalid_format_file():
    """Create mock file with invalid format"""
    content = b"fake content"
    return UploadFile(
        filename="test_file.txt",
        file=BytesIO(content),
        size=len(content)
    )

class TestFileManager:
    
    @pytest.mark.asyncio
    async def test_validate_video_file_success(self, file_manager, mock_video_file):
        """Test successful video file validation"""
        # Should not raise exception
        await file_manager.validate_video_file(mock_video_file)
    
    @pytest.mark.asyncio
    async def test_validate_video_file_size_exceeded(self, file_manager, large_mock_file):
        """Test file size validation failure"""
        with pytest.raises(FileValidationException) as exc_info:
            await file_manager.validate_video_file(large_mock_file)
        assert "exceeds maximum allowed size" in str(exc_info.value.detail)
    
    @pytest.mark.asyncio
    async def test_validate_video_file_invalid_format(self, file_manager, invalid_format_file):
        """Test invalid file format validation"""
        with pytest.raises(FileValidationException) as exc_info:
            await file_manager.validate_video_file(invalid_format_file)
        assert "not supported" in str(exc_info.value.detail)
    
    @pytest.mark.asyncio
    async def test_save_uploaded_file(self, file_manager, mock_video_file):
        """Test file saving functionality"""
        job_id = "test-job-123"
        file_path = await file_manager.save_uploaded_file(mock_video_file, job_id)
        
        # Check file was saved
        assert file_manager.file_exists(file_path)
        assert job_id in file_path
        assert file_path.endswith(".mp4")
        
        # Cleanup
        Path(file_path).unlink()
    
    def test_get_file_paths(self, file_manager):
        """Test file path generation methods"""
        job_id = "test-job-123"
        language = "hindi"
        
        audio_path = file_manager.get_audio_file_path(job_id)
        translated_audio_path = file_manager.get_translated_audio_path(job_id, language)
        output_video_path = file_manager.get_output_video_path(job_id, language)
        
        assert job_id in audio_path
        assert audio_path.endswith(".wav")
        assert job_id in translated_audio_path
        assert language in translated_audio_path
        assert job_id in output_video_path
        assert language in output_video_path
        assert output_video_path.endswith(".mp4")
    
    def test_file_exists(self, file_manager):
        """Test file existence check"""
        # Test with non-existent file
        assert not file_manager.file_exists("/non/existent/file.mp4")
        
        # Test with existing file (create temporary file)
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(b"test content")
            tmp_path = tmp.name
        
        assert file_manager.file_exists(tmp_path)
        
        # Cleanup
        os.unlink(tmp_path)