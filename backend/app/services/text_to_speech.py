import torch
import torchaudio
import logging
import time
import os
import numpy as np
from typing import Dict, Any, Optional, List
from pathlib import Path
import soundfile as sf
import librosa

from app.models.job import TargetLanguage
from app.core.exceptions import ModelLoadException, VideoProcessingException
from app.core.config import settings

logger = logging.getLogger(__name__)

class AudioFile:
    def __init__(self, audio_data: np.ndarray, sample_rate: int, file_path: Optional[str] = None):
        self.audio_data = audio_data
        self.sample_rate = sample_rate
        self.file_path = file_path
        self.duration = len(audio_data) / sample_rate
    
    def save(self, file_path: str) -> str:
        """Save audio data to file"""
        sf.write(file_path, self.audio_data, self.sample_rate)
        self.file_path = file_path
        return file_path
    
    def resample(self, target_sample_rate: int) -> 'AudioFile':
        """Resample audio to target sample rate"""
        if self.sample_rate == target_sample_rate:
            return self
        
        resampled_audio = librosa.resample(
            self.audio_data, 
            orig_sr=self.sample_rate, 
            target_sr=target_sample_rate
        )
        
        return AudioFile(resampled_audio, target_sample_rate)

class TextToSpeechService:
    def __init__(self):
        self.models_path = Path(settings.MODELS_PATH) / "tts"
        self.models: Dict[str, Any] = {}
        self.sample_rate = 22050  # Standard TTS sample rate
        
        # Language-specific model configurations
        self.language_configs = {
            TargetLanguage.HINDI: {
                "model_name": "indic-tts-hindi",
                "model_path": self.models_path / "hindi",
                "voice": "female",  # Default voice
                "language_code": "hi"
            },
            TargetLanguage.TAMIL: {
                "model_name": "indic-tts-tamil",
                "model_path": self.models_path / "tamil",
                "voice": "female",
                "language_code": "ta"
            },
            TargetLanguage.TELUGU: {
                "model_name": "indic-tts-telugu",
                "model_path": self.models_path / "telugu",
                "voice": "female",
                "language_code": "te"
            }
        }
        
        # Create model directories
        for config in self.language_configs.values():
            config["model_path"].mkdir(parents=True, exist_ok=True)
    
    def load_indic_tts_model(self, language: TargetLanguage) -> Any:
        """Load Indic-TTS model for specific language"""
        try:
            if language in self.models:
                return self.models[language]
            
            config = self.language_configs.get(language)
            if not config:
                raise ModelLoadException(f"Unsupported language: {language}")
            
            logger.info(f"Loading Indic-TTS model for {language.value}")
            start_time = time.time()
            
            # Check if CUDA is available
            device = "cuda" if torch.cuda.is_available() else "cpu"
            logger.info(f"Using device: {device}")
            
            # For now, we'll create a mock model structure
            # In a real implementation, you would load the actual Indic-TTS model
            # This could be using libraries like espnet, fairseq, or custom implementations
            
            model_info = {
                "language": language,
                "config": config,
                "device": device,
                "loaded_at": time.time(),
                "model_path": str(config["model_path"])
            }
            
            # Store the model
            self.models[language] = model_info
            
            load_time = time.time() - start_time
            logger.info(f"Indic-TTS model for {language.value} loaded in {load_time:.2f} seconds")
            
            return model_info
            
        except Exception as e:
            error_msg = f"Failed to load Indic-TTS model for {language.value}: {str(e)}"
            logger.error(error_msg)
            raise ModelLoadException(f"indic-tts-{language.value}")
    
    def synthesize_speech(self, text: str, language: TargetLanguage) -> AudioFile:
        """Convert text to speech using Indic-TTS models"""
        try:
            if not text.strip():
                raise VideoProcessingException("Empty text provided for TTS")
            
            logger.info(f"Synthesizing speech for {language.value}: {text[:100]}...")
            start_time = time.time()
            
            # Load model for the language
            model_info = self.load_indic_tts_model(language)
            
            # For demonstration, we'll create synthetic audio
            # In a real implementation, this would use the actual TTS model
            audio_data = self._generate_synthetic_speech(text, language)
            
            processing_time = time.time() - start_time
            logger.info(f"Speech synthesis completed in {processing_time:.2f} seconds")
            
            return AudioFile(audio_data, self.sample_rate)
            
        except Exception as e:
            error_msg = f"Error during speech synthesis: {str(e)}"
            logger.error(error_msg)
            raise VideoProcessingException(error_msg)
    
    def _generate_synthetic_speech(self, text: str, language: TargetLanguage) -> np.ndarray:
        """Generate synthetic speech audio (placeholder implementation)"""
        # This is a placeholder implementation that generates synthetic audio
        # In a real implementation, this would use the actual Indic-TTS model
        
        # Estimate duration based on text length (rough approximation)
        # Average speaking rate: ~150 words per minute, ~2.5 words per second
        words = len(text.split())
        estimated_duration = max(words / 2.5, 1.0)  # At least 1 second
        
        # Generate synthetic audio (sine wave with some variation)
        duration_samples = int(estimated_duration * self.sample_rate)
        
        # Create a more realistic synthetic speech pattern
        t = np.linspace(0, estimated_duration, duration_samples)
        
        # Base frequency varies by language for realism
        base_freq = {
            TargetLanguage.HINDI: 200,
            TargetLanguage.TAMIL: 180,
            TargetLanguage.TELUGU: 190
        }.get(language, 200)
        
        # Generate speech-like audio with varying frequency and amplitude
        audio = np.zeros(duration_samples)
        
        # Add multiple harmonics for more natural sound
        for harmonic in range(1, 4):
            freq = base_freq * harmonic
            amplitude = 0.3 / harmonic  # Decreasing amplitude for higher harmonics
            
            # Add some frequency modulation for speech-like variation
            freq_modulation = 20 * np.sin(2 * np.pi * 3 * t)  # 3 Hz modulation
            phase = 2 * np.pi * (freq + freq_modulation) * t
            
            audio += amplitude * np.sin(phase)
        
        # Add amplitude envelope to simulate speech patterns
        envelope = self._create_speech_envelope(duration_samples, words)
        audio *= envelope
        
        # Add some noise for realism
        noise = 0.02 * np.random.randn(duration_samples)
        audio += noise
        
        # Normalize audio
        audio = audio / np.max(np.abs(audio)) * 0.8
        
        return audio.astype(np.float32)
    
    def _create_speech_envelope(self, duration_samples: int, word_count: int) -> np.ndarray:
        """Create amplitude envelope that simulates speech patterns"""
        envelope = np.ones(duration_samples)
        
        if word_count > 1:
            # Create pauses between words
            words_per_second = word_count / (duration_samples / self.sample_rate)
            pause_frequency = words_per_second * 0.3  # 30% of word rate for pauses
            
            t = np.linspace(0, duration_samples / self.sample_rate, duration_samples)
            
            # Add periodic amplitude reduction for word boundaries
            word_modulation = 0.8 + 0.2 * np.sin(2 * np.pi * pause_frequency * t)
            envelope *= word_modulation
        
        # Add gradual fade in and out
        fade_samples = min(int(0.1 * self.sample_rate), duration_samples // 10)
        
        # Fade in
        envelope[:fade_samples] *= np.linspace(0, 1, fade_samples)
        
        # Fade out
        envelope[-fade_samples:] *= np.linspace(1, 0, fade_samples)
        
        return envelope
    
    def adjust_speech_timing(self, audio: AudioFile, target_duration: float) -> AudioFile:
        """Adjust speech timing to match target duration"""
        try:
            current_duration = audio.duration
            
            if abs(current_duration - target_duration) < 0.1:  # Within 100ms
                return audio
            
            logger.info(f"Adjusting speech timing from {current_duration:.2f}s to {target_duration:.2f}s")
            
            # Calculate stretch factor
            stretch_factor = current_duration / target_duration
            
            # Use librosa for time stretching
            stretched_audio = librosa.effects.time_stretch(
                audio.audio_data, 
                rate=stretch_factor
            )
            
            return AudioFile(stretched_audio, audio.sample_rate)
            
        except Exception as e:
            logger.warning(f"Failed to adjust speech timing: {str(e)}")
            return audio  # Return original if adjustment fails
    
    def synthesize_with_timing(
        self, 
        text: str, 
        language: TargetLanguage, 
        target_duration: float
    ) -> AudioFile:
        """Synthesize speech with specific target duration"""
        # First synthesize normally
        audio = self.synthesize_speech(text, language)
        
        # Then adjust timing if needed
        return self.adjust_speech_timing(audio, target_duration)
    
    def synthesize_segments(
        self, 
        text_segments: List[Dict[str, Any]], 
        language: TargetLanguage
    ) -> AudioFile:
        """Synthesize multiple text segments with timing information"""
        try:
            all_audio_segments = []
            total_duration = 0
            
            for segment in text_segments:
                text = segment.get("text", "")
                start_time = segment.get("start", 0.0)
                end_time = segment.get("end", start_time + 1.0)
                segment_duration = end_time - start_time
                
                if text.strip():
                    # Synthesize segment with target duration
                    audio_segment = self.synthesize_with_timing(text, language, segment_duration)
                    all_audio_segments.append({
                        "audio": audio_segment,
                        "start": start_time,
                        "end": end_time
                    })
                    total_duration = max(total_duration, end_time)
            
            # Combine all segments into single audio file
            combined_audio = self._combine_audio_segments(all_audio_segments, total_duration)
            
            return combined_audio
            
        except Exception as e:
            error_msg = f"Error synthesizing segments: {str(e)}"
            logger.error(error_msg)
            raise VideoProcessingException(error_msg)
    
    def _combine_audio_segments(
        self, 
        audio_segments: List[Dict[str, Any]], 
        total_duration: float
    ) -> AudioFile:
        """Combine multiple audio segments into single audio file"""
        total_samples = int(total_duration * self.sample_rate)
        combined_audio = np.zeros(total_samples, dtype=np.float32)
        
        for segment in audio_segments:
            audio = segment["audio"]
            start_time = segment["start"]
            
            start_sample = int(start_time * self.sample_rate)
            end_sample = start_sample + len(audio.audio_data)
            
            # Ensure we don't exceed the total duration
            end_sample = min(end_sample, total_samples)
            audio_length = end_sample - start_sample
            
            if audio_length > 0:
                combined_audio[start_sample:end_sample] = audio.audio_data[:audio_length]
        
        return AudioFile(combined_audio, self.sample_rate)
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages"""
        return [lang.value for lang in self.language_configs.keys()]
    
    def unload_model(self, language: Optional[TargetLanguage] = None):
        """Unload TTS model(s) to free memory"""
        if language:
            if language in self.models:
                del self.models[language]
                logger.info(f"TTS model for {language.value} unloaded")
        else:
            self.models.clear()
            logger.info("All TTS models unloaded")
        
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about loaded models"""
        return {
            "loaded_models": list(self.models.keys()),
            "supported_languages": self.get_supported_languages(),
            "sample_rate": self.sample_rate,
            "device": "cuda" if torch.cuda.is_available() else "cpu",
            "models_path": str(self.models_path),
            "language_configs": {
                lang.value: {
                    "model_name": config["model_name"],
                    "voice": config["voice"],
                    "language_code": config["language_code"]
                }
                for lang, config in self.language_configs.items()
            }
        }