# Non-Docker Setup Guide

This guide shows how to run the Video Dubbing Pipeline without Docker containers. This is useful for development, debugging, or when Docker isn't available.

## 🎯 Prerequisites

### System Requirements
- **Python 3.11+** (Backend)
- **Node.js 18+** (Frontend)
- **Redis Server** (Job queue)
- **FFmpeg** (Audio/video processing)
- **8GB+ RAM** (for AI models)
- **10GB+ free disk space**

### Operating System Support
- ✅ **Linux** (Ubuntu 20.04+, CentOS 8+)
- ✅ **macOS** (10.15+)
- ✅ **Windows** (10/11 with WSL2 recommended)

## 📦 Step 1: Install System Dependencies

### Ubuntu/Debian
```bash
# Update package list
sudo apt update

# Install Python, Node.js, Redis, FFmpeg
sudo apt install -y python3.11 python3.11-pip python3.11-venv nodejs npm redis-server ffmpeg

# Install additional dependencies
sudo apt install -y libsndfile1-dev portaudio19-dev
```

### macOS (with Homebrew)
```bash
# Install dependencies
brew install python@3.11 node redis ffmpeg portaudio

# Install additional Python dependencies
brew install libsndfile
```

### Windows (with WSL2)
```bash
# In WSL2 Ubuntu
sudo apt update
sudo apt install -y python3.11 python3.11-pip python3.11-venv nodejs npm redis-server ffmpeg
sudo apt install -y libsndfile1-dev portaudio19-dev

# Or use Windows package managers like Chocolatey
# choco install python nodejs redis ffmpeg
```

## 🔧 Step 2: Set Up Backend

### Create Python Virtual Environment
```bash
cd backend

# Create virtual environment
python3.11 -m venv venv

# Activate virtual environment
# Linux/macOS:
source venv/bin/activate
# Windows:
# venv\Scripts\activate
```

### Install Python Dependencies
```bash
# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Install additional development dependencies
pip install pytest pytest-asyncio black flake8 mypy
```

### Set Up Environment Variables
```bash
# Create environment file
cp .env.example .env

# Edit .env file with your settings
nano .env
```

**Example .env configuration:**
```bash
# Backend Environment Variables
MODELS_PATH=./models
TEMP_FILES_PATH=./temp_files
OUTPUT_FILES_PATH=./output_files
REDIS_URL=redis://localhost:6379
MAX_FILE_SIZE_MB=500
ALLOWED_VIDEO_FORMATS=mp4,avi,mov,mkv
LOG_LEVEL=DEBUG
```

### Create Required Directories
```bash
mkdir -p models temp_files output_files logs
```

### Start Redis Server
```bash
# Linux/macOS
redis-server

# Or as a service
sudo systemctl start redis-server

# Windows (if installed natively)
redis-server.exe
```

### Run Backend Server
```bash
# Development server with auto-reload
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Or with more workers for production
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## 🎨 Step 3: Set Up Frontend

### Install Node.js Dependencies
```bash
cd frontend

# Install dependencies
npm install

# Or use yarn
yarn install
```

### Set Up Environment Variables
```bash
# Create environment file
cp .env.example .env.local

# Edit environment file
nano .env.local
```

**Example .env.local configuration:**
```bash
REACT_APP_API_URL=http://localhost:8000
REACT_APP_MAX_FILE_SIZE_MB=500
REACT_APP_SUPPORTED_FORMATS=mp4,avi,mov,mkv
```

### Run Frontend Development Server
```bash
# Start development server
npm start

# Or with yarn
yarn start
```

The frontend will be available at http://localhost:3000

## 🤖 Step 4: Set Up AI Models

### Download Models Script
```bash
# Make script executable (Linux/macOS)
chmod +x ../scripts/setup-models.sh

# Run model setup
../scripts/setup-models.sh
```

### Manual Model Setup

#### 1. Whisper Model
```bash
cd backend
python3 -c "
import whisper
import os
os.environ['WHISPER_CACHE_DIR'] = './models/whisper'
model = whisper.load_model('small')
print('Whisper model downloaded')
"
```

#### 2. IndictTrans2 Model
```bash
# Install Hugging Face CLI
pip install huggingface_hub[cli]

# Download model
huggingface-cli download ai4bharat/indictrans2-en-indic-1B --cache-dir ./models/translation
```

#### 3. Indic-TTS Models
```bash
# Create TTS model directories
mkdir -p models/tts/{hindi,tamil,telugu}

# Note: Indic-TTS models need manual setup
# Follow instructions at: https://github.com/AI4Bharat/Indic-TTS
```

## 🧪 Step 5: Test the Setup

### Test Backend
```bash
# Test API health
curl http://localhost:8000/health

# Test model health
curl -X POST http://localhost:8000/api/models/health

# View API documentation
open http://localhost:8000/docs
```

### Test Frontend
```bash
# Open frontend
open http://localhost:3000

# Check console for errors
# Open browser developer tools (F12)
```

### Test Full Pipeline
1. Upload a small video file
2. Select target language
3. Monitor processing progress
4. Download dubbed video

## 🔍 Step 6: Development Workflow

### Backend Development
```bash
cd backend

# Activate virtual environment
source venv/bin/activate

# Run with auto-reload
uvicorn main:app --reload --log-level debug

# Run tests
pytest

# Format code
black .
flake8 .
```

### Frontend Development
```bash
cd frontend

# Start development server
npm start

# Run tests
npm test

# Build for production
npm run build

# Type checking
npm run type-check
```

## 📊 Step 7: Monitoring and Debugging

### View Logs
```bash
# Backend logs (if using file logging)
tail -f backend/logs/app.log

# Redis logs
redis-cli monitor

# System logs (Linux)
journalctl -f -u redis-server
```

### Debug Backend
```bash
# Run with debugger
python -m debugpy --listen 5678 --wait-for-client -m uvicorn main:app --reload

# Or use IDE debugging with breakpoints
```

### Debug Frontend
```bash
# Use browser developer tools
# React Developer Tools extension
# Redux DevTools (if using Redux)
```

## 🚀 Step 8: Production Setup

### Backend Production
```bash
# Install production server
pip install gunicorn

# Run with multiple workers
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# Or use systemd service
sudo systemctl enable video-dubbing-backend
sudo systemctl start video-dubbing-backend
```

### Frontend Production
```bash
# Build for production
npm run build

# Serve with nginx or apache
# Copy build/ directory to web server root
```

### Process Management
```bash
# Use PM2 for process management
npm install -g pm2

# Start backend
pm2 start "gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000" --name backend

# Start frontend (if serving with Node.js)
pm2 start "serve -s build -l 3000" --name frontend

# Save PM2 configuration
pm2 save
pm2 startup
```

## 🛠️ Troubleshooting

### Common Issues

#### Python Version Issues
```bash
# Check Python version
python3 --version

# Use specific Python version
python3.11 -m venv venv
```

#### Node.js Version Issues
```bash
# Check Node.js version
node --version

# Use Node Version Manager (nvm)
nvm install 18
nvm use 18
```

#### Redis Connection Issues
```bash
# Check Redis status
redis-cli ping

# Start Redis server
redis-server /etc/redis/redis.conf

# Check Redis logs
tail -f /var/log/redis/redis-server.log
```

#### FFmpeg Issues
```bash
# Check FFmpeg installation
ffmpeg -version

# Test FFmpeg
ffmpeg -i input.mp4 -t 10 test_output.wav
```

#### Port Conflicts
```bash
# Check what's using ports
netstat -tulpn | grep :8000
netstat -tulpn | grep :3000

# Kill processes
kill -9 <PID>

# Or change ports in configuration
```

#### Memory Issues
```bash
# Check memory usage
free -h
htop

# Reduce model precision or batch size
# Edit model configurations in backend/app/services/
```

### Performance Optimization

#### Backend Optimization
```bash
# Use multiple workers
gunicorn main:app -w $(nproc) -k uvicorn.workers.UvicornWorker

# Optimize Python
export PYTHONOPTIMIZE=1

# Use faster JSON library
pip install orjson
```

#### Frontend Optimization
```bash
# Enable production build optimizations
npm run build

# Use CDN for static assets
# Configure webpack optimizations
```

## 📚 Next Steps

Now that you have the system running without Docker:

1. **Explore the codebase** - Read [File Structure Guide](./file-structure.md)
2. **Start developing** - Follow [Development Guide](./development-guide.md)
3. **Debug issues** - Use [Debugging Guide](./debugging-guide.md)
4. **Write tests** - See [Testing Guide](./testing.md)
5. **Deploy to production** - Check [Production Deployment](../README-DEPLOYMENT.md)

## 🆘 Getting Help

- **Issues with setup?** Check the [Debugging Guide](./debugging-guide.md)
- **Want to contribute?** Read [Contributing Guide](./contributing.md)
- **Need Docker instead?** Try [Quick Start Guide](./quick-start.md)

---

**Success! 🎉** You now have the Video Dubbing Pipeline running natively on your system. This setup gives you full control over the development environment and makes debugging easier.