# Video Dubbing Pipeline

An end-to-end video dubbing system that converts English videos into regional Indian languages (Hindi, Tamil, Telugu) using local AI models.

## Features

- **Audio Extraction**: Extract audio from video files using FFmpeg
- **Speech Recognition**: Convert English speech to text using OpenAI Whisper-small
- **Translation**: Translate English text to Hindi, Tamil, or Telugu using AI4Bharat's IndictTrans2
- **Text-to-Speech**: Generate natural-sounding speech using Indic-TTS models
- **Video Merging**: Replace original audio with dubbed audio using FFmpeg
- **Offline Processing**: All AI models run locally without external API dependencies

## Architecture

- **Frontend**: React with TypeScript and Material-UI
- **Backend**: FastAPI with Python
- **Queue System**: Redis for job management
- **AI Models**: Local Whisper, IndictTrans2, and Indic-TTS models

## Quick Start

### Prerequisites

- Docker and Docker Compose
- At least 8GB RAM (for AI models)
- 10GB free disk space (for models and temporary files)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd video-dubbing-pipeline
```

2. Copy environment variables:
```bash
cp .env.example .env
```

3. Start the services:
```bash
docker-compose up -d
```

4. Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Model Setup

The application requires local AI models to be downloaded:

1. **Whisper Model**: Download whisper-small model
2. **IndictTrans2 Model**: Download indictrans2-en-indic-1B model
3. **Indic-TTS Models**: Download TTS models for Hindi, Tamil, and Telugu

Detailed model setup instructions will be provided in the setup scripts.

## Development

### Backend Development

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend Development

```bash
cd frontend
npm install
npm start
```

## Usage

1. Upload a video file (MP4, AVI, MOV, MKV)
2. Select target language (Hindi, Tamil, or Telugu)
3. Monitor processing progress through the pipeline stages
4. Download the dubbed video when processing completes

## Pipeline Stages

1. **Audio Extraction**: Extract audio from uploaded video
2. **Speech Recognition**: Convert English audio to text
3. **Translation**: Translate text to target language
4. **Text-to-Speech**: Generate speech in target language
5. **Video Merge**: Combine new audio with original video

## Contributing

Please read the requirements and design documents in `.kiro/specs/video-dubbing-pipeline/` for detailed implementation guidelines.

## License

MIT License