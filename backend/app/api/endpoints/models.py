from fastapi import APIRouter, HTTPException, status, Depends
from typing import Dict, Any, List

from app.services.model_manager import ModelManager

router = APIRouter()

def get_model_manager() -> ModelManager:
    return ModelManager()

@router.post("/health")
async def check_model_health(
    model_manager: ModelManager = Depends(get_model_manager)
) -> Dict[str, Any]:
    """
    Check status and availability of local AI models
    """
    return await model_manager.perform_health_check()

@router.get("/status")
async def get_model_status(
    model_manager: ModelManager = Depends(get_model_manager)
) -> Dict[str, Any]:
    """
    Get current status of all models
    """
    model_health = await model_manager.get_all_model_health()
    system_resources = await model_manager.get_system_resources()
    
    return {
        "models": {name: status.__dict__ for name, status in model_health.items()},
        "system_resources": system_resources.__dict__
    }

@router.post("/load/{model_name}")
async def load_model(
    model_name: str,
    model_manager: ModelManager = Depends(get_model_manager)
) -> Dict[str, Any]:
    """
    Load a specific model
    """
    success = await model_manager.load_model(model_name)
    
    if success:
        return {"message": f"Model {model_name} loaded successfully"}
    else:
        status = await model_manager.get_model_health(model_name)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to load model {model_name}: {status.error_message}"
        )

@router.post("/unload/{model_name}")
async def unload_model(
    model_name: str,
    model_manager: ModelManager = Depends(get_model_manager)
) -> Dict[str, Any]:
    """
    Unload a specific model
    """
    success = await model_manager.unload_model(model_name)
    
    if success:
        return {"message": f"Model {model_name} unloaded successfully"}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to unload model {model_name}"
        )

@router.post("/load-all")
async def load_all_models(
    model_manager: ModelManager = Depends(get_model_manager)
) -> Dict[str, Any]:
    """
    Load all models
    """
    results = await model_manager.load_all_models()
    
    successful = [name for name, success in results.items() if success]
    failed = [name for name, success in results.items() if not success]
    
    return {
        "message": f"Loaded {len(successful)} models successfully",
        "successful": successful,
        "failed": failed,
        "results": results
    }

@router.post("/unload-all")
async def unload_all_models(
    model_manager: ModelManager = Depends(get_model_manager)
) -> Dict[str, Any]:
    """
    Unload all models
    """
    results = await model_manager.unload_all_models()
    
    successful = [name for name, success in results.items() if success]
    failed = [name for name, success in results.items() if not success]
    
    return {
        "message": f"Unloaded {len(successful)} models successfully",
        "successful": successful,
        "failed": failed,
        "results": results
    }

@router.get("/resources")
async def get_system_resources(
    model_manager: ModelManager = Depends(get_model_manager)
) -> Dict[str, Any]:
    """
    Get current system resource usage
    """
    resources = await model_manager.get_system_resources()
    return resources.__dict__

@router.get("/download-instructions")
async def get_download_instructions(
    model_manager: ModelManager = Depends(get_model_manager)
) -> Dict[str, Dict[str, str]]:
    """
    Get instructions for downloading required models
    """
    return model_manager.get_model_download_instructions()

@router.post("/auto-manage")
async def auto_manage_models(
    model_manager: ModelManager = Depends(get_model_manager)
) -> Dict[str, str]:
    """
    Automatically manage models based on resource usage
    """
    await model_manager.auto_manage_models()
    return {"message": "Auto model management completed"}