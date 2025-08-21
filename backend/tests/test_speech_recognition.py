import pytest
import numpy as np
from unittest.mock import Mock, patch, MagicMock
import tempfile
import os

from app.services.speech_recognition import SpeechRecognitionService, AudioChunk
from app.core.exceptions import ModelLoadException, VideoProcessingException
from app.models.job import TranscriptionResult, TranscriptionSegment

@pytest.fixture
def speech_service():
    """Create SpeechRecognitionService instance"""
    return SpeechRecognitionService()

@pytest.fixture
def mock_whisper_model():
    """Mock Whisper model"""
    model = Mock()
    model.transcribe.return_value = {
        "text": "Hello, this is a test transcription.",
        "language": "en",
        "segments": [
            {
                "start": 0.0,
                "end": 2.5,
                "text": "Hello, this is a test",
                "avg_logprob": -0.3
            },
            {
                "start": 2.5,
                "end": 4.0,
                "text": " transcription.",
                "avg_logprob": -0.2
            }
        ]
    }
    return model

@pytest.fixture
def mock_audio_data():
    """Mock audio data"""
    # Create 5 seconds of fake audio data at 16kHz
    sample_rate = 16000
    duration = 5.0
    samples = int(sample_rate * duration)
    return np.random.randn(samples).astype(np.float32), sample_rate

class TestSpeechRecognitionService:
    
    @patch('app.services.speech_recognition.whisper.load_model')
    def test_load_whisper_model_success(self, mock_load_model, speech_service, mock_whisper_model):
        """Test successful Whisper model loading"""
        mock_load_model.return_value = mock_whisper_model
        
        result = speech_service.load_whisper_model()
        
        assert result == mock_whisper_model
        assert speech_service.model == mock_whisper_model
        mock_load_model.assert_called_once()
    
    @patch('app.services.speech_recognition.whisper.load_model')
    def test_load_whisper_model_failure(self, mock_load_model, speech_service):
        """Test Whisper model loading failure"""
        mock_load_model.side_effect = Exception("Model loading failed")
        
        with pytest.raises(ModelLoadException) as exc_info:
            speech_service.load_whisper_model()
        
        assert "whisper-small" in str(exc_info.value.detail)
    
    def test_get_model_already_loaded(self, speech_service, mock_whisper_model):
        """Test getting already loaded model"""
        speech_service.model = mock_whisper_model
        
        result = speech_service.get_model()
        
        assert result == mock_whisper_model
    
    @patch('app.services.speech_recognition.whisper.load_model')
    def test_get_model_not_loaded(self, mock_load_model, speech_service, mock_whisper_model):
        """Test getting model when not loaded"""
        mock_load_model.return_value = mock_whisper_model
        
        result = speech_service.get_model()
        
        assert result == mock_whisper_model
        mock_load_model.assert_called_once()
    
    def test_transcribe_audio_file_not_found(self, speech_service):
        """Test transcription with non-existent file"""
        with pytest.raises(VideoProcessingException) as exc_info:
            speech_service.transcribe_audio("/non/existent/file.wav")
        
        assert "not found" in str(exc_info.value.detail)
    
    @patch('app.services.speech_recognition.librosa.load')
    @patch('os.path.exists')
    def test_transcribe_single_audio_success(
        self, 
        mock_exists, 
        mock_librosa_load, 
        speech_service, 
        mock_whisper_model,
        mock_audio_data
    ):
        """Test successful single audio transcription"""
        # Setup mocks
        mock_exists.return_value = True
        mock_librosa_load.return_value = mock_audio_data
        speech_service.model = mock_whisper_model
        
        # Test transcription
        result = speech_service.transcribe_audio("/fake/audio.wav")
        
        # Verify result
        assert isinstance(result, TranscriptionResult)
        assert result.text == "Hello, this is a test transcription."
        assert result.language_detected == "en"
        assert len(result.segments) == 2
        assert result.processing_time > 0
        
        # Verify segments
        assert result.segments[0].start == 0.0
        assert result.segments[0].end == 2.5
        assert result.segments[0].text == "Hello, this is a test"
        assert result.segments[0].confidence == -0.3
    
    def test_chunk_audio_for_processing(self, speech_service):
        """Test audio chunking functionality"""
        # Create 65 seconds of audio data (should create 3 chunks with 30s duration and 2s overlap)
        sample_rate = 16000
        duration = 65.0
        audio_data = np.random.randn(int(sample_rate * duration)).astype(np.float32)
        
        chunks = speech_service.chunk_audio_for_processing(audio_data, sample_rate)
        
        # Should create 3 chunks
        assert len(chunks) >= 2
        
        # Check first chunk
        assert chunks[0].start_time == 0.0
        assert chunks[0].end_time == 30.0
        assert chunks[0].duration == 30.0
        
        # Check that chunks overlap properly
        if len(chunks) > 1:
            # Second chunk should start at 28s (30s - 2s overlap)
            assert chunks[1].start_time == 28.0
    
    def test_audio_chunk_class(self):
        """Test AudioChunk class functionality"""
        audio_data = np.random.randn(1000).astype(np.float32)
        start_time = 10.0
        end_time = 15.0
        
        chunk = AudioChunk(audio_data, start_time, end_time)
        
        assert np.array_equal(chunk.audio_data, audio_data)
        assert chunk.start_time == start_time
        assert chunk.end_time == end_time
        assert chunk.duration == 5.0
    
    @patch('app.services.speech_recognition.whisper.tokenizer.LANGUAGES')
    def test_get_supported_languages(self, mock_languages, speech_service):
        """Test getting supported languages"""
        mock_languages.keys.return_value = ['en', 'es', 'fr', 'de']
        
        result = speech_service.get_supported_languages()
        
        assert result == ['en', 'es', 'fr', 'de']
    
    @patch('app.services.speech_recognition.whisper.load_audio')
    @patch('app.services.speech_recognition.whisper.pad_or_trim')
    @patch('app.services.speech_recognition.whisper.log_mel_spectrogram')
    def test_detect_language(
        self, 
        mock_log_mel, 
        mock_pad_trim, 
        mock_load_audio, 
        speech_service, 
        mock_whisper_model
    ):
        """Test language detection"""
        # Setup mocks
        mock_load_audio.return_value = np.random.randn(16000)
        mock_pad_trim.return_value = np.random.randn(16000)
        mock_mel = Mock()
        mock_mel.to.return_value = mock_mel
        mock_log_mel.return_value = mock_mel
        
        mock_whisper_model.device = "cpu"
        mock_whisper_model.detect_language.return_value = (
            None, 
            {"en": 0.9, "es": 0.05, "fr": 0.03, "de": 0.02}
        )
        speech_service.model = mock_whisper_model
        
        # Test detection
        result = speech_service.detect_language("/fake/audio.wav")
        
        # Verify result
        assert result["language"] == "en"
        assert result["confidence"] == 0.9
        assert "all_probabilities" in result
        assert len(result["all_probabilities"]) <= 5
    
    def test_unload_model(self, speech_service, mock_whisper_model):
        """Test model unloading"""
        speech_service.model = mock_whisper_model
        
        speech_service.unload_model()
        
        assert speech_service.model is None
    
    def test_get_model_info(self, speech_service):
        """Test getting model information"""
        result = speech_service.get_model_info()
        
        assert "model_name" in result
        assert "is_loaded" in result
        assert "device" in result
        assert "model_path" in result
        assert "supported_languages" in result
        assert result["model_name"] == "small"
        assert result["is_loaded"] is False