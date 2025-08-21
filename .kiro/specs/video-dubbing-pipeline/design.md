# Design Document

## Overview

The video dubbing pipeline is designed as a microservices architecture with a React frontend and FastAPI backend. The system processes videos through five distinct stages: audio extraction, speech recognition, translation, text-to-speech synthesis, and audio-video merging. All AI models run locally to ensure privacy and eliminate external dependencies.

## Architecture

```mermaid
graph TB
    subgraph "Frontend (React)"
        UI[User Interface]
        Upload[File Upload Component]
        Progress[Progress Monitor]
        Download[Download Manager]
    end
    
    subgraph "Backend (FastAPI)"
        API[REST API Gateway]
        JobManager[Job Queue Manager]
        FileManager[File Storage Manager]
    end
    
    subgraph "Processing Pipeline"
        AudioExtract[Audio Extraction<br/>FFmpeg]
        ASR[Speech Recognition<br/>Whisper-small]
        Translation[Translation<br/>IndictTrans2]
        TTS[Text-to-Speech<br/>Indic-TTS]
        VideoMerge[Video Merge<br/>FFmpeg]
    end
    
    subgraph "Storage"
        TempFiles[Temporary Files]
        Models[Local AI Models]
        OutputFiles[Output Videos]
    end
    
    UI --> API
    API --> JobManager
    JobManager --> AudioExtract
    AudioExtract --> ASR
    ASR --> Translation
    Translation --> TTS
    TTS --> VideoMerge
    
    AudioExtract -.-> TempFiles
    ASR -.-> Models
    Translation -.-> Models
    TTS -.-> Models
    VideoMerge --> OutputFiles
```

## Components and Interfaces

### Frontend Components

#### VideoUploadComponent
- **Purpose**: Handle video file uploads with drag-and-drop support
- **Props**: `onFileSelect`, `acceptedFormats`, `maxFileSize`
- **State**: `uploadProgress`, `selectedFile`, `validationErrors`
- **Methods**: `validateFile()`, `uploadFile()`, `resetUpload()`

#### LanguageSelector
- **Purpose**: Allow users to select target dubbing language
- **Props**: `availableLanguages`, `onLanguageChange`
- **State**: `selectedLanguage`
- **Options**: Hindi, Tamil, Telugu

#### ProcessingProgress
- **Purpose**: Display real-time progress of dubbing pipeline
- **Props**: `jobId`, `onComplete`, `onError`
- **State**: `currentStage`, `progress`, `estimatedTime`
- **Stages**: Audio Extraction → ASR → Translation → TTS → Video Merge

#### ResultsPanel
- **Purpose**: Show completed jobs and download options
- **Props**: `completedJobs`, `onDownload`
- **Methods**: `downloadVideo()`, `previewVideo()`

### Backend API Endpoints

#### POST /api/videos/upload
- **Purpose**: Accept video file uploads and initiate processing
- **Request**: Multipart form with video file and target language
- **Response**: Job ID and initial status
- **Validation**: File format, size limits, language support

#### GET /api/jobs/{job_id}/status
- **Purpose**: Provide real-time job progress updates
- **Response**: Current stage, progress percentage, estimated completion
- **WebSocket**: Optional real-time updates

#### GET /api/jobs/{job_id}/download
- **Purpose**: Serve completed dubbed video files
- **Response**: Video file stream with appropriate headers
- **Cleanup**: Automatic temporary file cleanup after download

#### POST /api/models/health
- **Purpose**: Check status and availability of local AI models
- **Response**: Model loading status, memory usage, performance metrics

### Processing Pipeline Services

#### AudioExtractionService
```python
class AudioExtractionService:
    def extract_audio(self, video_path: str, output_path: str) -> AudioMetadata
    def validate_video_format(self, file_path: str) -> bool
    def get_audio_properties(self, audio_path: str) -> dict
```

#### SpeechRecognitionService
```python
class SpeechRecognitionService:
    def __init__(self, model_path: str)
    def transcribe_audio(self, audio_path: str) -> TranscriptionResult
    def load_whisper_model(self) -> WhisperModel
    def chunk_audio_for_processing(self, audio_path: str) -> List[AudioChunk]
```

#### TranslationService
```python
class TranslationService:
    def __init__(self, model_path: str)
    def translate_text(self, text: str, target_language: str) -> TranslationResult
    def load_indictrans_model(self) -> IndictransModel
    def preprocess_text(self, text: str) -> str
    def postprocess_translation(self, translation: str) -> str
```

#### TextToSpeechService
```python
class TextToSpeechService:
    def __init__(self, models_path: str)
    def synthesize_speech(self, text: str, language: str) -> AudioFile
    def load_indic_tts_model(self, language: str) -> TTSModel
    def adjust_speech_timing(self, audio: AudioFile, target_duration: float) -> AudioFile
```

#### VideoMergeService
```python
class VideoMergeService:
    def merge_audio_video(self, video_path: str, audio_path: str, output_path: str) -> str
    def preserve_video_metadata(self, source: str, target: str) -> None
    def validate_merge_compatibility(self, video: str, audio: str) -> bool
```

## Data Models

### Job
```python
class Job(BaseModel):
    id: str
    status: JobStatus  # PENDING, PROCESSING, COMPLETED, FAILED
    video_file_path: str
    target_language: str
    current_stage: ProcessingStage
    progress_percentage: float
    created_at: datetime
    completed_at: Optional[datetime]
    error_message: Optional[str]
    output_file_path: Optional[str]
```

### ProcessingStage
```python
class ProcessingStage(Enum):
    AUDIO_EXTRACTION = "audio_extraction"
    SPEECH_RECOGNITION = "speech_recognition"
    TRANSLATION = "translation"
    TEXT_TO_SPEECH = "text_to_speech"
    VIDEO_MERGE = "video_merge"
```

### TranscriptionResult
```python
class TranscriptionResult(BaseModel):
    text: str
    confidence: float
    segments: List[TranscriptionSegment]
    language_detected: str
    processing_time: float
```

### TranslationResult
```python
class TranslationResult(BaseModel):
    translated_text: str
    source_language: str
    target_language: str
    confidence_score: float
    processing_time: float
```

### AudioMetadata
```python
class AudioMetadata(BaseModel):
    duration: float
    sample_rate: int
    channels: int
    format: str
    bitrate: int
    file_size: int
```

## Error Handling

### Frontend Error Handling
- **File Upload Errors**: Invalid format, size exceeded, network issues
- **Processing Errors**: Model loading failures, pipeline interruptions
- **Network Errors**: API connectivity, timeout handling
- **User Feedback**: Toast notifications, error modals, retry mechanisms

### Backend Error Handling
- **Model Loading Errors**: Missing models, insufficient memory, corrupted files
- **Processing Pipeline Errors**: FFmpeg failures, model inference errors
- **File System Errors**: Disk space, permissions, temporary file cleanup
- **Resource Management**: Memory limits, concurrent job limits

### Error Recovery Strategies
- **Automatic Retry**: Transient failures with exponential backoff
- **Graceful Degradation**: Alternative processing paths when possible
- **User Notification**: Clear error messages with suggested actions
- **Cleanup Procedures**: Automatic cleanup of failed job artifacts

## Testing Strategy

### Unit Testing
- **Frontend Components**: React Testing Library for UI components
- **Backend Services**: pytest for API endpoints and service classes
- **Pipeline Services**: Mock AI models for isolated testing
- **Utility Functions**: FFmpeg operations, file handling, validation

### Integration Testing
- **API Integration**: End-to-end API workflow testing
- **Pipeline Integration**: Full processing pipeline with sample files
- **Model Integration**: Actual AI model inference testing
- **File System Integration**: Storage and cleanup operations

### Performance Testing
- **Load Testing**: Concurrent job processing capabilities
- **Memory Testing**: AI model memory usage and optimization
- **Processing Speed**: Pipeline stage timing and bottlenecks
- **Resource Monitoring**: CPU, memory, and disk usage patterns

### User Acceptance Testing
- **Upload Workflow**: File selection, validation, and upload process
- **Progress Monitoring**: Real-time updates and accuracy
- **Download Experience**: File delivery and quality verification
- **Error Scenarios**: User experience during failures and recovery

## Model Management

### Local Model Storage
- **Whisper Model**: `models/whisper/whisper-small.pt`
- **IndictTrans2 Model**: `models/translation/indictrans2-en-indic-1B/`
- **Indic-TTS Models**: `models/tts/hindi/`, `models/tts/tamil/`, `models/tts/telugu/`
- **Model Versioning**: Semantic versioning for model updates

### Model Loading Strategy
- **Lazy Loading**: Load models on first use to reduce startup time
- **Memory Management**: Unload unused models to conserve memory
- **Caching**: Keep frequently used models in memory
- **Health Checks**: Regular model availability and performance monitoring

### Resource Optimization
- **Model Quantization**: Use quantized models for better performance
- **Batch Processing**: Process multiple requests efficiently
- **Memory Pooling**: Reuse memory allocations across requests
- **GPU Acceleration**: Optional GPU support for faster inference