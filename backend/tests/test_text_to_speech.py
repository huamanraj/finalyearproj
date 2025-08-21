import pytest
import numpy as np
from unittest.mock import Mock, patch, MagicMock
import tempfile
import os

from app.services.text_to_speech import TextToSpeechService, AudioFile
from app.models.job import TargetLanguage
from app.core.exceptions import ModelLoadException, VideoProcessingException

@pytest.fixture
def tts_service():
    """Create TextToSpeechService instance"""
    return TextToSpeechService()

@pytest.fixture
def sample_audio_data():
    """Create sample audio data"""
    sample_rate = 22050
    duration = 2.0
    samples = int(sample_rate * duration)
    audio_data = np.random.randn(samples).astype(np.float32)
    return audio_data, sample_rate

class TestAudioFile:
    
    def test_audio_file_creation(self, sample_audio_data):
        """Test AudioFile creation"""
        audio_data, sample_rate = sample_audio_data
        
        audio_file = AudioFile(audio_data, sample_rate)
        
        assert np.array_equal(audio_file.audio_data, audio_data)
        assert audio_file.sample_rate == sample_rate
        assert audio_file.duration == len(audio_data) / sample_rate
        assert audio_file.file_path is None
    
    @patch('soundfile.write')
    def test_audio_file_save(self, mock_sf_write, sample_audio_data):
        """Test AudioFile save functionality"""
        audio_data, sample_rate = sample_audio_data
        audio_file = AudioFile(audio_data, sample_rate)
        
        file_path = "/fake/path/audio.wav"
        result = audio_file.save(file_path)
        
        assert result == file_path
        assert audio_file.file_path == file_path
        mock_sf_write.assert_called_once_with(file_path, audio_data, sample_rate)
    
    @patch('librosa.resample')
    def test_audio_file_resample(self, mock_resample, sample_audio_data):
        """Test AudioFile resampling"""
        audio_data, sample_rate = sample_audio_data
        audio_file = AudioFile(audio_data, sample_rate)
        
        target_rate = 16000
        resampled_data = np.random.randn(int(len(audio_data) * target_rate / sample_rate)).astype(np.float32)
        mock_resample.return_value = resampled_data
        
        result = audio_file.resample(target_rate)
        
        assert result.sample_rate == target_rate
        assert np.array_equal(result.audio_data, resampled_data)
        mock_resample.assert_called_once_with(audio_data, orig_sr=sample_rate, target_sr=target_rate)
    
    def test_audio_file_resample_same_rate(self, sample_audio_data):
        """Test AudioFile resampling with same rate"""
        audio_data, sample_rate = sample_audio_data
        audio_file = AudioFile(audio_data, sample_rate)
        
        result = audio_file.resample(sample_rate)
        
        assert result is audio_file  # Should return same object

class TestTextToSpeechService:
    
    def test_language_configs(self, tts_service):
        """Test language configuration setup"""
        assert TargetLanguage.HINDI in tts_service.language_configs
        assert TargetLanguage.TAMIL in tts_service.language_configs
        assert TargetLanguage.TELUGU in tts_service.language_configs
        
        hindi_config = tts_service.language_configs[TargetLanguage.HINDI]
        assert hindi_config["model_name"] == "indic-tts-hindi"
        assert hindi_config["language_code"] == "hi"
    
    def test_load_indic_tts_model_success(self, tts_service):
        """Test successful TTS model loading"""
        result = tts_service.load_indic_tts_model(TargetLanguage.HINDI)
        
        assert result is not None
        assert result["language"] == TargetLanguage.HINDI
        assert "config" in result
        assert "device" in result
        assert TargetLanguage.HINDI in tts_service.models
    
    def test_load_indic_tts_model_unsupported_language(self, tts_service):
        """Test loading model for unsupported language"""
        # Create a mock unsupported language
        with patch.object(tts_service, 'language_configs', {}):
            with pytest.raises(ModelLoadException):
                tts_service.load_indic_tts_model(TargetLanguage.HINDI)
    
    def test_synthesize_speech_empty_text(self, tts_service):
        """Test speech synthesis with empty text"""
        with pytest.raises(VideoProcessingException) as exc_info:
            tts_service.synthesize_speech("", TargetLanguage.HINDI)
        
        assert "Empty text" in str(exc_info.value.detail)
    
    def test_synthesize_speech_success(self, tts_service):
        """Test successful speech synthesis"""
        text = "Hello, this is a test."
        
        result = tts_service.synthesize_speech(text, TargetLanguage.HINDI)
        
        assert isinstance(result, AudioFile)
        assert result.sample_rate == tts_service.sample_rate
        assert len(result.audio_data) > 0
        assert result.duration > 0
    
    def test_generate_synthetic_speech(self, tts_service):
        """Test synthetic speech generation"""
        text = "Hello world"
        
        audio_data = tts_service._generate_synthetic_speech(text, TargetLanguage.HINDI)
        
        assert isinstance(audio_data, np.ndarray)
        assert len(audio_data) > 0
        assert audio_data.dtype == np.float32
        assert np.max(np.abs(audio_data)) <= 1.0  # Should be normalized
    
    def test_create_speech_envelope(self, tts_service):
        """Test speech envelope creation"""
        duration_samples = 22050  # 1 second at 22050 Hz
        word_count = 3
        
        envelope = tts_service._create_speech_envelope(duration_samples, word_count)
        
        assert len(envelope) == duration_samples
        assert np.all(envelope >= 0)  # Should be non-negative
        assert np.all(envelope <= 1)  # Should not exceed 1
        
        # Check fade in/out
        assert envelope[0] < envelope[1000]  # Fade in
        assert envelope[-1] < envelope[-1000]  # Fade out
    
    @patch('librosa.effects.time_stretch')
    def test_adjust_speech_timing(self, mock_time_stretch, tts_service, sample_audio_data):
        """Test speech timing adjustment"""
        audio_data, sample_rate = sample_audio_data
        audio_file = AudioFile(audio_data, sample_rate)
        target_duration = 3.0
        
        stretched_audio = np.random.randn(int(sample_rate * target_duration)).astype(np.float32)
        mock_time_stretch.return_value = stretched_audio
        
        result = tts_service.adjust_speech_timing(audio_file, target_duration)
        
        assert isinstance(result, AudioFile)
        mock_time_stretch.assert_called_once()
    
    def test_adjust_speech_timing_no_change_needed(self, tts_service, sample_audio_data):
        """Test speech timing adjustment when no change is needed"""
        audio_data, sample_rate = sample_audio_data
        audio_file = AudioFile(audio_data, sample_rate)
        target_duration = audio_file.duration  # Same duration
        
        result = tts_service.adjust_speech_timing(audio_file, target_duration)
        
        assert result is audio_file  # Should return same object
    
    def test_synthesize_with_timing(self, tts_service):
        """Test synthesis with specific timing"""
        text = "Test speech"
        target_duration = 2.5
        
        result = tts_service.synthesize_with_timing(text, TargetLanguage.HINDI, target_duration)
        
        assert isinstance(result, AudioFile)
        # Duration might not be exact due to processing, but should be reasonable
        assert 1.0 <= result.duration <= 5.0
    
    def test_synthesize_segments(self, tts_service):
        """Test synthesis of multiple segments"""
        segments = [
            {"text": "Hello", "start": 0.0, "end": 1.0},
            {"text": "World", "start": 1.5, "end": 2.5},
            {"text": "Test", "start": 3.0, "end": 4.0}
        ]
        
        result = tts_service.synthesize_segments(segments, TargetLanguage.HINDI)
        
        assert isinstance(result, AudioFile)
        assert result.duration >= 4.0  # Should be at least as long as the last segment
    
    def test_combine_audio_segments(self, tts_service, sample_audio_data):
        """Test combining audio segments"""
        audio_data, sample_rate = sample_audio_data
        
        segments = [
            {
                "audio": AudioFile(audio_data[:11025], sample_rate),  # 0.5 seconds
                "start": 0.0,
                "end": 0.5
            },
            {
                "audio": AudioFile(audio_data[:11025], sample_rate),  # 0.5 seconds
                "start": 1.0,
                "end": 1.5
            }
        ]
        
        total_duration = 2.0
        result = tts_service._combine_audio_segments(segments, total_duration)
        
        assert isinstance(result, AudioFile)
        assert result.duration == total_duration
        assert len(result.audio_data) == int(total_duration * sample_rate)
    
    def test_get_supported_languages(self, tts_service):
        """Test getting supported languages"""
        languages = tts_service.get_supported_languages()
        
        assert "hindi" in languages
        assert "tamil" in languages
        assert "telugu" in languages
        assert len(languages) == 3
    
    def test_unload_model_specific(self, tts_service):
        """Test unloading specific model"""
        # Load a model first
        tts_service.load_indic_tts_model(TargetLanguage.HINDI)
        assert TargetLanguage.HINDI in tts_service.models
        
        # Unload it
        tts_service.unload_model(TargetLanguage.HINDI)
        assert TargetLanguage.HINDI not in tts_service.models
    
    def test_unload_all_models(self, tts_service):
        """Test unloading all models"""
        # Load multiple models
        tts_service.load_indic_tts_model(TargetLanguage.HINDI)
        tts_service.load_indic_tts_model(TargetLanguage.TAMIL)
        
        # Unload all
        tts_service.unload_model()
        assert len(tts_service.models) == 0
    
    def test_get_model_info(self, tts_service):
        """Test getting model information"""
        result = tts_service.get_model_info()
        
        assert "loaded_models" in result
        assert "supported_languages" in result
        assert "sample_rate" in result
        assert "device" in result
        assert "models_path" in result
        assert "language_configs" in result
        
        assert result["sample_rate"] == 22050
        assert len(result["supported_languages"]) == 3