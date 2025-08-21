# API Documentation

This document provides comprehensive documentation for the Video Dubbing Pipeline REST API. The API follows RESTful principles and provides endpoints for video upload, job management, and model monitoring.

## 🌐 Base URL

- **Development**: `http://localhost:8000`
- **Production**: `https://your-domain.com`

## 📋 API Overview

The API is organized into three main sections:
- **Videos**: Video upload and validation
- **Jobs**: Job management and status tracking
- **Models**: AI model health and management

## 🔐 Authentication

Currently, the API does not require authentication. In production, you may want to add:
- API key authentication
- JWT token authentication
- OAuth 2.0 integration

## 📊 Response Format

All API responses follow a consistent format:

### Success Response
```json
{
  "data": {
    // Response data
  },
  "message": "Success message (optional)",
  "timestamp": "2023-01-01T00:00:00Z"
}
```

### Error Response
```json
{
  "detail": "Error description",
  "error_code": "ERROR_CODE",
  "timestamp": "2023-01-01T00:00:00Z"
}
```

## 🎥 Videos API

### Upload Video

Upload a video file for dubbing processing.

**Endpoint:** `POST /api/videos/upload`

**Content-Type:** `multipart/form-data`

**Parameters:**
- `file` (required): Video file (MP4, AVI, MOV, MKV)
- `target_language` (required): Target language (`hindi`, `tamil`, `telugu`)

**Request Example:**
```bash
curl -X POST "http://localhost:8000/api/videos/upload" \
  -F "file=@video.mp4" \
  -F "target_language=hindi"
```

**Response:**
```json
{
  "id": "job-123e4567-e89b-12d3-a456-426614174000",
  "status": "pending",
  "target_language": "hindi",
  "progress_percentage": 0.0,
  "created_at": "2023-01-01T00:00:00Z",
  "completed_at": null,
  "error_message": null,
  "output_file_path": null
}
```

**Status Codes:**
- `200 OK`: Upload successful
- `400 Bad Request`: Invalid file or parameters
- `413 Payload Too Large`: File exceeds size limit
- `422 Unprocessable Entity`: Validation error

**Error Examples:**
```json
// File too large
{
  "detail": "File size exceeds maximum allowed size of 500MB"
}

// Invalid format
{
  "detail": "File format 'txt' not supported. Allowed formats: mp4, avi, mov, mkv"
}

// Missing language
{
  "detail": [
    {
      "loc": ["body", "target_language"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

## 💼 Jobs API

### Get Job Status

Retrieve the current status and progress of a processing job.

**Endpoint:** `GET /api/jobs/{job_id}/status`

**Parameters:**
- `job_id` (path): Unique job identifier

**Request Example:**
```bash
curl "http://localhost:8000/api/jobs/job-123e4567-e89b-12d3-a456-426614174000/status"
```

**Response:**
```json
{
  "id": "job-123e4567-e89b-12d3-a456-426614174000",
  "status": "processing",
  "target_language": "hindi",
  "current_stage": "speech_recognition",
  "progress_percentage": 45.0,
  "created_at": "2023-01-01T00:00:00Z",
  "completed_at": null,
  "error_message": null,
  "output_file_path": null
}
```

**Status Values:**
- `pending`: Job is queued for processing
- `processing`: Job is currently being processed
- `completed`: Job completed successfully
- `failed`: Job failed with error

**Processing Stages:**
- `audio_extraction`: Extracting audio from video
- `speech_recognition`: Converting speech to text
- `translation`: Translating text to target language
- `text_to_speech`: Generating speech in target language
- `video_merge`: Merging new audio with original video

**Status Codes:**
- `200 OK`: Status retrieved successfully
- `404 Not Found`: Job not found

### Download Result

Download the completed dubbed video file.

**Endpoint:** `GET /api/jobs/{job_id}/download`

**Parameters:**
- `job_id` (path): Unique job identifier

**Request Example:**
```bash
curl "http://localhost:8000/api/jobs/job-123e4567-e89b-12d3-a456-426614174000/download" \
  -o dubbed_video.mp4
```

**Response:**
- **Content-Type**: `video/mp4`
- **Content-Disposition**: `attachment; filename="dubbed_video_hindi.mp4"`
- **Body**: Video file binary data

**Status Codes:**
- `200 OK`: File download successful
- `400 Bad Request`: Job not completed
- `404 Not Found`: Job or file not found

**Error Examples:**
```json
// Job not completed
{
  "detail": "Job is not completed. Current status: processing"
}

// File not found
{
  "detail": "Output file not found"
}
```

### Get Job Statistics

Retrieve overall job processing statistics.

**Endpoint:** `GET /api/jobs/statistics`

**Request Example:**
```bash
curl "http://localhost:8000/api/jobs/statistics"
```

**Response:**
```json
{
  "total_jobs": 150,
  "pending": 5,
  "processing": 2,
  "completed": 140,
  "failed": 3,
  "queue_length": 5
}
```

### Delete Job

Delete a job and clean up associated files.

**Endpoint:** `DELETE /api/jobs/{job_id}`

**Parameters:**
- `job_id` (path): Unique job identifier

**Request Example:**
```bash
curl -X DELETE "http://localhost:8000/api/jobs/job-123e4567-e89b-12d3-a456-426614174000"
```

**Response:**
```json
{
  "message": "Job job-123e4567-e89b-12d3-a456-426614174000 deleted successfully"
}
```

**Status Codes:**
- `200 OK`: Job deleted successfully
- `404 Not Found`: Job not found

## 🤖 Models API

### Model Health Check

Perform comprehensive health check of all AI models and system resources.

**Endpoint:** `POST /api/models/health`

**Request Example:**
```bash
curl -X POST "http://localhost:8000/api/models/health"
```

**Response:**
```json
{
  "timestamp": "2023-01-01T00:00:00Z",
  "overall_health_score": 0.95,
  "system_resources": {
    "cpu_percent": 45.0,
    "memory_percent": 60.0,
    "memory_available_gb": 8.0,
    "gpu_available": true,
    "gpu_memory_used_mb": 2048.0,
    "gpu_memory_total_mb": 8192.0,
    "disk_space_gb": 50.0
  },
  "model_health": {
    "whisper-small": {
      "name": "whisper-small",
      "is_loaded": true,
      "load_time": 2.5,
      "memory_usage_mb": 1024.0,
      "last_used": "2023-01-01T00:00:00Z",
      "error_message": null,
      "health_score": 1.0
    },
    "indictrans2-en-indic-1B": {
      "name": "indictrans2-en-indic-1B",
      "is_loaded": true,
      "load_time": 15.2,
      "memory_usage_mb": 4096.0,
      "last_used": "2023-01-01T00:00:00Z",
      "error_message": null,
      "health_score": 1.0
    }
  },
  "issues": [],
  "recommendations": [
    "Consider unloading unused models to free memory"
  ]
}
```

### Get Model Status

Get current status of all AI models.

**Endpoint:** `GET /api/models/status`

**Request Example:**
```bash
curl "http://localhost:8000/api/models/status"
```

**Response:**
```json
{
  "models": {
    "whisper-small": {
      "name": "whisper-small",
      "is_loaded": true,
      "memory_usage_mb": 1024.0,
      "health_score": 1.0
    },
    "indictrans2-en-indic-1B": {
      "name": "indictrans2-en-indic-1B",
      "is_loaded": false,
      "memory_usage_mb": 0.0,
      "health_score": 0.0
    }
  },
  "system_resources": {
    "cpu_percent": 45.0,
    "memory_percent": 60.0,
    "memory_available_gb": 8.0,
    "gpu_available": true,
    "disk_space_gb": 50.0
  }
}
```

### Load Model

Load a specific AI model into memory.

**Endpoint:** `POST /api/models/load/{model_name}`

**Parameters:**
- `model_name` (path): Model identifier (`whisper-small`, `indictrans2-en-indic-1B`, etc.)

**Request Example:**
```bash
curl -X POST "http://localhost:8000/api/models/load/whisper-small"
```

**Response:**
```json
{
  "message": "Model whisper-small loaded successfully"
}
```

**Status Codes:**
- `200 OK`: Model loaded successfully
- `500 Internal Server Error`: Model loading failed

### Unload Model

Unload a specific AI model from memory.

**Endpoint:** `POST /api/models/unload/{model_name}`

**Parameters:**
- `model_name` (path): Model identifier

**Request Example:**
```bash
curl -X POST "http://localhost:8000/api/models/unload/whisper-small"
```

**Response:**
```json
{
  "message": "Model whisper-small unloaded successfully"
}
```

### Load All Models

Load all available AI models.

**Endpoint:** `POST /api/models/load-all`

**Request Example:**
```bash
curl -X POST "http://localhost:8000/api/models/load-all"
```

**Response:**
```json
{
  "message": "Loaded 3 models successfully",
  "successful": [
    "whisper-small",
    "indictrans2-en-indic-1B",
    "indic-tts-hindi"
  ],
  "failed": [],
  "results": {
    "whisper-small": true,
    "indictrans2-en-indic-1B": true,
    "indic-tts-hindi": true
  }
}
```

### Unload All Models

Unload all AI models from memory.

**Endpoint:** `POST /api/models/unload-all`

**Request Example:**
```bash
curl -X POST "http://localhost:8000/api/models/unload-all"
```

**Response:**
```json
{
  "message": "Unloaded 3 models successfully",
  "successful": [
    "whisper-small",
    "indictrans2-en-indic-1B",
    "indic-tts-hindi"
  ],
  "failed": [],
  "results": {
    "whisper-small": true,
    "indictrans2-en-indic-1B": true,
    "indic-tts-hindi": true
  }
}
```

### Get System Resources

Get current system resource usage.

**Endpoint:** `GET /api/models/resources`

**Request Example:**
```bash
curl "http://localhost:8000/api/models/resources"
```

**Response:**
```json
{
  "cpu_percent": 45.0,
  "memory_percent": 60.0,
  "memory_available_gb": 8.0,
  "gpu_available": true,
  "gpu_memory_used_mb": 2048.0,
  "gpu_memory_total_mb": 8192.0,
  "disk_space_gb": 50.0
}
```

### Get Download Instructions

Get instructions for downloading required AI models.

**Endpoint:** `GET /api/models/download-instructions`

**Request Example:**
```bash
curl "http://localhost:8000/api/models/download-instructions"
```

**Response:**
```json
{
  "whisper-small": {
    "description": "OpenAI Whisper small model for speech recognition",
    "command": "python -c \"import whisper; whisper.load_model('small')\"",
    "size": "~461 MB",
    "location": "./models/whisper/"
  },
  "indictrans2-en-indic-1B": {
    "description": "AI4Bharat IndictTrans2 model for English to Indic language translation",
    "command": "huggingface-cli download ai4bharat/indictrans2-en-indic-1B",
    "size": "~4.2 GB",
    "location": "./models/translation/indictrans2-en-indic-1B/"
  }
}
```

### Auto-Manage Models

Automatically manage models based on resource usage.

**Endpoint:** `POST /api/models/auto-manage`

**Request Example:**
```bash
curl -X POST "http://localhost:8000/api/models/auto-manage"
```

**Response:**
```json
{
  "message": "Auto model management completed"
}
```

## 🏥 Health Endpoints

### Application Health

Check overall application health.

**Endpoint:** `GET /health`

**Request Example:**
```bash
curl "http://localhost:8000/health"
```

**Response:**
```json
{
  "status": "healthy",
  "service": "video-dubbing-pipeline",
  "version": "1.0.0"
}
```

### Root Endpoint

Get basic API information.

**Endpoint:** `GET /`

**Request Example:**
```bash
curl "http://localhost:8000/"
```

**Response:**
```json
{
  "message": "Video Dubbing Pipeline API",
  "version": "1.0.0",
  "docs": "/docs"
}
```

## 📝 Data Models

### Job Model
```typescript
interface Job {
  id: string;                    // Unique job identifier
  status: JobStatus;             // Current job status
  target_language: Language;     // Target dubbing language
  current_stage?: ProcessingStage; // Current processing stage
  progress_percentage: number;   // Progress (0-100)
  created_at: string;           // ISO timestamp
  completed_at?: string;        // ISO timestamp (if completed)
  error_message?: string;       // Error description (if failed)
  output_file_path?: string;    // Path to result file
}

type JobStatus = 'pending' | 'processing' | 'completed' | 'failed';
type Language = 'hindi' | 'tamil' | 'telugu';
type ProcessingStage = 'audio_extraction' | 'speech_recognition' | 'translation' | 'text_to_speech' | 'video_merge';
```

### Model Status
```typescript
interface ModelStatus {
  name: string;                 // Model identifier
  is_loaded: boolean;          // Whether model is loaded
  load_time?: number;          // Time taken to load (seconds)
  memory_usage_mb: number;     // Memory usage in MB
  last_used?: string;          // ISO timestamp of last use
  error_message?: string;      // Error description (if any)
  health_score: number;        // Health score (0-1)
}
```

### System Resources
```typescript
interface SystemResources {
  cpu_percent: number;         // CPU usage percentage
  memory_percent: number;      // Memory usage percentage
  memory_available_gb: number; // Available memory in GB
  gpu_available: boolean;      // Whether GPU is available
  gpu_memory_used_mb: number;  // GPU memory used in MB
  gpu_memory_total_mb: number; // Total GPU memory in MB
  disk_space_gb: number;       // Available disk space in GB
}
```

## 🚨 Error Codes

### Common HTTP Status Codes
- `200 OK`: Request successful
- `201 Created`: Resource created successfully
- `400 Bad Request`: Invalid request parameters
- `404 Not Found`: Resource not found
- `413 Payload Too Large`: File too large
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Server error
- `503 Service Unavailable`: Service temporarily unavailable

### Custom Error Codes
- `FILE_TOO_LARGE`: File exceeds size limit
- `INVALID_FORMAT`: Unsupported file format
- `MODEL_LOAD_ERROR`: AI model loading failed
- `PROCESSING_ERROR`: Error during video processing
- `INSUFFICIENT_RESOURCES`: Not enough system resources

## 🔄 Rate Limiting

The API implements rate limiting to prevent abuse:

- **General API**: 60 requests per minute per IP
- **Upload Endpoint**: 10 requests per minute per IP
- **Model Management**: 30 requests per minute per IP

Rate limit headers are included in responses:
```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 59
X-RateLimit-Reset: 1640995200
```

## 📊 Interactive Documentation

The API provides interactive documentation using Swagger UI:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI JSON**: `http://localhost:8000/openapi.json`

## 🧪 Testing the API

### Using cURL

```bash
# Upload a video
curl -X POST "http://localhost:8000/api/videos/upload" \
  -F "file=@test.mp4" \
  -F "target_language=hindi"

# Check job status
curl "http://localhost:8000/api/jobs/{job_id}/status"

# Download result
curl "http://localhost:8000/api/jobs/{job_id}/download" -o result.mp4
```

### Using Python

```python
import requests

# Upload video
with open('video.mp4', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/videos/upload',
        files={'file': f},
        data={'target_language': 'hindi'}
    )
    job = response.json()

# Monitor progress
import time
while True:
    response = requests.get(f'http://localhost:8000/api/jobs/{job["id"]}/status')
    status = response.json()
    print(f"Status: {status['status']}, Progress: {status['progress_percentage']}%")
    
    if status['status'] in ['completed', 'failed']:
        break
    time.sleep(2)

# Download result
if status['status'] == 'completed':
    response = requests.get(f'http://localhost:8000/api/jobs/{job["id"]}/download')
    with open('dubbed_video.mp4', 'wb') as f:
        f.write(response.content)
```

### Using JavaScript/Fetch

```javascript
// Upload video
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('target_language', 'hindi');

const response = await fetch('/api/videos/upload', {
  method: 'POST',
  body: formData
});
const job = await response.json();

// Monitor progress
const checkStatus = async () => {
  const response = await fetch(`/api/jobs/${job.id}/status`);
  const status = await response.json();
  console.log(`Status: ${status.status}, Progress: ${status.progress_percentage}%`);
  
  if (status.status === 'completed') {
    // Download result
    const downloadResponse = await fetch(`/api/jobs/${job.id}/download`);
    const blob = await downloadResponse.blob();
    const url = URL.createObjectURL(blob);
    
    const a = document.createElement('a');
    a.href = url;
    a.download = 'dubbed_video.mp4';
    a.click();
  }
};
```

## 🔧 SDK and Client Libraries

While official SDKs are not yet available, you can generate client libraries using the OpenAPI specification:

```bash
# Generate Python client
openapi-generator generate -i http://localhost:8000/openapi.json -g python -o python-client

# Generate TypeScript client
openapi-generator generate -i http://localhost:8000/openapi.json -g typescript-axios -o typescript-client

# Generate Java client
openapi-generator generate -i http://localhost:8000/openapi.json -g java -o java-client
```

---

This API documentation provides comprehensive coverage of all available endpoints. For the most up-to-date information, always refer to the interactive documentation at `/docs` when running the application.