import torch
import logging
import time
import re
from typing import Dict, Any, Optional
from pathlib import Path
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline

from app.models.job import TranslationResult, TargetLanguage
from app.core.exceptions import ModelLoadException, VideoProcessingException
from app.core.config import settings

logger = logging.getLogger(__name__)

class TranslationService:
    def __init__(self):
        self.model_name = "ai4bharat/indictrans2-en-indic-1B"
        self.model: Optional[AutoModelForSeq2SeqLM] = None
        self.tokenizer: Optional[AutoTokenizer] = None
        self.pipeline: Optional[pipeline] = None
        self.model_path = Path(settings.MODELS_PATH) / "translation" / "indictrans2-en-indic-1B"
        
        # Language mappings for IndictTrans2
        self.language_codes = {
            TargetLanguage.HINDI: "hin_Deva",
            TargetLanguage.TAMIL: "tam_Taml", 
            TargetLanguage.TELUGU: "tel_Telu"
        }
        
        # Create models directory if it doesn't exist
        self.model_path.mkdir(parents=True, exist_ok=True)
    
    def load_indictrans_model(self) -> AutoModelForSeq2SeqLM:
        """Load IndictTrans2 model and tokenizer"""
        try:
            logger.info(f"Loading IndictTrans2 model: {self.model_name}")
            start_time = time.time()
            
            # Check if CUDA is available
            device = "cuda" if torch.cuda.is_available() else "cpu"
            logger.info(f"Using device: {device}")
            
            # Load tokenizer
            logger.info("Loading tokenizer...")
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                cache_dir=str(self.model_path),
                trust_remote_code=True
            )
            
            # Load model
            logger.info("Loading model...")
            self.model = AutoModelForSeq2SeqLM.from_pretrained(
                self.model_name,
                cache_dir=str(self.model_path),
                trust_remote_code=True,
                torch_dtype=torch.float16 if device == "cuda" else torch.float32,
                device_map="auto" if device == "cuda" else None
            )
            
            # Create translation pipeline
            self.pipeline = pipeline(
                "translation",
                model=self.model,
                tokenizer=self.tokenizer,
                device=0 if device == "cuda" else -1,
                torch_dtype=torch.float16 if device == "cuda" else torch.float32
            )
            
            load_time = time.time() - start_time
            logger.info(f"IndictTrans2 model loaded successfully in {load_time:.2f} seconds")
            
            return self.model
            
        except Exception as e:
            error_msg = f"Failed to load IndictTrans2 model: {str(e)}"
            logger.error(error_msg)
            raise ModelLoadException("indictrans2-en-indic-1B")
    
    def get_model(self) -> AutoModelForSeq2SeqLM:
        """Get loaded model or load if not already loaded"""
        if self.model is None or self.tokenizer is None:
            self.model = self.load_indictrans_model()
        return self.model
    
    def preprocess_text(self, text: str) -> str:
        """Preprocess text before translation"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Handle common abbreviations and contractions
        text = text.replace("'ll", " will")
        text = text.replace("'re", " are")
        text = text.replace("'ve", " have")
        text = text.replace("'d", " would")
        text = text.replace("n't", " not")
        text = text.replace("'m", " am")
        text = text.replace("'s", " is")
        
        # Remove or replace problematic characters
        text = text.replace('"', "'")
        text = text.replace('"', "'")
        text = text.replace('"', "'")
        text = text.replace('—', '-')
        text = text.replace('–', '-')
        
        return text
    
    def postprocess_translation(self, translation: str, target_language: TargetLanguage) -> str:
        """Postprocess translated text"""
        # Remove extra whitespace
        translation = re.sub(r'\s+', ' ', translation.strip())
        
        # Language-specific postprocessing
        if target_language == TargetLanguage.HINDI:
            # Hindi-specific postprocessing
            translation = self._postprocess_hindi(translation)
        elif target_language == TargetLanguage.TAMIL:
            # Tamil-specific postprocessing
            translation = self._postprocess_tamil(translation)
        elif target_language == TargetLanguage.TELUGU:
            # Telugu-specific postprocessing
            translation = self._postprocess_telugu(translation)
        
        return translation
    
    def _postprocess_hindi(self, text: str) -> str:
        """Hindi-specific postprocessing"""
        # Add any Hindi-specific text cleaning here
        return text
    
    def _postprocess_tamil(self, text: str) -> str:
        """Tamil-specific postprocessing"""
        # Add any Tamil-specific text cleaning here
        return text
    
    def _postprocess_telugu(self, text: str) -> str:
        """Telugu-specific postprocessing"""
        # Add any Telugu-specific text cleaning here
        return text
    
    def translate_text(self, text: str, target_language: TargetLanguage) -> TranslationResult:
        """Translate English text to target Indian language"""
        try:
            if not text.strip():
                raise VideoProcessingException("Empty text provided for translation")
            
            logger.info(f"Translating text to {target_language.value}: {text[:100]}...")
            start_time = time.time()
            
            # Get model and pipeline
            self.get_model()
            
            if self.pipeline is None:
                raise VideoProcessingException("Translation pipeline not initialized")
            
            # Preprocess text
            preprocessed_text = self.preprocess_text(text)
            
            # Get target language code
            target_lang_code = self.language_codes.get(target_language)
            if not target_lang_code:
                raise VideoProcessingException(f"Unsupported target language: {target_language}")
            
            # Prepare input with language code
            input_text = f"<2{target_lang_code}> {preprocessed_text}"
            
            # Perform translation
            try:
                result = self.pipeline(
                    input_text,
                    max_length=512,
                    num_beams=4,
                    do_sample=False,
                    early_stopping=True
                )
                
                translated_text = result[0]['translation_text']
                
            except Exception as e:
                # Fallback to direct model inference if pipeline fails
                logger.warning(f"Pipeline failed, using direct model inference: {str(e)}")
                translated_text = self._translate_with_model_direct(input_text)
            
            # Postprocess translation
            final_translation = self.postprocess_translation(translated_text, target_language)
            
            processing_time = time.time() - start_time
            
            # Calculate confidence score (simplified)
            confidence_score = self._calculate_confidence_score(text, final_translation)
            
            logger.info(f"Translation completed in {processing_time:.2f} seconds")
            
            return TranslationResult(
                translated_text=final_translation,
                source_language="en",
                target_language=target_language.value,
                confidence_score=confidence_score,
                processing_time=processing_time
            )
            
        except Exception as e:
            error_msg = f"Error during translation: {str(e)}"
            logger.error(error_msg)
            raise VideoProcessingException(error_msg)
    
    def _translate_with_model_direct(self, input_text: str) -> str:
        """Direct model inference as fallback"""
        if self.model is None or self.tokenizer is None:
            raise VideoProcessingException("Model or tokenizer not loaded")
        
        # Tokenize input
        inputs = self.tokenizer(
            input_text,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=512
        )
        
        # Move to device
        device = next(self.model.parameters()).device
        inputs = {k: v.to(device) for k, v in inputs.items()}
        
        # Generate translation
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_length=512,
                num_beams=4,
                do_sample=False,
                early_stopping=True
            )
        
        # Decode output
        translated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        return translated_text
    
    def _calculate_confidence_score(self, source_text: str, translated_text: str) -> float:
        """Calculate a simple confidence score for translation"""
        # This is a simplified confidence calculation
        # In a real implementation, you might use model logits or other metrics
        
        source_length = len(source_text.split())
        translated_length = len(translated_text.split())
        
        if source_length == 0:
            return 0.0
        
        # Length ratio as a simple confidence indicator
        length_ratio = min(translated_length / source_length, source_length / translated_length)
        
        # Base confidence (can be improved with actual model confidence)
        base_confidence = 0.8
        
        # Adjust based on length ratio
        confidence = base_confidence * length_ratio
        
        return min(max(confidence, 0.0), 1.0)
    
    def translate_batch(self, texts: list[str], target_language: TargetLanguage) -> list[TranslationResult]:
        """Translate multiple texts in batch"""
        results = []
        
        for text in texts:
            try:
                result = self.translate_text(text, target_language)
                results.append(result)
            except Exception as e:
                logger.error(f"Error translating text '{text[:50]}...': {str(e)}")
                # Add failed result
                results.append(TranslationResult(
                    translated_text="",
                    source_language="en",
                    target_language=target_language.value,
                    confidence_score=0.0,
                    processing_time=0.0
                ))
        
        return results
    
    def get_supported_languages(self) -> list[str]:
        """Get list of supported target languages"""
        return [lang.value for lang in TargetLanguage]
    
    def unload_model(self):
        """Unload model to free memory"""
        if self.model is not None:
            del self.model
            self.model = None
        
        if self.tokenizer is not None:
            del self.tokenizer
            self.tokenizer = None
        
        if self.pipeline is not None:
            del self.pipeline
            self.pipeline = None
        
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        logger.info("IndictTrans2 model unloaded")
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model"""
        return {
            "model_name": self.model_name,
            "is_loaded": self.model is not None,
            "device": "cuda" if torch.cuda.is_available() else "cpu",
            "model_path": str(self.model_path),
            "supported_languages": self.get_supported_languages(),
            "language_codes": {lang.value: code for lang, code in self.language_codes.items()}
        }