import whisper
import torch
import logging
import os
import time
from typing import List, Optional, Dict, Any
from pathlib import Path
import librosa
import numpy as np

from app.models.job import TranscriptionResult, TranscriptionSegment
from app.core.exceptions import ModelLoadException, VideoProcessingException
from app.core.config import settings

logger = logging.getLogger(__name__)

class AudioChunk:
    def __init__(self, audio_data: np.ndarray, start_time: float, end_time: float):
        self.audio_data = audio_data
        self.start_time = start_time
        self.end_time = end_time
        self.duration = end_time - start_time

class SpeechRecognitionService:
    def __init__(self, model_name: str = "small"):
        self.model_name = model_name
        self.model: Optional[whisper.Whisper] = None
        self.model_path = Path(settings.MODELS_PATH) / "whisper"
        self.chunk_duration = 30.0  # 30 seconds per chunk for optimal processing
        self.overlap_duration = 2.0  # 2 seconds overlap between chunks
        
        # Create models directory if it doesn't exist
        self.model_path.mkdir(parents=True, exist_ok=True)
    
    def load_whisper_model(self) -> whisper.Whisper:
        """Load Whisper model with error handling"""
        try:
            logger.info(f"Loading Whisper model: {self.model_name}")
            start_time = time.time()
            
            # Check if CUDA is available
            device = "cuda" if torch.cuda.is_available() else "cpu"
            logger.info(f"Using device: {device}")
            
            # Load model
            self.model = whisper.load_model(
                self.model_name,
                device=device,
                download_root=str(self.model_path)
            )
            
            load_time = time.time() - start_time
            logger.info(f"Whisper model loaded successfully in {load_time:.2f} seconds")
            
            return self.model
            
        except Exception as e:
            error_msg = f"Failed to load Whisper model '{self.model_name}': {str(e)}"
            logger.error(error_msg)
            raise ModelLoadException(f"whisper-{self.model_name}")
    
    def get_model(self) -> whisper.Whisper:
        """Get loaded model or load if not already loaded"""
        if self.model is None:
            self.model = self.load_whisper_model()
        return self.model
    
    def transcribe_audio(self, audio_path: str) -> TranscriptionResult:
        """Transcribe audio file to text using Whisper"""
        try:
            if not os.path.exists(audio_path):
                raise VideoProcessingException(f"Audio file not found: {audio_path}")
            
            logger.info(f"Starting transcription of: {audio_path}")
            start_time = time.time()
            
            # Get model
            model = self.get_model()
            
            # Load and preprocess audio
            audio_data, sample_rate = librosa.load(audio_path, sr=16000)
            
            # Check if audio is too long and needs chunking
            audio_duration = len(audio_data) / sample_rate
            
            if audio_duration > self.chunk_duration:
                logger.info(f"Audio duration ({audio_duration:.2f}s) exceeds chunk size, using chunked processing")
                return self._transcribe_chunked_audio(audio_data, sample_rate)
            else:
                return self._transcribe_single_audio(audio_path, audio_data, sample_rate)
                
        except Exception as e:
            error_msg = f"Error during transcription: {str(e)}"
            logger.error(error_msg)
            raise VideoProcessingException(error_msg)
    
    def _transcribe_single_audio(
        self, 
        audio_path: str, 
        audio_data: np.ndarray, 
        sample_rate: int
    ) -> TranscriptionResult:
        """Transcribe single audio file without chunking"""
        start_time = time.time()
        model = self.get_model()
        
        # Transcribe using Whisper
        result = model.transcribe(
            audio_path,
            language="en",  # Assuming English input
            task="transcribe",
            verbose=False
        )
        
        processing_time = time.time() - start_time
        
        # Extract segments
        segments = []
        for segment in result.get("segments", []):
            segments.append(TranscriptionSegment(
                start=segment["start"],
                end=segment["end"],
                text=segment["text"].strip(),
                confidence=segment.get("avg_logprob", 0.0)
            ))
        
        # Calculate overall confidence
        overall_confidence = np.mean([seg.confidence for seg in segments]) if segments else 0.0
        
        return TranscriptionResult(
            text=result["text"].strip(),
            confidence=overall_confidence,
            segments=segments,
            language_detected=result.get("language", "en"),
            processing_time=processing_time
        )
    
    def _transcribe_chunked_audio(
        self, 
        audio_data: np.ndarray, 
        sample_rate: int
    ) -> TranscriptionResult:
        """Transcribe long audio by splitting into chunks"""
        chunks = self.chunk_audio_for_processing(audio_data, sample_rate)
        
        all_segments = []
        all_text_parts = []
        processing_times = []
        
        model = self.get_model()
        
        for i, chunk in enumerate(chunks):
            logger.info(f"Processing chunk {i+1}/{len(chunks)} ({chunk.start_time:.1f}s - {chunk.end_time:.1f}s)")
            
            start_time = time.time()
            
            # Transcribe chunk
            result = model.transcribe(
                chunk.audio_data,
                language="en",
                task="transcribe",
                verbose=False
            )
            
            chunk_processing_time = time.time() - start_time
            processing_times.append(chunk_processing_time)
            
            # Adjust segment timestamps to global timeline
            for segment in result.get("segments", []):
                adjusted_segment = TranscriptionSegment(
                    start=segment["start"] + chunk.start_time,
                    end=segment["end"] + chunk.start_time,
                    text=segment["text"].strip(),
                    confidence=segment.get("avg_logprob", 0.0)
                )
                all_segments.append(adjusted_segment)
            
            # Collect text
            if result["text"].strip():
                all_text_parts.append(result["text"].strip())
        
        # Combine results
        full_text = " ".join(all_text_parts)
        total_processing_time = sum(processing_times)
        overall_confidence = np.mean([seg.confidence for seg in all_segments]) if all_segments else 0.0
        
        return TranscriptionResult(
            text=full_text,
            confidence=overall_confidence,
            segments=all_segments,
            language_detected="en",
            processing_time=total_processing_time
        )
    
    def chunk_audio_for_processing(
        self, 
        audio_data: np.ndarray, 
        sample_rate: int
    ) -> List[AudioChunk]:
        """Split audio into overlapping chunks for processing"""
        chunks = []
        audio_duration = len(audio_data) / sample_rate
        
        chunk_samples = int(self.chunk_duration * sample_rate)
        overlap_samples = int(self.overlap_duration * sample_rate)
        step_samples = chunk_samples - overlap_samples
        
        start_sample = 0
        
        while start_sample < len(audio_data):
            end_sample = min(start_sample + chunk_samples, len(audio_data))
            
            chunk_audio = audio_data[start_sample:end_sample]
            start_time = start_sample / sample_rate
            end_time = end_sample / sample_rate
            
            chunks.append(AudioChunk(chunk_audio, start_time, end_time))
            
            # Break if we've reached the end
            if end_sample >= len(audio_data):
                break
                
            start_sample += step_samples
        
        logger.info(f"Split audio ({audio_duration:.2f}s) into {len(chunks)} chunks")
        return chunks
    
    def get_supported_languages(self) -> List[str]:
        """Get list of languages supported by Whisper"""
        return list(whisper.tokenizer.LANGUAGES.keys())
    
    def detect_language(self, audio_path: str) -> Dict[str, Any]:
        """Detect the language of audio file"""
        try:
            model = self.get_model()
            
            # Load audio for language detection
            audio = whisper.load_audio(audio_path)
            audio = whisper.pad_or_trim(audio)
            
            # Make log-Mel spectrogram and move to the same device as the model
            mel = whisper.log_mel_spectrogram(audio).to(model.device)
            
            # Detect the spoken language
            _, probs = model.detect_language(mel)
            detected_language = max(probs, key=probs.get)
            
            return {
                "language": detected_language,
                "confidence": probs[detected_language],
                "all_probabilities": dict(sorted(probs.items(), key=lambda x: x[1], reverse=True)[:5])
            }
            
        except Exception as e:
            logger.error(f"Error detecting language: {str(e)}")
            return {
                "language": "en",
                "confidence": 0.0,
                "all_probabilities": {}
            }
    
    def unload_model(self):
        """Unload model to free memory"""
        if self.model is not None:
            del self.model
            self.model = None
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            logger.info("Whisper model unloaded")
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model"""
        return {
            "model_name": self.model_name,
            "is_loaded": self.model is not None,
            "device": "cuda" if torch.cuda.is_available() else "cpu",
            "model_path": str(self.model_path),
            "supported_languages": len(self.get_supported_languages())
        }