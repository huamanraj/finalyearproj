import pytest
import tempfile
import os
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from app.services.audio_extraction import AudioExtractionService
from app.core.exceptions import VideoProcessingException, FileValidationException
from app.models.job import AudioMetadata

@pytest.fixture
def audio_service():
    """Create AudioExtractionService instance"""
    return AudioExtractionService()

@pytest.fixture
def mock_ffmpeg_probe():
    """Mock ffmpeg.probe response"""
    return {
        'streams': [
            {
                'codec_type': 'video',
                'codec_name': 'h264',
                'width': 1920,
                'height': 1080
            },
            {
                'codec_type': 'audio',
                'codec_name': 'aac',
                'sample_rate': '44100',
                'channels': 2,
                'bit_rate': '128000'
            }
        ],
        'format': {
            'duration': '120.5',
            'size': '1048576'
        }
    }

@pytest.fixture
def mock_audio_probe():
    """Mock ffmpeg.probe response for audio file"""
    return {
        'streams': [
            {
                'codec_type': 'audio',
                'codec_name': 'pcm_s16le',
                'sample_rate': '16000',
                'channels': 1,
                'bit_rate': '256000'
            }
        ],
        'format': {
            'duration': '120.5',
            'size': '524288'
        }
    }

class TestAudioExtractionService:
    
    @patch('app.services.audio_extraction.ffmpeg.probe')
    def test_validate_video_format_success(self, mock_probe, audio_service, mock_ffmpeg_probe):
        """Test successful video format validation"""
        mock_probe.return_value = mock_ffmpeg_probe
        
        with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as tmp:
            tmp.write(b"fake video content")
            tmp_path = tmp.name
        
        try:
            result = audio_service.validate_video_format(tmp_path)
            assert result is True
            mock_probe.assert_called_once_with(tmp_path)
        finally:
            os.unlink(tmp_path)
    
    def test_validate_video_format_file_not_found(self, audio_service):
        """Test validation with non-existent file"""
        with pytest.raises(FileValidationException) as exc_info:
            audio_service.validate_video_format("/non/existent/file.mp4")
        assert "not found" in str(exc_info.value.detail)
    
    @patch('app.services.audio_extraction.ffmpeg.probe')
    def test_validate_video_format_no_video_stream(self, mock_probe, audio_service):
        """Test validation with file that has no video stream"""
        mock_probe.return_value = {
            'streams': [
                {
                    'codec_type': 'audio',
                    'codec_name': 'aac'
                }
            ],
            'format': {'duration': '120.5'}
        }
        
        with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as tmp:
            tmp.write(b"fake content")
            tmp_path = tmp.name
        
        try:
            with pytest.raises(FileValidationException) as exc_info:
                audio_service.validate_video_format(tmp_path)
            assert "does not contain video stream" in str(exc_info.value.detail)
        finally:
            os.unlink(tmp_path)
    
    @patch('app.services.audio_extraction.ffmpeg.run')
    @patch('app.services.audio_extraction.ffmpeg.output')
    @patch('app.services.audio_extraction.ffmpeg.input')
    @patch('app.services.audio_extraction.ffmpeg.probe')
    @patch('os.path.exists')
    def test_extract_audio_success(
        self, 
        mock_exists, 
        mock_probe, 
        mock_input, 
        mock_output, 
        mock_run,
        audio_service, 
        mock_ffmpeg_probe, 
        mock_audio_probe
    ):
        """Test successful audio extraction"""
        # Setup mocks
        mock_exists.side_effect = lambda path: True  # Both input and output exist
        mock_probe.side_effect = [mock_ffmpeg_probe, mock_audio_probe]  # First for validation, second for metadata
        
        mock_stream = Mock()
        mock_stream.audio = Mock()
        mock_input.return_value = mock_stream
        mock_output.return_value = Mock()
        
        # Test extraction
        result = audio_service.extract_audio("/fake/video.mp4", "/fake/audio.wav")
        
        # Verify result
        assert isinstance(result, AudioMetadata)
        assert result.duration == 120.5
        assert result.sample_rate == 16000
        assert result.channels == 1
        
        # Verify ffmpeg calls
        mock_input.assert_called_once_with("/fake/video.mp4")
        mock_output.assert_called_once()
        mock_run.assert_called_once()
    
    @patch('app.services.audio_extraction.ffmpeg.probe')
    def test_get_audio_properties(self, mock_probe, audio_service, mock_audio_probe):
        """Test getting audio properties"""
        mock_probe.return_value = mock_audio_probe
        
        result = audio_service.get_audio_properties("/fake/audio.wav")
        
        assert isinstance(result, AudioMetadata)
        assert result.duration == 120.5
        assert result.sample_rate == 16000
        assert result.channels == 1
        assert result.format == "pcm_s16le"
        assert result.bitrate == 256000
        assert result.file_size == 524288
    
    @patch('app.services.audio_extraction.ffmpeg.probe')
    def test_get_video_duration(self, mock_probe, audio_service, mock_ffmpeg_probe):
        """Test getting video duration"""
        mock_probe.return_value = mock_ffmpeg_probe
        
        result = audio_service.get_video_duration("/fake/video.mp4")
        
        assert result == 120.5
        mock_probe.assert_called_once_with("/fake/video.mp4")
    
    @patch('app.services.audio_extraction.ffmpeg.probe')
    def test_check_audio_stream_exists_true(self, mock_probe, audio_service, mock_ffmpeg_probe):
        """Test checking for audio stream existence - positive case"""
        mock_probe.return_value = mock_ffmpeg_probe
        
        result = audio_service.check_audio_stream_exists("/fake/video.mp4")
        
        assert result is True
    
    @patch('app.services.audio_extraction.ffmpeg.probe')
    def test_check_audio_stream_exists_false(self, mock_probe, audio_service):
        """Test checking for audio stream existence - negative case"""
        mock_probe.return_value = {
            'streams': [
                {
                    'codec_type': 'video',
                    'codec_name': 'h264'
                }
            ],
            'format': {'duration': '120.5'}
        }
        
        result = audio_service.check_audio_stream_exists("/fake/video.mp4")
        
        assert result is False