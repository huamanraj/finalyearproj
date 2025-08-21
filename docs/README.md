# Video Dubbing Pipeline Documentation

Welcome to the Video Dubbing Pipeline documentation! This guide will help you understand, set up, and work with the complete AI-powered video dubbing system.

## 📚 Documentation Index

### Getting Started
- [**Quick Start Guide**](./quick-start.md) - Get up and running in 5 minutes
- [**Installation Guide**](./installation.md) - Detailed setup instructions
- [**Non-Docker Setup**](./non-docker-setup.md) - Run without Docker containers

### Development
- [**Development Guide**](./development-guide.md) - Development workflow and best practices
- [**Debugging Guide**](./debugging-guide.md) - Troubleshooting and debugging tips
- [**File Structure Guide**](./file-structure.md) - Understanding the codebase

### Architecture
- [**System Architecture**](./architecture.md) - High-level system design
- [**API Documentation**](./api-documentation.md) - REST API reference
- [**AI Models Guide**](./ai-models.md) - Understanding the AI pipeline

### Deployment
- [**Production Deployment**](../README-DEPLOYMENT.md) - Production setup guide
- [**Docker Guide**](./docker-guide.md) - Docker configuration and usage
- [**Monitoring Guide**](./monitoring.md) - System monitoring and metrics

### Contributing
- [**Contributing Guide**](./contributing.md) - How to contribute to the project
- [**Testing Guide**](./testing.md) - Running and writing tests
- [**Code Style Guide**](./code-style.md) - Coding standards and conventions

## 🎯 What is Video Dubbing Pipeline?

The Video Dubbing Pipeline is an AI-powered system that automatically converts English videos into regional Indian languages (Hindi, Tamil, Telugu). It uses state-of-the-art AI models to:

1. **Extract audio** from video files using FFmpeg
2. **Transcribe speech** to text using OpenAI Whisper
3. **Translate text** to target language using AI4Bharat's IndictTrans2
4. **Synthesize speech** in target language using Indic-TTS
5. **Merge new audio** with original video using FFmpeg

## 🏗️ System Components

### Backend (FastAPI + Python)
- **REST API** for video upload and job management
- **Processing Pipeline** orchestrating AI models
- **Job Queue** using Redis for background processing
- **File Management** for uploads, temp files, and outputs

### Frontend (React + TypeScript)
- **Upload Interface** with drag-and-drop functionality
- **Progress Monitoring** with real-time updates
- **Results Dashboard** for downloading dubbed videos
- **Model Management** interface for AI model status

### AI Models (Local Processing)
- **Whisper** for speech recognition
- **IndictTrans2** for translation
- **Indic-TTS** for speech synthesis
- **FFmpeg** for audio/video processing

## 🚀 Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd video-dubbing-pipeline
   ```

2. **Start with Docker (Recommended)**
   ```bash
   docker-compose up
   ```

3. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

For detailed setup instructions, see the [Installation Guide](./installation.md).

## 📖 Learning Path for New Developers

### 1. Start Here
- Read [Quick Start Guide](./quick-start.md)
- Understand [System Architecture](./architecture.md)
- Review [File Structure Guide](./file-structure.md)

### 2. Set Up Development Environment
- Follow [Installation Guide](./installation.md)
- Try [Non-Docker Setup](./non-docker-setup.md) if needed
- Read [Development Guide](./development-guide.md)

### 3. Understand the Code
- Study [API Documentation](./api-documentation.md)
- Learn about [AI Models](./ai-models.md)
- Practice with [Debugging Guide](./debugging-guide.md)

### 4. Start Contributing
- Read [Contributing Guide](./contributing.md)
- Follow [Code Style Guide](./code-style.md)
- Write tests using [Testing Guide](./testing.md)

## 🛠️ Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Redis** - In-memory data store for job queue
- **SQLAlchemy** - Database ORM (if needed)
- **Pydantic** - Data validation and serialization
- **Uvicorn** - ASGI server

### Frontend
- **React 18** - UI library
- **TypeScript** - Type-safe JavaScript
- **Material-UI** - Component library
- **React Query** - Data fetching and caching
- **React Router** - Client-side routing

### AI/ML
- **OpenAI Whisper** - Speech recognition
- **Transformers** - Hugging Face transformers library
- **PyTorch** - Deep learning framework
- **FFmpeg** - Audio/video processing

### DevOps
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration
- **Nginx** - Reverse proxy and static file serving
- **Prometheus** - Metrics collection
- **Grafana** - Monitoring dashboards

## 🤝 Getting Help

- **Issues**: Report bugs and request features on GitHub Issues
- **Discussions**: Ask questions in GitHub Discussions
- **Documentation**: Check this documentation for guides and references
- **Code Examples**: Look at the test files for usage examples

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**Happy Coding! 🎉**

Start with the [Quick Start Guide](./quick-start.md) to get your development environment up and running.