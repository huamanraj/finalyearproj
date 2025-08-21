import pytest
import tempfile
import os
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from app.services.video_merge import VideoMergeService
from app.core.exceptions import VideoProcessingException, FileValidationException

@pytest.fixture
def video_merge_service():
    """Create VideoMergeService instance"""
    return VideoMergeService()

@pytest.fixture
def mock_video_probe():
    """Mock ffmpeg.probe response for video file"""
    return {
        'streams': [
            {
                'codec_type': 'video',
                'codec_name': 'h264',
                'width': 1920,
                'height': 1080,
                'r_frame_rate': '30/1',
                'bit_rate': '2000000'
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
            'size': '10485760',
            'format_name': 'mp4'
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
            'duration': '120.0',
            'size': '2097152'
        }
    }

class TestVideoMergeService:
    
    def test_supported_formats(self, video_merge_service):
        """Test supported format configurations"""
        assert 'mp4' in video_merge_service.supported_video_formats
        assert 'wav' in video_merge_service.supported_audio_formats
        assert video_merge_service.output_format == 'mp4'
        assert video_merge_service.video_codec == 'libx264'
        assert video_merge_service.audio_codec == 'aac'
    
    def test_validate_input_files_not_found(self, video_merge_service):
        """Test validation with non-existent files"""
        with pytest.raises(FileValidationException) as exc_info:
            video_merge_service._validate_input_files("/non/existent/video.mp4", "/fake/audio.wav")
        assert "not found" in str(exc_info.value.detail)
    
    def test_validate_input_files_empty_video(self, video_merge_service):
        """Test validation with empty video file"""
        with tempfile.NamedTemporaryFile(delete=False) as video_file, \
             tempfile.NamedTemporaryFile(delete=False) as audio_file:
            
            # Create empty video file and non-empty audio file
            audio_file.write(b"fake audio content")
            video_path = video_file.name
            audio_path = audio_file.name
        
        try:
            with pytest.raises(FileValidationException) as exc_info:
                video_merge_service._validate_input_files(video_path, audio_path)
            assert "empty" in str(exc_info.value.detail).lower()
        finally:
            os.unlink(video_path)
            os.unlink(audio_path)
    
    @patch('app.services.video_merge.ffmpeg.probe')
    def test_validate_merge_compatibility_success(
        self, 
        mock_probe, 
        video_merge_service, 
        mock_video_probe, 
        mock_audio_probe
    ):
        """Test successful merge compatibility validation"""
        mock_probe.side_effect = [mock_video_probe, mock_audio_probe]
        
        result = video_merge_service.validate_merge_compatibility("/fake/video.mp4", "/fake/audio.wav")
        
        assert result is True
        assert mock_probe.call_count == 2
    
    @patch('app.services.video_merge.ffmpeg.probe')
    def test_validate_merge_compatibility_duration_mismatch(
        self, 
        mock_probe, 
        video_merge_service, 
        mock_video_probe, 
        mock_audio_probe
    ):
        """Test compatibility validation with duration mismatch"""
        # Modify audio duration to create significant mismatch
        mock_audio_probe['format']['duration'] = '60.0'  # Half the video duration
        mock_probe.side_effect = [mock_video_probe, mock_audio_probe]
        
        # Should still return True but log a warning
        result = video_merge_service.validate_merge_compatibility("/fake/video.mp4", "/fake/audio.wav")
        
        assert result is True  # Should not fail, just warn
    
    @patch('app.services.video_merge.ffmpeg.run')
    @patch('app.services.video_merge.ffmpeg.output')
    @patch('app.services.video_merge.ffmpeg.input')
    @patch('app.services.video_merge.ffmpeg.probe')
    @patch('os.path.exists')
    @patch('os.path.getsize')
    def test_merge_audio_video_success(
        self, 
        mock_getsize,
        mock_exists, 
        mock_probe, 
        mock_input, 
        mock_output, 
        mock_run,
        video_merge_service, 
        mock_video_probe, 
        mock_audio_probe
    ):
        """Test successful audio-video merge"""
        # Setup mocks
        mock_getsize.return_value = 1000  # Non-zero file size
        mock_exists.side_effect = lambda path: True  # All files exist
        mock_probe.side_effect = [mock_video_probe, mock_audio_probe, mock_video_probe]  # Validation + verification
        
        mock_video_input = Mock()
        mock_audio_input = Mock()
        mock_video_input.__getitem__ = Mock(return_value="video_stream")
        mock_audio_input.__getitem__ = Mock(return_value="audio_stream")
        
        mock_input.side_effect = [mock_video_input, mock_audio_input]
        mock_output.return_value = Mock()
        
        # Test merge
        result = video_merge_service.merge_audio_video(
            "/fake/video.mp4", 
            "/fake/audio.wav", 
            "/fake/output.mp4"
        )
        
        # Verify result
        assert result == "/fake/output.mp4"
        mock_input.assert_any_call("/fake/video.mp4")
        mock_input.assert_any_call("/fake/audio.wav")
        mock_output.assert_called_once()
        mock_run.assert_called_once()
    
    @patch('app.services.video_merge.ffmpeg.probe')
    def test_verify_output_file_success(
        self, 
        mock_probe, 
        video_merge_service, 
        mock_video_probe
    ):
        """Test successful output file verification"""
        mock_probe.return_value = mock_video_probe
        
        # Should not raise exception
        video_merge_service._verify_output_file("/fake/output.mp4")
        
        mock_probe.assert_called_once_with("/fake/output.mp4")
    
    @patch('app.services.video_merge.ffmpeg.probe')
    def test_verify_output_file_no_video_stream(self, mock_probe, video_merge_service):
        """Test output verification with missing video stream"""
        mock_probe.return_value = {
            'streams': [
                {
                    'codec_type': 'audio',
                    'codec_name': 'aac'
                }
            ],
            'format': {'duration': '120.5'}
        }
        
        with pytest.raises(VideoProcessingException) as exc_info:
            video_merge_service._verify_output_file("/fake/output.mp4")
        
        assert "no video stream" in str(exc_info.value.detail)
    
    @patch('app.services.video_merge.ffmpeg.probe')
    def test_verify_output_file_no_audio_stream(self, mock_probe, video_merge_service):
        """Test output verification with missing audio stream"""
        mock_probe.return_value = {
            'streams': [
                {
                    'codec_type': 'video',
                    'codec_name': 'h264'
                }
            ],
            'format': {'duration': '120.5'}
        }
        
        with pytest.raises(VideoProcessingException) as exc_info:
            video_merge_service._verify_output_file("/fake/output.mp4")
        
        assert "no audio stream" in str(exc_info.value.detail)
    
    @patch('shutil.copy2')
    @patch('app.services.video_merge.ffmpeg.run')
    @patch('app.services.video_merge.ffmpeg.output')
    @patch('app.services.video_merge.ffmpeg.input')
    @patch('app.services.video_merge.ffmpeg.probe')
    @patch('os.path.exists')
    @patch('os.remove')
    def test_preserve_video_metadata(
        self, 
        mock_remove,
        mock_exists, 
        mock_probe, 
        mock_input, 
        mock_output, 
        mock_run,
        mock_copy,
        video_merge_service
    ):
        """Test video metadata preservation"""
        # Setup mocks
        mock_exists.return_value = True
        mock_probe.return_value = {
            'format': {
                'tags': {
                    'title': 'Test Video',
                    'artist': 'Test Artist',
                    'date': '2023'
                }
            }
        }
        mock_input.return_value = Mock()
        mock_output.return_value = Mock()
        
        # Test metadata preservation
        video_merge_service.preserve_video_metadata("/fake/source.mp4", "/fake/target.mp4")
        
        # Verify calls
        mock_copy.assert_called_once()
        mock_input.assert_called_once()
        mock_output.assert_called_once()
        mock_run.assert_called_once()
        mock_remove.assert_called_once()
    
    @patch('app.services.video_merge.ffmpeg.probe')
    def test_get_video_info(self, mock_probe, video_merge_service, mock_video_probe):
        """Test getting video information"""
        mock_probe.return_value = mock_video_probe
        
        result = video_merge_service.get_video_info("/fake/video.mp4")
        
        assert 'duration' in result
        assert 'size' in result
        assert 'format' in result
        assert 'video' in result
        assert 'audio' in result
        assert 'audio_streams' in result
        
        assert result['duration'] == 120.5
        assert result['video']['codec'] == 'h264'
        assert result['video']['width'] == 1920
        assert result['video']['height'] == 1080
        assert result['audio']['codec'] == 'aac'
    
    @patch('os.path.exists')
    @patch('os.remove')
    def test_cleanup_temp_files(self, mock_remove, mock_exists, video_merge_service):
        """Test temporary file cleanup"""
        mock_exists.side_effect = [True, False, True]  # First and third files exist
        
        video_merge_service.cleanup_temp_files(
            "/fake/temp1.mp4", 
            "/fake/temp2.wav", 
            "/fake/temp3.mp4"
        )
        
        # Should only try to remove existing files
        assert mock_remove.call_count == 2
        mock_remove.assert_any_call("/fake/temp1.mp4")
        mock_remove.assert_any_call("/fake/temp3.mp4")
    
    @patch('app.services.video_merge.ffmpeg.run')
    @patch('app.services.video_merge.ffmpeg.output')
    @patch('app.services.video_merge.ffmpeg.input')
    @patch('os.path.exists')
    @patch('os.path.getsize')
    def test_merge_with_fade_transition(
        self, 
        mock_getsize,
        mock_exists, 
        mock_input, 
        mock_output, 
        mock_run,
        video_merge_service
    ):
        """Test merge with fade transitions"""
        # Setup mocks
        mock_getsize.return_value = 1000
        mock_exists.return_value = True
        
        mock_video_input = Mock()
        mock_audio_input = Mock()
        mock_audio_filtered = Mock()
        
        mock_video_input.__getitem__ = Mock(return_value="video_stream")
        mock_audio_input.filter.return_value = mock_audio_filtered
        mock_audio_filtered.filter.return_value = mock_audio_filtered
        
        mock_input.side_effect = [mock_video_input, mock_audio_input]
        mock_output.return_value = Mock()
        
        with patch.object(video_merge_service, '_verify_output_file'):
            result = video_merge_service.merge_with_fade_transition(
                "/fake/video.mp4", 
                "/fake/audio.wav", 
                "/fake/output.mp4",
                fade_duration=1.0
            )
        
        assert result == "/fake/output.mp4"
        # Verify fade filters were applied
        assert mock_audio_input.filter.call_count == 1  # First fade filter
        assert mock_audio_filtered.filter.call_count == 1  # Second fade filter
    
    @patch('app.services.video_merge.ffmpeg.run')
    @patch('app.services.video_merge.ffmpeg.output')
    @patch('app.services.video_merge.ffmpeg.input')
    @patch('os.path.exists')
    @patch('os.path.getsize')
    def test_adjust_audio_volume(
        self, 
        mock_getsize,
        mock_exists, 
        mock_input, 
        mock_output, 
        mock_run,
        video_merge_service
    ):
        """Test merge with volume adjustment"""
        # Setup mocks
        mock_getsize.return_value = 1000
        mock_exists.return_value = True
        
        mock_video_input = Mock()
        mock_audio_input = Mock()
        mock_audio_adjusted = Mock()
        
        mock_video_input.__getitem__ = Mock(return_value="video_stream")
        mock_audio_input.filter.return_value = mock_audio_adjusted
        
        mock_input.side_effect = [mock_video_input, mock_audio_input]
        mock_output.return_value = Mock()
        
        with patch.object(video_merge_service, '_verify_output_file'):
            result = video_merge_service.adjust_audio_volume(
                "/fake/video.mp4", 
                "/fake/audio.wav", 
                "/fake/output.mp4",
                volume_factor=1.5
            )
        
        assert result == "/fake/output.mp4"
        # Verify volume filter was applied
        mock_audio_input.filter.assert_called_once_with('volume', 1.5)