import os
import psutil
import torch
import logging
import time
import asyncio
from typing import Dict, Any, Optional, List
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime

from app.services.speech_recognition import SpeechRecognitionService
from app.services.translation import TranslationService
from app.services.text_to_speech import TextToSpeechService
from app.core.config import settings
from app.core.exceptions import ModelLoadException

logger = logging.getLogger(__name__)

@dataclass
class ModelStatus:
    name: str
    is_loaded: bool
    load_time: Optional[float]
    memory_usage_mb: float
    last_used: Optional[datetime]
    error_message: Optional[str]
    health_score: float  # 0.0 to 1.0

@dataclass
class SystemResources:
    cpu_percent: float
    memory_percent: float
    memory_available_gb: float
    gpu_available: bool
    gpu_memory_used_mb: float
    gpu_memory_total_mb: float
    disk_space_gb: float

class ModelManager:
    def __init__(self):
        self.speech_recognition = SpeechRecognitionService()
        self.translation = TranslationService()
        self.text_to_speech = TextToSpeechService()
        
        self.model_status: Dict[str, ModelStatus] = {}
        self.last_health_check = None
        self.health_check_interval = 300  # 5 minutes
        
        # Model configurations
        self.model_configs = {
            "whisper-small": {
                "service": self.speech_recognition,
                "load_method": "load_whisper_model",
                "unload_method": "unload_model",
                "info_method": "get_model_info",
                "required_memory_mb": 1000,
                "priority": 1
            },
            "indictrans2-en-indic-1B": {
                "service": self.translation,
                "load_method": "load_indictrans_model",
                "unload_method": "unload_model",
                "info_method": "get_model_info",
                "required_memory_mb": 4000,
                "priority": 2
            },
            "indic-tts-hindi": {
                "service": self.text_to_speech,
                "load_method": "load_indic_tts_model",
                "unload_method": "unload_model",
                "info_method": "get_model_info",
                "required_memory_mb": 2000,
                "priority": 3,
                "load_args": ["hindi"]
            },
            "indic-tts-tamil": {
                "service": self.text_to_speech,
                "load_method": "load_indic_tts_model",
                "unload_method": "unload_model",
                "info_method": "get_model_info",
                "required_memory_mb": 2000,
                "priority": 3,
                "load_args": ["tamil"]
            },
            "indic-tts-telugu": {
                "service": self.text_to_speech,
                "load_method": "load_indic_tts_model",
                "unload_method": "unload_model",
                "info_method": "get_model_info",
                "required_memory_mb": 2000,
                "priority": 3,
                "load_args": ["telugu"]
            }
        }
        
        # Initialize model status
        for model_name in self.model_configs:
            self.model_status[model_name] = ModelStatus(
                name=model_name,
                is_loaded=False,
                load_time=None,
                memory_usage_mb=0.0,
                last_used=None,
                error_message=None,
                health_score=0.0
            )
    
    async def load_model(self, model_name: str) -> bool:
        """Load a specific model"""
        try:
            if model_name not in self.model_configs:
                raise ModelLoadException(f"Unknown model: {model_name}")
            
            config = self.model_configs[model_name]
            status = self.model_status[model_name]
            
            if status.is_loaded:
                logger.info(f"Model {model_name} is already loaded")
                return True
            
            logger.info(f"Loading model: {model_name}")
            start_time = time.time()
            
            # Check if we have enough memory
            if not await self._check_memory_availability(config["required_memory_mb"]):
                # Try to free up memory by unloading lower priority models
                await self._free_memory_for_model(config["required_memory_mb"], config["priority"])
            
            # Load the model
            service = config["service"]
            load_method = getattr(service, config["load_method"])
            
            if "load_args" in config:
                # For models that need arguments (like TTS language models)
                from app.models.job import TargetLanguage
                lang_map = {
                    "hindi": TargetLanguage.HINDI,
                    "tamil": TargetLanguage.TAMIL,
                    "telugu": TargetLanguage.TELUGU
                }
                args = [lang_map.get(arg, arg) for arg in config["load_args"]]
                load_method(*args)
            else:
                load_method()
            
            load_time = time.time() - start_time
            
            # Update status
            status.is_loaded = True
            status.load_time = load_time
            status.last_used = datetime.utcnow()
            status.error_message = None
            status.health_score = 1.0
            status.memory_usage_mb = await self._estimate_model_memory_usage(model_name)
            
            logger.info(f"Model {model_name} loaded successfully in {load_time:.2f} seconds")
            return True
            
        except Exception as e:
            error_msg = f"Failed to load model {model_name}: {str(e)}"
            logger.error(error_msg)
            
            # Update status with error
            status = self.model_status[model_name]
            status.is_loaded = False
            status.error_message = error_msg
            status.health_score = 0.0
            
            return False
    
    async def unload_model(self, model_name: str) -> bool:
        """Unload a specific model"""
        try:
            if model_name not in self.model_configs:
                logger.warning(f"Unknown model: {model_name}")
                return False
            
            config = self.model_configs[model_name]
            status = self.model_status[model_name]
            
            if not status.is_loaded:
                logger.info(f"Model {model_name} is not loaded")
                return True
            
            logger.info(f"Unloading model: {model_name}")
            
            # Unload the model
            service = config["service"]
            unload_method = getattr(service, config["unload_method"])
            
            if "load_args" in config:
                # For TTS models, pass the language argument
                from app.models.job import TargetLanguage
                lang_map = {
                    "hindi": TargetLanguage.HINDI,
                    "tamil": TargetLanguage.TAMIL,
                    "telugu": TargetLanguage.TELUGU
                }
                args = [lang_map.get(arg, arg) for arg in config["load_args"]]
                unload_method(*args)
            else:
                unload_method()
            
            # Update status
            status.is_loaded = False
            status.memory_usage_mb = 0.0
            status.health_score = 0.0
            
            logger.info(f"Model {model_name} unloaded successfully")
            return True
            
        except Exception as e:
            error_msg = f"Failed to unload model {model_name}: {str(e)}"
            logger.error(error_msg)
            
            # Update status with error
            status = self.model_status[model_name]
            status.error_message = error_msg
            status.health_score = 0.0
            
            return False
    
    async def load_all_models(self) -> Dict[str, bool]:
        """Load all models"""
        results = {}
        
        # Sort models by priority
        sorted_models = sorted(
            self.model_configs.items(),
            key=lambda x: x[1]["priority"]
        )
        
        for model_name, config in sorted_models:
            results[model_name] = await self.load_model(model_name)
            
            # Add delay between model loads to prevent memory spikes
            await asyncio.sleep(1)
        
        return results
    
    async def unload_all_models(self) -> Dict[str, bool]:
        """Unload all models"""
        results = {}
        
        for model_name in self.model_configs:
            results[model_name] = await self.unload_model(model_name)
        
        return results
    
    async def get_model_health(self, model_name: str) -> ModelStatus:
        """Get health status of a specific model"""
        if model_name not in self.model_status:
            return ModelStatus(
                name=model_name,
                is_loaded=False,
                load_time=None,
                memory_usage_mb=0.0,
                last_used=None,
                error_message="Unknown model",
                health_score=0.0
            )
        
        status = self.model_status[model_name]
        
        # Update health score based on various factors
        if status.is_loaded and not status.error_message:
            # Check if model is responsive
            try:
                config = self.model_configs[model_name]
                service = config["service"]
                info_method = getattr(service, config["info_method"])
                model_info = info_method()
                
                # Model is responsive
                status.health_score = 1.0
                
            except Exception as e:
                # Model is loaded but not responsive
                status.health_score = 0.5
                status.error_message = f"Model not responsive: {str(e)}"
        
        return status
    
    async def get_all_model_health(self) -> Dict[str, ModelStatus]:
        """Get health status of all models"""
        health_status = {}
        
        for model_name in self.model_configs:
            health_status[model_name] = await self.get_model_health(model_name)
        
        return health_status
    
    async def get_system_resources(self) -> SystemResources:
        """Get current system resource usage"""
        # CPU and Memory
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        memory_available_gb = memory.available / (1024**3)
        
        # Disk space
        disk = psutil.disk_usage(settings.MODELS_PATH)
        disk_space_gb = disk.free / (1024**3)
        
        # GPU information
        gpu_available = torch.cuda.is_available()
        gpu_memory_used_mb = 0.0
        gpu_memory_total_mb = 0.0
        
        if gpu_available:
            try:
                gpu_memory_used_mb = torch.cuda.memory_allocated() / (1024**2)
                gpu_memory_total_mb = torch.cuda.get_device_properties(0).total_memory / (1024**2)
            except Exception as e:
                logger.warning(f"Failed to get GPU memory info: {str(e)}")
        
        return SystemResources(
            cpu_percent=cpu_percent,
            memory_percent=memory_percent,
            memory_available_gb=memory_available_gb,
            gpu_available=gpu_available,
            gpu_memory_used_mb=gpu_memory_used_mb,
            gpu_memory_total_mb=gpu_memory_total_mb,
            disk_space_gb=disk_space_gb
        )
    
    async def _check_memory_availability(self, required_mb: float) -> bool:
        """Check if enough memory is available for a model"""
        resources = await self.get_system_resources()
        available_mb = resources.memory_available_gb * 1024
        
        return available_mb >= required_mb
    
    async def _free_memory_for_model(self, required_mb: float, model_priority: int):
        """Free memory by unloading lower priority models"""
        logger.info(f"Attempting to free {required_mb}MB memory")
        
        # Find loaded models with lower priority
        candidates = []
        for model_name, config in self.model_configs.items():
            status = self.model_status[model_name]
            if status.is_loaded and config["priority"] > model_priority:
                candidates.append((model_name, config["priority"], status.memory_usage_mb))
        
        # Sort by priority (higher priority = less important)
        candidates.sort(key=lambda x: x[1], reverse=True)
        
        freed_memory = 0.0
        for model_name, priority, memory_usage in candidates:
            if freed_memory >= required_mb:
                break
            
            logger.info(f"Unloading {model_name} to free memory")
            if await self.unload_model(model_name):
                freed_memory += memory_usage
        
        logger.info(f"Freed {freed_memory}MB memory")
    
    async def _estimate_model_memory_usage(self, model_name: str) -> float:
        """Estimate memory usage of a loaded model"""
        try:
            config = self.model_configs[model_name]
            
            # For now, return the configured required memory
            # In a real implementation, you could measure actual memory usage
            return config["required_memory_mb"]
            
        except Exception:
            return 0.0
    
    async def perform_health_check(self) -> Dict[str, Any]:
        """Perform comprehensive health check"""
        logger.info("Performing model health check")
        
        # Get system resources
        resources = await self.get_system_resources()
        
        # Get model health
        model_health = await self.get_all_model_health()
        
        # Calculate overall health score
        loaded_models = [status for status in model_health.values() if status.is_loaded]
        if loaded_models:
            overall_health = sum(status.health_score for status in loaded_models) / len(loaded_models)
        else:
            overall_health = 0.0
        
        # Check for issues
        issues = []
        
        if resources.memory_percent > 90:
            issues.append("High memory usage")
        
        if resources.cpu_percent > 90:
            issues.append("High CPU usage")
        
        if resources.disk_space_gb < 1:
            issues.append("Low disk space")
        
        failed_models = [name for name, status in model_health.items() if status.error_message]
        if failed_models:
            issues.append(f"Failed models: {', '.join(failed_models)}")
        
        self.last_health_check = datetime.utcnow()
        
        return {
            "timestamp": self.last_health_check.isoformat(),
            "overall_health_score": overall_health,
            "system_resources": resources.__dict__,
            "model_health": {name: status.__dict__ for name, status in model_health.items()},
            "issues": issues,
            "recommendations": self._generate_recommendations(resources, model_health)
        }
    
    def _generate_recommendations(
        self, 
        resources: SystemResources, 
        model_health: Dict[str, ModelStatus]
    ) -> List[str]:
        """Generate recommendations based on health check"""
        recommendations = []
        
        if resources.memory_percent > 80:
            recommendations.append("Consider unloading unused models to free memory")
        
        if resources.cpu_percent > 80:
            recommendations.append("High CPU usage detected, consider reducing concurrent jobs")
        
        if resources.disk_space_gb < 5:
            recommendations.append("Low disk space, consider cleaning up temporary files")
        
        failed_models = [name for name, status in model_health.items() if status.error_message]
        if failed_models:
            recommendations.append(f"Reload failed models: {', '.join(failed_models)}")
        
        if not resources.gpu_available:
            recommendations.append("GPU not available, processing will be slower on CPU")
        
        return recommendations
    
    async def auto_manage_models(self):
        """Automatically manage models based on usage and resources"""
        try:
            resources = await self.get_system_resources()
            
            # If memory usage is high, unload least recently used models
            if resources.memory_percent > 85:
                logger.info("High memory usage, unloading least recently used models")
                
                # Find least recently used loaded models
                loaded_models = [
                    (name, status) for name, status in self.model_status.items() 
                    if status.is_loaded and status.last_used
                ]
                
                # Sort by last used time (oldest first)
                loaded_models.sort(key=lambda x: x[1].last_used or datetime.min)
                
                # Unload oldest models until memory usage is acceptable
                for model_name, status in loaded_models:
                    if resources.memory_percent <= 75:
                        break
                    
                    await self.unload_model(model_name)
                    resources = await self.get_system_resources()
        
        except Exception as e:
            logger.error(f"Error in auto model management: {str(e)}")
    
    def get_model_download_instructions(self) -> Dict[str, Dict[str, str]]:
        """Get instructions for downloading required models"""
        return {
            "whisper-small": {
                "description": "OpenAI Whisper small model for speech recognition",
                "command": "python -c \"import whisper; whisper.load_model('small')\"",
                "size": "~461 MB",
                "location": f"{settings.MODELS_PATH}/whisper/"
            },
            "indictrans2-en-indic-1B": {
                "description": "AI4Bharat IndictTrans2 model for English to Indic language translation",
                "command": "huggingface-cli download ai4bharat/indictrans2-en-indic-1B",
                "size": "~4.2 GB",
                "location": f"{settings.MODELS_PATH}/translation/indictrans2-en-indic-1B/"
            },
            "indic-tts": {
                "description": "Indic TTS models for Hindi, Tamil, and Telugu",
                "command": "# Download instructions will be provided based on chosen TTS implementation",
                "size": "~2 GB per language",
                "location": f"{settings.MODELS_PATH}/tts/"
            }
        }