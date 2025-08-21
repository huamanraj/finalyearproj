# FastAPI Backend Entry Point
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import asyncio
import os
from dotenv import load_dotenv

from app.api.routes import api_router
from app.services.background_tasks import background_task_manager

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Video Dubbing Pipeline API",
    description="End-to-end video dubbing pipeline for Indian regional languages",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Trusted host middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "0.0.0.0"]
)

# Include API routes
app.include_router(api_router, prefix="/api")

@app.on_event("startup")
async def startup_event():
    """Start background tasks on application startup"""
    # Start background job processing
    asyncio.create_task(background_task_manager.start_processing_loop())

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up on application shutdown"""
    background_task_manager.stop_processing_loop()

@app.get("/")
async def root():
    return {
        "message": "Video Dubbing Pipeline API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "video-dubbing-pipeline",
        "version": "1.0.0"
    }