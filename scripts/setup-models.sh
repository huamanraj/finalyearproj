#!/bin/bash

# AI Models Setup Script for Video Dubbing Pipeline

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

MODELS_DIR="./models"

echo -e "${GREEN}🤖 Setting up AI models for Video Dubbing Pipeline${NC}"

# Create models directory structure
echo -e "${YELLOW}📁 Creating models directory structure...${NC}"
mkdir -p "$MODELS_DIR/whisper"
mkdir -p "$MODELS_DIR/translation/indictrans2-en-indic-1B"
mkdir -p "$MODELS_DIR/tts/hindi"
mkdir -p "$MODELS_DIR/tts/tamil"
mkdir -p "$MODELS_DIR/tts/telugu"

# Check Python and required packages
echo -e "${YELLOW}🐍 Checking Python environment...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed${NC}"
    exit 1
fi

# Install required packages
echo -e "${YELLOW}📦 Installing required Python packages...${NC}"
pip3 install --user torch torchaudio transformers openai-whisper huggingface-hub

# Download Whisper model
echo -e "${BLUE}🎤 Downloading Whisper small model...${NC}"
python3 -c "
import whisper
import os
os.environ['WHISPER_CACHE_DIR'] = '$MODELS_DIR/whisper'
model = whisper.load_model('small')
print('✅ Whisper small model downloaded successfully')
"

# Download IndictTrans2 model
echo -e "${BLUE}🔤 Downloading IndictTrans2 model...${NC}"
if command -v huggingface-cli &> /dev/null; then
    huggingface-cli download ai4bharat/indictrans2-en-indic-1B --cache-dir "$MODELS_DIR/translation"
    echo -e "${GREEN}✅ IndictTrans2 model downloaded successfully${NC}"
else
    echo -e "${YELLOW}⚠️  huggingface-cli not found. Installing...${NC}"
    pip3 install --user huggingface_hub[cli]
    huggingface-cli download ai4bharat/indictrans2-en-indic-1B --cache-dir "$MODELS_DIR/translation"
    echo -e "${GREEN}✅ IndictTrans2 model downloaded successfully${NC}"
fi

# Indic-TTS models setup instructions
echo -e "${BLUE}🗣️  Setting up Indic-TTS models...${NC}"
echo -e "${YELLOW}📝 Indic-TTS models need to be set up manually:${NC}"
echo ""
echo -e "${YELLOW}For Hindi TTS:${NC}"
echo "1. Visit: https://github.com/AI4Bharat/Indic-TTS"
echo "2. Follow installation instructions"
echo "3. Download Hindi model to: $MODELS_DIR/tts/hindi/"
echo ""
echo -e "${YELLOW}For Tamil TTS:${NC}"
echo "1. Download Tamil model to: $MODELS_DIR/tts/tamil/"
echo ""
echo -e "${YELLOW}For Telugu TTS:${NC}"
echo "1. Download Telugu model to: $MODELS_DIR/tts/telugu/"
echo ""

# Create model info file
echo -e "${YELLOW}📄 Creating model information file...${NC}"
cat > "$MODELS_DIR/model_info.json" << EOF
{
  "whisper": {
    "model_name": "whisper-small",
    "path": "./models/whisper/",
    "description": "OpenAI Whisper small model for speech recognition",
    "size": "~461 MB",
    "status": "downloaded"
  },
  "indictrans2": {
    "model_name": "indictrans2-en-indic-1B",
    "path": "./models/translation/indictrans2-en-indic-1B/",
    "description": "AI4Bharat IndictTrans2 model for English to Indic language translation",
    "size": "~4.2 GB",
    "status": "downloaded"
  },
  "indic_tts_hindi": {
    "model_name": "indic-tts-hindi",
    "path": "./models/tts/hindi/",
    "description": "Indic TTS model for Hindi speech synthesis",
    "size": "~2 GB",
    "status": "manual_setup_required"
  },
  "indic_tts_tamil": {
    "model_name": "indic-tts-tamil",
    "path": "./models/tts/tamil/",
    "description": "Indic TTS model for Tamil speech synthesis",
    "size": "~2 GB",
    "status": "manual_setup_required"
  },
  "indic_tts_telugu": {
    "model_name": "indic-tts-telugu",
    "path": "./models/tts/telugu/",
    "description": "Indic TTS model for Telugu speech synthesis",
    "size": "~2 GB",
    "status": "manual_setup_required"
  }
}
EOF

# Check disk space
echo -e "${YELLOW}💾 Checking disk space...${NC}"
available_space=$(df -BG . | awk 'NR==2 {print $4}' | sed 's/G//')
required_space=15

if [ "$available_space" -lt "$required_space" ]; then
    echo -e "${RED}⚠️  Warning: Low disk space. Required: ${required_space}GB, Available: ${available_space}GB${NC}"
else
    echo -e "${GREEN}✅ Sufficient disk space available: ${available_space}GB${NC}"
fi

# Create test script
echo -e "${YELLOW}🧪 Creating model test script...${NC}"
cat > "$MODELS_DIR/test_models.py" << 'EOF'
#!/usr/bin/env python3
"""Test script to verify model installations"""

import os
import sys

def test_whisper():
    try:
        import whisper
        model = whisper.load_model("small")
        print("✅ Whisper model loaded successfully")
        return True
    except Exception as e:
        print(f"❌ Whisper model failed: {e}")
        return False

def test_indictrans2():
    try:
        from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
        model_name = "ai4bharat/indictrans2-en-indic-1B"
        tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
        print("✅ IndictTrans2 tokenizer loaded successfully")
        return True
    except Exception as e:
        print(f"❌ IndictTrans2 model failed: {e}")
        return False

def main():
    print("🧪 Testing AI models...")
    
    whisper_ok = test_whisper()
    indictrans_ok = test_indictrans2()
    
    if whisper_ok and indictrans_ok:
        print("🎉 All available models are working correctly!")
        return 0
    else:
        print("⚠️  Some models have issues. Check the logs above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
EOF

chmod +x "$MODELS_DIR/test_models.py"

# Summary
echo ""
echo -e "${GREEN}🎉 Model setup completed!${NC}"
echo ""
echo -e "${GREEN}✅ Downloaded models:${NC}"
echo "  - Whisper small (Speech Recognition)"
echo "  - IndictTrans2 (Translation)"
echo ""
echo -e "${YELLOW}⚠️  Manual setup required:${NC}"
echo "  - Indic-TTS models for Hindi, Tamil, Telugu"
echo ""
echo -e "${BLUE}📁 Models directory: $MODELS_DIR${NC}"
echo -e "${BLUE}📄 Model info: $MODELS_DIR/model_info.json${NC}"
echo -e "${BLUE}🧪 Test models: python3 $MODELS_DIR/test_models.py${NC}"
echo ""
echo -e "${YELLOW}💡 Next steps:${NC}"
echo "1. Set up Indic-TTS models manually (see instructions above)"
echo "2. Test models: python3 $MODELS_DIR/test_models.py"
echo "3. Run the application: docker-compose up"