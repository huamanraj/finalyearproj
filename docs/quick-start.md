# Quick Start Guide

Get the Video Dubbing Pipeline running in 5 minutes! This guide will help you set up the development environment quickly.

## 🚀 Prerequisites

- **Docker & Docker Compose** (Recommended)
- **Git** for cloning the repository
- **8GB+ RAM** (for AI models)
- **10GB+ free disk space**

## 📥 Step 1: Clone the Repository

```bash
git clone <repository-url>
cd video-dubbing-pipeline
```

## 🐳 Step 2: Start with Docker (Recommended)

### Option A: Development Environment
```bash
# Start all services
docker-compose up

# Or run in background
docker-compose up -d
```

### Option B: Production Environment
```bash
# Use production configuration
docker-compose -f docker-compose.prod.yml up -d
```

## 🌐 Step 3: Access the Application

Once the containers are running:

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Redis**: localhost:6379

## 🧪 Step 4: Test the System

1. **Open the frontend** at http://localhost:3000
2. **Upload a video file** (MP4, AVI, MOV, MKV)
3. **Select target language** (Hindi, Tamil, or Telugu)
4. **Start processing** and watch the progress
5. **Download the dubbed video** when complete

## 🤖 Step 5: Set Up AI Models (Optional)

For full functionality, download the AI models:

```bash
# Make script executable (Linux/Mac)
chmod +x scripts/setup-models.sh

# Run model setup
./scripts/setup-models.sh
```

**Note**: The system will work without models for testing the UI, but actual video processing requires the AI models.

## 🔍 Verify Installation

Check if all services are running:

```bash
# Check container status
docker-compose ps

# Check API health
curl http://localhost:8000/health

# Check frontend
curl http://localhost:3000
```

Expected output:
```bash
# docker-compose ps should show:
#   - backend (healthy)
#   - frontend (healthy) 
#   - redis (healthy)

# API health should return:
{"status":"healthy","service":"video-dubbing-pipeline","version":"1.0.0"}
```

## 🛠️ Development Commands

```bash
# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Restart a service
docker-compose restart backend

# Stop all services
docker-compose down

# Rebuild and restart
docker-compose up --build
```

## 📁 Project Structure Overview

```
video-dubbing-pipeline/
├── backend/           # FastAPI backend
├── frontend/          # React frontend
├── docs/             # Documentation
├── scripts/          # Deployment scripts
├── docker-compose.yml # Development environment
└── README.md         # Main readme
```

## 🚨 Common Issues

### Port Already in Use
```bash
# Check what's using the port
netstat -tulpn | grep :3000
netstat -tulpn | grep :8000

# Kill the process or change ports in docker-compose.yml
```

### Docker Permission Issues (Linux)
```bash
# Add user to docker group
sudo usermod -aG docker $USER

# Restart terminal or run
newgrp docker
```

### Out of Memory
```bash
# Check available memory
free -h

# Reduce Docker memory usage
docker system prune -a
```

## 🎯 Next Steps

Now that you have the system running:

1. **Explore the UI** - Upload a test video and try the dubbing process
2. **Check the API** - Visit http://localhost:8000/docs for interactive API documentation
3. **Read the code** - Start with [File Structure Guide](./file-structure.md)
4. **Set up development** - Follow [Development Guide](./development-guide.md)
5. **Download AI models** - See [AI Models Guide](./ai-models.md)

## 🆘 Need Help?

- **Not working?** Check the [Debugging Guide](./debugging-guide.md)
- **Want to develop?** Read the [Development Guide](./development-guide.md)
- **Prefer no Docker?** Try [Non-Docker Setup](./non-docker-setup.md)
- **Production deployment?** See [Production Deployment](../README-DEPLOYMENT.md)

---

**Congratulations! 🎉** You now have the Video Dubbing Pipeline running locally. Start exploring and building amazing multilingual content!