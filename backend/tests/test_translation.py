import pytest
from unittest.mock import Mock, patch, MagicMock
import torch

from app.services.translation import TranslationService
from app.models.job import TranslationResult, TargetLanguage
from app.core.exceptions import ModelLoadException, VideoProcessingException

@pytest.fixture
def translation_service():
    """Create TranslationService instance"""
    return TranslationService()

@pytest.fixture
def mock_model():
    """Mock IndictTrans2 model"""
    model = Mock()
    model.generate.return_value = torch.tensor([[1, 2, 3, 4, 5]])
    return model

@pytest.fixture
def mock_tokenizer():
    """Mock tokenizer"""
    tokenizer = Mock()
    tokenizer.return_value = {
        'input_ids': torch.tensor([[1, 2, 3, 4]]),
        'attention_mask': torch.tensor([[1, 1, 1, 1]])
    }
    tokenizer.decode.return_value = "नमस्ते, यह एक परीक्षण अनुवाद है।"
    return tokenizer

@pytest.fixture
def mock_pipeline():
    """Mock translation pipeline"""
    pipeline = Mock()
    pipeline.return_value = [{'translation_text': 'नमस्ते, यह एक परीक्षण अनुवाद है।'}]
    return pipeline

class TestTranslationService:
    
    def test_language_codes_mapping(self, translation_service):
        """Test language code mappings"""
        assert translation_service.language_codes[TargetLanguage.HINDI] == "hin_Deva"
        assert translation_service.language_codes[TargetLanguage.TAMIL] == "tam_Taml"
        assert translation_service.language_codes[TargetLanguage.TELUGU] == "tel_Telu"
    
    @patch('app.services.translation.AutoTokenizer.from_pretrained')
    @patch('app.services.translation.AutoModelForSeq2SeqLM.from_pretrained')
    @patch('app.services.translation.pipeline')
    def test_load_indictrans_model_success(
        self, 
        mock_pipeline_func, 
        mock_model_class, 
        mock_tokenizer_class,
        translation_service, 
        mock_model, 
        mock_tokenizer, 
        mock_pipeline
    ):
        """Test successful model loading"""
        mock_tokenizer_class.return_value = mock_tokenizer
        mock_model_class.return_value = mock_model
        mock_pipeline_func.return_value = mock_pipeline
        
        result = translation_service.load_indictrans_model()
        
        assert result == mock_model
        assert translation_service.model == mock_model
        assert translation_service.tokenizer == mock_tokenizer
        assert translation_service.pipeline == mock_pipeline
    
    @patch('app.services.translation.AutoTokenizer.from_pretrained')
    def test_load_indictrans_model_failure(self, mock_tokenizer_class, translation_service):
        """Test model loading failure"""
        mock_tokenizer_class.side_effect = Exception("Model loading failed")
        
        with pytest.raises(ModelLoadException) as exc_info:
            translation_service.load_indictrans_model()
        
        assert "indictrans2-en-indic-1B" in str(exc_info.value.detail)
    
    def test_preprocess_text(self, translation_service):
        """Test text preprocessing"""
        input_text = "  Hello,  I'll  be  there  soon.  Don't  worry!  "
        expected = "Hello, I will be there soon. Do not worry!"
        
        result = translation_service.preprocess_text(input_text)
        
        assert result == expected
    
    def test_preprocess_text_contractions(self, translation_service):
        """Test contraction handling in preprocessing"""
        test_cases = [
            ("I'll go", "I will go"),
            ("You're right", "You are right"),
            ("I've seen it", "I have seen it"),
            ("He'd like it", "He would like it"),
            ("Don't worry", "Do not worry"),
            ("I'm here", "I am here"),
            ("It's good", "It is good")
        ]
        
        for input_text, expected in test_cases:
            result = translation_service.preprocess_text(input_text)
            assert result == expected
    
    def test_postprocess_translation(self, translation_service):
        """Test translation postprocessing"""
        input_text = "  नमस्ते,   यह   एक   परीक्षण   है।  "
        expected = "नमस्ते, यह एक परीक्षण है।"
        
        result = translation_service.postprocess_translation(input_text, TargetLanguage.HINDI)
        
        assert result == expected
    
    def test_translate_text_empty_input(self, translation_service):
        """Test translation with empty text"""
        with pytest.raises(VideoProcessingException) as exc_info:
            translation_service.translate_text("", TargetLanguage.HINDI)
        
        assert "Empty text" in str(exc_info.value.detail)
    
    @patch('app.services.translation.AutoTokenizer.from_pretrained')
    @patch('app.services.translation.AutoModelForSeq2SeqLM.from_pretrained')
    @patch('app.services.translation.pipeline')
    def test_translate_text_success(
        self, 
        mock_pipeline_func, 
        mock_model_class, 
        mock_tokenizer_class,
        translation_service, 
        mock_model, 
        mock_tokenizer, 
        mock_pipeline
    ):
        """Test successful text translation"""
        # Setup mocks
        mock_tokenizer_class.return_value = mock_tokenizer
        mock_model_class.return_value = mock_model
        mock_pipeline_func.return_value = mock_pipeline
        
        # Test translation
        result = translation_service.translate_text("Hello, this is a test.", TargetLanguage.HINDI)
        
        # Verify result
        assert isinstance(result, TranslationResult)
        assert result.translated_text == "नमस्ते, यह एक परीक्षण अनुवाद है।"
        assert result.source_language == "en"
        assert result.target_language == "hindi"
        assert result.confidence_score > 0.0
        assert result.processing_time > 0.0
    
    def test_translate_text_unsupported_language(self, translation_service):
        """Test translation with unsupported language"""
        # Create a mock unsupported language
        with patch.object(translation_service, 'language_codes', {}):
            with pytest.raises(VideoProcessingException) as exc_info:
                translation_service.translate_text("Hello", TargetLanguage.HINDI)
            
            assert "Unsupported target language" in str(exc_info.value.detail)
    
    def test_calculate_confidence_score(self, translation_service):
        """Test confidence score calculation"""
        source_text = "Hello world"
        translated_text = "नमस्ते दुनिया"
        
        confidence = translation_service._calculate_confidence_score(source_text, translated_text)
        
        assert 0.0 <= confidence <= 1.0
    
    def test_calculate_confidence_score_empty_source(self, translation_service):
        """Test confidence score with empty source text"""
        confidence = translation_service._calculate_confidence_score("", "some translation")
        
        assert confidence == 0.0
    
    def test_get_supported_languages(self, translation_service):
        """Test getting supported languages"""
        languages = translation_service.get_supported_languages()
        
        assert "hindi" in languages
        assert "tamil" in languages
        assert "telugu" in languages
        assert len(languages) == 3
    
    def test_unload_model(self, translation_service, mock_model, mock_tokenizer, mock_pipeline):
        """Test model unloading"""
        translation_service.model = mock_model
        translation_service.tokenizer = mock_tokenizer
        translation_service.pipeline = mock_pipeline
        
        translation_service.unload_model()
        
        assert translation_service.model is None
        assert translation_service.tokenizer is None
        assert translation_service.pipeline is None
    
    def test_get_model_info(self, translation_service):
        """Test getting model information"""
        result = translation_service.get_model_info()
        
        assert "model_name" in result
        assert "is_loaded" in result
        assert "device" in result
        assert "model_path" in result
        assert "supported_languages" in result
        assert "language_codes" in result
        assert result["model_name"] == "ai4bharat/indictrans2-en-indic-1B"
        assert result["is_loaded"] is False
    
    @patch('app.services.translation.AutoTokenizer.from_pretrained')
    @patch('app.services.translation.AutoModelForSeq2SeqLM.from_pretrained')
    @patch('app.services.translation.pipeline')
    def test_translate_batch(
        self, 
        mock_pipeline_func, 
        mock_model_class, 
        mock_tokenizer_class,
        translation_service, 
        mock_model, 
        mock_tokenizer, 
        mock_pipeline
    ):
        """Test batch translation"""
        # Setup mocks
        mock_tokenizer_class.return_value = mock_tokenizer
        mock_model_class.return_value = mock_model
        mock_pipeline_func.return_value = mock_pipeline
        
        texts = ["Hello", "World", "Test"]
        results = translation_service.translate_batch(texts, TargetLanguage.HINDI)
        
        assert len(results) == 3
        for result in results:
            assert isinstance(result, TranslationResult)