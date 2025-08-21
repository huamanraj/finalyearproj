import pytest
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime

from app.services.model_manager import ModelManager, ModelStatus, SystemResources
from app.core.exceptions import ModelLoadException

@pytest.fixture
def model_manager():
    """Create ModelManager instance with mocked services"""
    manager = ModelManager()
    
    # Mock all services
    manager.speech_recognition = Mock()
    manager.translation = Mock()
    manager.text_to_speech = Mock()
    
    return manager

@pytest.fixture
def mock_system_resources():
    """Create mock system resources"""
    return SystemResources(
        cpu_percent=45.0,
        memory_percent=60.0,
        memory_available_gb=8.0,
        gpu_available=True,
        gpu_memory_used_mb=2048.0,
        gpu_memory_total_mb=8192.0,
        disk_space_gb=50.0
    )

class TestModelManager:
    
    def test_model_configs_initialization(self, model_manager):
        """Test model configurations are properly initialized"""
        assert "whisper-small" in model_manager.model_configs
        assert "indictrans2-en-indic-1B" in model_manager.model_configs
        assert "indic-tts-hindi" in model_manager.model_configs
        assert "indic-tts-tamil" in model_manager.model_configs
        assert "indic-tts-telugu" in model_manager.model_configs
        
        # Check priorities
        assert model_manager.model_configs["whisper-small"]["priority"] == 1
        assert model_manager.model_configs["indictrans2-en-indic-1B"]["priority"] == 2
        assert model_manager.model_configs["indic-tts-hindi"]["priority"] == 3
    
    def test_model_status_initialization(self, model_manager):
        """Test model status is properly initialized"""
        for model_name in model_manager.model_configs:
            assert model_name in model_manager.model_status
            status = model_manager.model_status[model_name]
            assert isinstance(status, ModelStatus)
            assert status.name == model_name
            assert status.is_loaded is False
            assert status.health_score == 0.0
    
    @pytest.mark.asyncio
    async def test_load_model_success(self, model_manager):
        """Test successful model loading"""
        model_name = "whisper-small"
        
        # Mock memory check
        with patch.object(model_manager, '_check_memory_availability', return_value=True), \
             patch.object(model_manager, '_estimate_model_memory_usage', return_value=1000.0):
            
            # Mock the load method
            model_manager.speech_recognition.load_whisper_model = Mock()
            
            result = await model_manager.load_model(model_name)
            
            assert result is True
            assert model_manager.model_status[model_name].is_loaded is True
            assert model_manager.model_status[model_name].health_score == 1.0
            assert model_manager.model_status[model_name].error_message is None
            model_manager.speech_recognition.load_whisper_model.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_load_model_unknown(self, model_manager):
        """Test loading unknown model"""
        result = await model_manager.load_model("unknown-model")
        
        assert result is False
    
    @pytest.mark.asyncio
    async def test_load_model_already_loaded(self, model_manager):
        """Test loading already loaded model"""
        model_name = "whisper-small"
        model_manager.model_status[model_name].is_loaded = True
        
        result = await model_manager.load_model(model_name)
        
        assert result is True
    
    @pytest.mark.asyncio
    async def test_load_model_with_args(self, model_manager):
        """Test loading model that requires arguments (TTS)"""
        model_name = "indic-tts-hindi"
        
        with patch.object(model_manager, '_check_memory_availability', return_value=True), \
             patch.object(model_manager, '_estimate_model_memory_usage', return_value=2000.0):
            
            # Mock the load method
            model_manager.text_to_speech.load_indic_tts_model = Mock()
            
            result = await model_manager.load_model(model_name)
            
            assert result is True
            # Should be called with TargetLanguage.HINDI
            model_manager.text_to_speech.load_indic_tts_model.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_load_model_insufficient_memory(self, model_manager):
        """Test loading model with insufficient memory"""
        model_name = "whisper-small"
        
        with patch.object(model_manager, '_check_memory_availability', return_value=False), \
             patch.object(model_manager, '_free_memory_for_model') as mock_free_memory:
            
            model_manager.speech_recognition.load_whisper_model = Mock()
            
            with patch.object(model_manager, '_estimate_model_memory_usage', return_value=1000.0):
                result = await model_manager.load_model(model_name)
            
            assert result is True
            mock_free_memory.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_unload_model_success(self, model_manager):
        """Test successful model unloading"""
        model_name = "whisper-small"
        model_manager.model_status[model_name].is_loaded = True
        
        # Mock the unload method
        model_manager.speech_recognition.unload_model = Mock()
        
        result = await model_manager.unload_model(model_name)
        
        assert result is True
        assert model_manager.model_status[model_name].is_loaded is False
        assert model_manager.model_status[model_name].memory_usage_mb == 0.0
        model_manager.speech_recognition.unload_model.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_unload_model_not_loaded(self, model_manager):
        """Test unloading model that's not loaded"""
        model_name = "whisper-small"
        model_manager.model_status[model_name].is_loaded = False
        
        result = await model_manager.unload_model(model_name)
        
        assert result is True
    
    @pytest.mark.asyncio
    async def test_load_all_models(self, model_manager):
        """Test loading all models"""
        with patch.object(model_manager, 'load_model') as mock_load:
            mock_load.return_value = True
            
            results = await model_manager.load_all_models()
            
            assert len(results) == len(model_manager.model_configs)
            assert all(results.values())  # All should be True
            assert mock_load.call_count == len(model_manager.model_configs)
    
    @pytest.mark.asyncio
    async def test_unload_all_models(self, model_manager):
        """Test unloading all models"""
        with patch.object(model_manager, 'unload_model') as mock_unload:
            mock_unload.return_value = True
            
            results = await model_manager.unload_all_models()
            
            assert len(results) == len(model_manager.model_configs)
            assert all(results.values())  # All should be True
            assert mock_unload.call_count == len(model_manager.model_configs)
    
    @pytest.mark.asyncio
    async def test_get_model_health_loaded(self, model_manager):
        """Test getting health of loaded model"""
        model_name = "whisper-small"
        model_manager.model_status[model_name].is_loaded = True
        model_manager.speech_recognition.get_model_info = Mock(return_value={"status": "ok"})
        
        status = await model_manager.get_model_health(model_name)
        
        assert status.name == model_name
        assert status.is_loaded is True
        assert status.health_score == 1.0
    
    @pytest.mark.asyncio
    async def test_get_model_health_unknown(self, model_manager):
        """Test getting health of unknown model"""
        status = await model_manager.get_model_health("unknown-model")
        
        assert status.name == "unknown-model"
        assert status.is_loaded is False
        assert status.error_message == "Unknown model"
        assert status.health_score == 0.0
    
    @pytest.mark.asyncio
    async def test_get_all_model_health(self, model_manager):
        """Test getting health of all models"""
        with patch.object(model_manager, 'get_model_health') as mock_health:
            mock_health.return_value = ModelStatus(
                name="test",
                is_loaded=True,
                load_time=1.0,
                memory_usage_mb=1000.0,
                last_used=datetime.utcnow(),
                error_message=None,
                health_score=1.0
            )
            
            health_status = await model_manager.get_all_model_health()
            
            assert len(health_status) == len(model_manager.model_configs)
            assert mock_health.call_count == len(model_manager.model_configs)
    
    @patch('psutil.cpu_percent')
    @patch('psutil.virtual_memory')
    @patch('psutil.disk_usage')
    @patch('torch.cuda.is_available')
    @pytest.mark.asyncio
    async def test_get_system_resources(
        self, 
        mock_cuda_available,
        mock_disk_usage,
        mock_virtual_memory,
        mock_cpu_percent,
        model_manager
    ):
        """Test getting system resources"""
        # Setup mocks
        mock_cpu_percent.return_value = 45.0
        
        mock_memory = Mock()
        mock_memory.percent = 60.0
        mock_memory.available = 8 * 1024**3  # 8GB
        mock_virtual_memory.return_value = mock_memory
        
        mock_disk = Mock()
        mock_disk.free = 50 * 1024**3  # 50GB
        mock_disk_usage.return_value = mock_disk
        
        mock_cuda_available.return_value = True
        
        with patch('torch.cuda.memory_allocated', return_value=2048 * 1024**2), \
             patch('torch.cuda.get_device_properties') as mock_gpu_props:
            
            mock_props = Mock()
            mock_props.total_memory = 8192 * 1024**2  # 8GB
            mock_gpu_props.return_value = mock_props
            
            resources = await model_manager.get_system_resources()
            
            assert resources.cpu_percent == 45.0
            assert resources.memory_percent == 60.0
            assert resources.memory_available_gb == 8.0
            assert resources.gpu_available is True
            assert resources.gpu_memory_used_mb == 2048.0
            assert resources.gpu_memory_total_mb == 8192.0
            assert resources.disk_space_gb == 50.0
    
    @pytest.mark.asyncio
    async def test_check_memory_availability_sufficient(self, model_manager):
        """Test memory availability check with sufficient memory"""
        with patch.object(model_manager, 'get_system_resources') as mock_resources:
            mock_resources.return_value = SystemResources(
                cpu_percent=45.0,
                memory_percent=60.0,
                memory_available_gb=8.0,  # 8GB available
                gpu_available=True,
                gpu_memory_used_mb=2048.0,
                gpu_memory_total_mb=8192.0,
                disk_space_gb=50.0
            )
            
            result = await model_manager._check_memory_availability(4000)  # Need 4GB
            
            assert result is True
    
    @pytest.mark.asyncio
    async def test_check_memory_availability_insufficient(self, model_manager):
        """Test memory availability check with insufficient memory"""
        with patch.object(model_manager, 'get_system_resources') as mock_resources:
            mock_resources.return_value = SystemResources(
                cpu_percent=45.0,
                memory_percent=90.0,
                memory_available_gb=2.0,  # Only 2GB available
                gpu_available=True,
                gpu_memory_used_mb=2048.0,
                gpu_memory_total_mb=8192.0,
                disk_space_gb=50.0
            )
            
            result = await model_manager._check_memory_availability(4000)  # Need 4GB
            
            assert result is False
    
    @pytest.mark.asyncio
    async def test_perform_health_check(self, model_manager, mock_system_resources):
        """Test comprehensive health check"""
        with patch.object(model_manager, 'get_system_resources', return_value=mock_system_resources), \
             patch.object(model_manager, 'get_all_model_health') as mock_model_health:
            
            mock_model_health.return_value = {
                "whisper-small": ModelStatus(
                    name="whisper-small",
                    is_loaded=True,
                    load_time=1.0,
                    memory_usage_mb=1000.0,
                    last_used=datetime.utcnow(),
                    error_message=None,
                    health_score=1.0
                )
            }
            
            result = await model_manager.perform_health_check()
            
            assert "timestamp" in result
            assert "overall_health_score" in result
            assert "system_resources" in result
            assert "model_health" in result
            assert "issues" in result
            assert "recommendations" in result
            assert result["overall_health_score"] == 1.0
    
    def test_get_model_download_instructions(self, model_manager):
        """Test getting model download instructions"""
        instructions = model_manager.get_model_download_instructions()
        
        assert "whisper-small" in instructions
        assert "indictrans2-en-indic-1B" in instructions
        assert "indic-tts" in instructions
        
        for model_name, info in instructions.items():
            assert "description" in info
            assert "command" in info
            assert "size" in info
            assert "location" in info