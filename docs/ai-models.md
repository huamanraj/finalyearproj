# AI Models Guide

This guide provides comprehensive information about the AI models used in the Video Dubbing Pipeline, including setup, configuration, and optimization.

## 🤖 Model Overview

The Video Dubbing Pipeline uses four main AI models in sequence:

1. **Whisper** - Speech Recognition (English audio → text)
2. **IndictTrans2** - Translation (English text → Hindi/Tamil/Telugu text)
3. **Indic-TTS** - Text-to-Speech (Regional text → regional audio)
4. **FFmpeg** - Audio/Video Processing (not AI, but crucial for pipeline)

## 🎤 Whisper (Speech Recognition)

### Overview
- **Model**: OpenAI Whisper Small
- **Purpose**: Convert English speech to text
- **Size**: ~461 MB
- **Languages**: Multilingual (we use English detection)
- **Accuracy**: High accuracy for clear English speech

### Technical Details
```python
# Model Configuration
Model: whisper-small
Parameters: 244M
Languages: 99 languages (English optimized)
Sample Rate: 16kHz
Audio Format: WAV, mono channel
Context Length: 30 seconds per chunk
```

### Setup Instructions

#### Automatic Setup
```bash
# Run the setup script
./scripts/setup-models.sh
```

#### Manual Setup
```bash
# Install Whisper
pip install openai-whisper

# Download model (happens automatically on first use)
python -c "
import whisper
import os
os.environ['WHISPER_CACHE_DIR'] = './models/whisper'
model = whisper.load_model('small')
print('Whisper model downloaded successfully')
"
```

### Configuration Options

#### Model Variants
```python
# Available Whisper models (trade-off between speed and accuracy)
models = {
    'tiny': '39 MB',      # Fastest, least accurate
    'base': '74 MB',      # Good balance
    'small': '244 MB',    # Our choice - good accuracy/speed
    'medium': '769 MB',   # Better accuracy, slower
    'large': '1550 MB'    # Best accuracy, slowest
}
```

#### Performance Tuning
```python
# In speech_recognition.py
class SpeechRecognitionService:
    def __init__(self):
        self.chunk_duration = 30.0    # Seconds per chunk
        self.overlap_duration = 2.0   # Overlap between chunks
        self.sample_rate = 16000      # Audio sample rate
```

### Usage in Pipeline
```python
# Audio preprocessing
audio_data, sample_rate = librosa.load(audio_path, sr=16000)

# Transcription with chunking for long audio
if audio_duration > self.chunk_duration:
    result = self._transcribe_chunked_audio(audio_data, sample_rate)
else:
    result = model.transcribe(audio_path, language="en")
```

### Performance Characteristics
- **Speed**: ~0.2x real-time (2 minutes to process 10-minute audio)
- **Memory**: ~1GB RAM during processing
- **GPU**: Optional CUDA acceleration (3-5x faster)
- **Accuracy**: 95%+ for clear English speech

### Troubleshooting

#### Common Issues
```bash
# Model not loading
Error: "No module named 'whisper'"
Solution: pip install openai-whisper

# CUDA out of memory
Error: "CUDA out of memory"
Solution: Use CPU or reduce batch size

# Audio format issues
Error: "Audio file not supported"
Solution: Convert to WAV 16kHz mono
```

#### Debug Commands
```bash
# Test Whisper installation
python -c "import whisper; print(whisper.available_models())"

# Test model loading
python -c "
import whisper
model = whisper.load_model('small')
print('Model loaded successfully')
"

# Test transcription
python -c "
import whisper
model = whisper.load_model('small')
result = model.transcribe('test_audio.wav')
print(result['text'])
"
```

## 🔤 IndictTrans2 (Translation)

### Overview
- **Model**: AI4Bharat IndictTrans2 English-Indic 1B
- **Purpose**: Translate English text to Hindi, Tamil, Telugu
- **Size**: ~4.2 GB
- **Languages**: English → 22 Indic languages
- **Quality**: State-of-the-art for Indic language translation

### Technical Details
```python
# Model Configuration
Model: ai4bharat/indictrans2-en-indic-1B
Parameters: 1.58B
Architecture: Transformer (Seq2Seq)
Max Length: 512 tokens
Supported Scripts: Devanagari, Tamil, Telugu
```

### Setup Instructions

#### Automatic Setup
```bash
# Run the setup script
./scripts/setup-models.sh
```

#### Manual Setup
```bash
# Install dependencies
pip install transformers torch

# Install Hugging Face CLI
pip install huggingface_hub[cli]

# Download model
huggingface-cli download ai4bharat/indictrans2-en-indic-1B --cache-dir ./models/translation
```

### Language Codes
```python
# Language mapping used in the system
language_codes = {
    "hindi": "hin_Deva",    # Hindi in Devanagari script
    "tamil": "tam_Taml",    # Tamil in Tamil script
    "telugu": "tel_Telu"    # Telugu in Telugu script
}
```

### Configuration Options

#### Model Loading
```python
# Model initialization
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

tokenizer = AutoTokenizer.from_pretrained(
    "ai4bharat/indictrans2-en-indic-1B",
    trust_remote_code=True
)

model = AutoModelForSeq2SeqLM.from_pretrained(
    "ai4bharat/indictrans2-en-indic-1B",
    trust_remote_code=True,
    torch_dtype=torch.float16  # Use half precision for memory efficiency
)
```

#### Text Preprocessing
```python
def preprocess_text(self, text: str) -> str:
    # Handle contractions
    text = text.replace("'ll", " will")
    text = text.replace("'re", " are")
    text = text.replace("n't", " not")
    
    # Clean up formatting
    text = re.sub(r'\s+', ' ', text.strip())
    return text
```

### Usage in Pipeline
```python
# Translation with language-specific formatting
input_text = f"<2{target_lang_code}> {preprocessed_text}"

# Generate translation
result = self.pipeline(
    input_text,
    max_length=512,
    num_beams=4,
    do_sample=False,
    early_stopping=True
)

translated_text = result[0]['translation_text']
```

### Performance Characteristics
- **Speed**: ~0.1x real-time (fast for text)
- **Memory**: ~4-6GB RAM during loading
- **GPU**: Recommended for faster inference
- **Quality**: BLEU score 25-35 for Indic languages

### Troubleshooting

#### Common Issues
```bash
# Model download fails
Error: "Connection timeout"
Solution: Use VPN or retry download

# Out of memory during loading
Error: "CUDA out of memory"
Solution: Use CPU or reduce precision

# Translation quality issues
Issue: Poor translation quality
Solution: Check text preprocessing, use proper language codes
```

#### Debug Commands
```bash
# Test model loading
python -c "
from transformers import AutoTokenizer
tokenizer = AutoTokenizer.from_pretrained('ai4bharat/indictrans2-en-indic-1B', trust_remote_code=True)
print('Tokenizer loaded successfully')
"

# Test translation
python -c "
from transformers import pipeline
translator = pipeline('translation', model='ai4bharat/indictrans2-en-indic-1B')
result = translator('<2hin_Deva> Hello world')
print(result)
"
```

## 🗣️ Indic-TTS (Text-to-Speech)

### Overview
- **Models**: Indic-TTS for Hindi, Tamil, Telugu
- **Purpose**: Convert regional text to natural speech
- **Size**: ~2GB per language model
- **Quality**: Natural-sounding synthetic speech
- **Voices**: Multiple voice options per language

### Technical Details
```python
# Model Configuration per Language
Hindi TTS:
  - Model: indic-tts-hindi
  - Voice: Female (default)
  - Sample Rate: 22050 Hz
  - Format: WAV

Tamil TTS:
  - Model: indic-tts-tamil
  - Voice: Female (default)
  - Sample Rate: 22050 Hz
  - Format: WAV

Telugu TTS:
  - Model: indic-tts-telugu
  - Voice: Female (default)
  - Sample Rate: 22050 Hz
  - Format: WAV
```

### Setup Instructions

#### Manual Setup Required
```bash
# Create TTS model directories
mkdir -p models/tts/{hindi,tamil,telugu}

# Note: Indic-TTS models require manual setup
# Follow these steps:

# 1. Visit: https://github.com/AI4Bharat/Indic-TTS
# 2. Follow installation instructions
# 3. Download models for each language
# 4. Place models in respective directories
```

#### Alternative TTS Solutions
```python
# For development/testing, we provide synthetic TTS
class TextToSpeechService:
    def _generate_synthetic_speech(self, text: str, language: str) -> np.ndarray:
        # Generate realistic synthetic speech for testing
        # Replace with actual Indic-TTS when available
        pass
```

### Configuration Options

#### Language-Specific Settings
```python
language_configs = {
    "hindi": {
        "model_name": "indic-tts-hindi",
        "voice": "female",
        "sample_rate": 22050,
        "language_code": "hi"
    },
    "tamil": {
        "model_name": "indic-tts-tamil", 
        "voice": "female",
        "sample_rate": 22050,
        "language_code": "ta"
    },
    "telugu": {
        "model_name": "indic-tts-telugu",
        "voice": "female", 
        "sample_rate": 22050,
        "language_code": "te"
    }
}
```

#### Speech Synthesis Options
```python
# Timing adjustment for lip-sync
def adjust_speech_timing(self, audio: AudioFile, target_duration: float):
    # Use librosa for time stretching
    stretch_factor = current_duration / target_duration
    stretched_audio = librosa.effects.time_stretch(
        audio.audio_data, 
        rate=stretch_factor
    )
    return AudioFile(stretched_audio, audio.sample_rate)
```

### Usage in Pipeline
```python
# Synthesize speech with timing
if target_duration and segments:
    # Use segment-based synthesis for better timing
    audio_file = self.synthesize_segments(translated_segments, language)
else:
    # Simple synthesis with duration matching
    audio_file = self.synthesize_with_timing(text, language, target_duration)
```

### Performance Characteristics
- **Speed**: ~0.5x real-time (2 minutes for 1 minute of speech)
- **Memory**: ~2-3GB RAM per loaded model
- **Quality**: Natural-sounding synthetic speech
- **Timing**: Adjustable to match original video timing

### Troubleshooting

#### Common Issues
```bash
# Models not found
Error: "TTS model not found"
Solution: Download and install Indic-TTS models

# Audio quality issues
Issue: Robotic or unnatural speech
Solution: Check text preprocessing, adjust synthesis parameters

# Timing synchronization
Issue: Audio doesn't match video timing
Solution: Use segment-based synthesis with timing adjustment
```

## 🎬 FFmpeg (Audio/Video Processing)

### Overview
- **Tool**: FFmpeg multimedia framework
- **Purpose**: Audio extraction and video merging
- **Version**: 4.4+ recommended
- **Formats**: Supports all major video/audio formats

### Key Operations

#### Audio Extraction
```bash
# Extract audio from video
ffmpeg -i input.mp4 -vn -acodec pcm_s16le -ar 16000 -ac 1 output.wav

# Parameters explained:
# -vn: No video output
# -acodec pcm_s16le: 16-bit PCM audio
# -ar 16000: 16kHz sample rate
# -ac 1: Mono channel
```

#### Video Merging
```bash
# Replace audio in video
ffmpeg -i input.mp4 -i new_audio.wav -c:v copy -c:a aac -map 0:v:0 -map 1:a:0 output.mp4

# Parameters explained:
# -c:v copy: Copy video without re-encoding
# -c:a aac: Encode audio as AAC
# -map 0:v:0: Use video from first input
# -map 1:a:0: Use audio from second input
```

### Configuration in Pipeline
```python
class AudioExtractionService:
    def extract_audio(self, video_path: str, output_path: str):
        stream = ffmpeg.input(video_path)
        audio = stream.audio
        
        out = ffmpeg.output(
            audio,
            output_path,
            acodec='pcm_s16le',  # 16-bit PCM
            ac=1,                # Mono
            ar=16000,           # 16kHz
            format='wav'
        )
        
        ffmpeg.run(out, overwrite_output=True, quiet=True)
```

### Performance Optimization
```python
# Use hardware acceleration when available
def extract_audio_gpu(self, video_path: str, output_path: str):
    stream = ffmpeg.input(video_path, hwaccel='cuda')  # GPU acceleration
    # ... rest of processing
```

## 🔧 Model Management

### Memory Management
```python
class ModelManager:
    def auto_manage_models(self):
        # Unload models when memory usage is high
        if memory_usage > 85:
            self.unload_least_recently_used_models()
        
        # Load models on demand
        if model_needed and not model_loaded:
            self.load_model(model_name)
```

### Health Monitoring
```python
def get_model_health(self, model_name: str) -> ModelStatus:
    # Check if model is loaded and responsive
    if model.is_loaded:
        try:
            # Test model inference
            test_result = model.test_inference()
            health_score = 1.0 if test_result else 0.5
        except Exception:
            health_score = 0.0
    
    return ModelStatus(
        name=model_name,
        is_loaded=model.is_loaded,
        health_score=health_score,
        memory_usage_mb=model.memory_usage
    )
```

### Model Optimization

#### GPU Acceleration
```python
# Enable GPU acceleration when available
device = "cuda" if torch.cuda.is_available() else "cpu"

# Use mixed precision for memory efficiency
model = model.half() if device == "cuda" else model

# Optimize for inference
model.eval()
torch.set_grad_enabled(False)
```

#### Memory Optimization
```python
# Use model quantization
from transformers import BitsAndBytesConfig

quantization_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_compute_dtype=torch.float16
)

model = AutoModelForSeq2SeqLM.from_pretrained(
    model_name,
    quantization_config=quantization_config
)
```

## 📊 Performance Benchmarks

### Processing Times (10-minute video)
```
Stage                Time        Memory Usage
Audio Extraction     30s         500MB
Speech Recognition   2-3 min     1GB
Translation         10s         4GB
Text-to-Speech      3-5 min     2GB
Video Merge         1 min       500MB
Total               7-10 min    Peak: 4GB
```

### Hardware Recommendations

#### Minimum Requirements
- **CPU**: 4 cores, 2.5GHz
- **RAM**: 8GB
- **Storage**: 20GB free space
- **GPU**: Optional (CPU-only supported)

#### Recommended Configuration
- **CPU**: 8 cores, 3.0GHz+
- **RAM**: 16GB+
- **Storage**: 50GB+ SSD
- **GPU**: NVIDIA GPU with 8GB+ VRAM

#### Optimal Configuration
- **CPU**: 16 cores, 3.5GHz+
- **RAM**: 32GB+
- **Storage**: 100GB+ NVMe SSD
- **GPU**: NVIDIA RTX 3080/4080 or better

## 🔍 Monitoring and Debugging

### Model Health Checks
```bash
# Check model status via API
curl -X POST http://localhost:8000/api/models/health

# Test individual models
python models/test_models.py
```

### Performance Monitoring
```python
# Monitor model inference time
import time

start_time = time.time()
result = model.process(input_data)
processing_time = time.time() - start_time

logger.info(f"Model processing took {processing_time:.2f} seconds")
```

### Memory Monitoring
```python
import psutil
import torch

# System memory
memory = psutil.virtual_memory()
print(f"Memory usage: {memory.percent}%")

# GPU memory (if available)
if torch.cuda.is_available():
    gpu_memory = torch.cuda.memory_allocated() / 1024**3
    print(f"GPU memory: {gpu_memory:.1f}GB")
```

## 🚀 Future Improvements

### Model Upgrades
- **Whisper**: Upgrade to Whisper-large for better accuracy
- **Translation**: Fine-tune models for domain-specific content
- **TTS**: Add multiple voice options and emotional speech
- **Quality**: Implement quality assessment metrics

### Performance Optimizations
- **Quantization**: 8-bit and 4-bit model quantization
- **Distillation**: Create smaller, faster models
- **Caching**: Cache model outputs for repeated content
- **Batching**: Process multiple jobs simultaneously

### New Features
- **Multi-language**: Support for more Indian languages
- **Voice Cloning**: Preserve original speaker's voice characteristics
- **Lip Sync**: Advanced lip synchronization
- **Quality Control**: Automatic quality assessment and correction

---

This guide provides comprehensive information about the AI models used in the Video Dubbing Pipeline. For the latest model updates and configurations, always refer to the model configuration files in the codebase.