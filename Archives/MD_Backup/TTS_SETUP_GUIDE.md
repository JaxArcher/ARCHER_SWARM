# ARCHER TTS Setup Guide - State-of-the-Art Emotive Speech

**Updated: November 2025**

This guide explains how to set up ARCHER with the best possible TTS (Text-to-Speech) system for low-latency, emotive speech.

## 🎯 TTS Requirements for ARCHER

ARCHER requires **state-of-the-art TTS** with the following characteristics:

1. **Low Latency**: <500ms response time for conversational flow
2. **Emotive**: Expressive, natural-sounding voices
3. **GPU Acceleration**: Utilize RTX 5080 for optimal performance
4. **High Quality**: Professional-grade voice synthesis

## 📋 Supported TTS Engines (Priority Order)

### 1. **IndexTTS** ✅ **RECOMMENDED**
- **Type**: SOTA GPU-accelerated TTS
- **Latency**: ~200-400ms (optimal)
- **Quality**: Professional, emotive
- **GPU**: Full CUDA acceleration
- **Status**: Primary choice for ARCHER

### 2. **Coqui TTS** ✅ **GOOD ALTERNATIVE**
- **Type**: High-quality offline TTS
- **Latency**: ~400-600ms
- **Quality**: Excellent, multiple voices
- **GPU**: Optional acceleration
- **Status**: Backup if IndexTTS unavailable

### 3. **Bark TTS** ⚠️ **EXPRESSIVE BUT SLOWER**
- **Type**: AI-generated expressive voices
- **Latency**: ~600-1000ms
- **Quality**: Very expressive, creative
- **GPU**: GPU-accelerated
- **Status**: For creative applications

### 4. **Kokoro TTS** ⚠️ **FAST BUT LESS EXPRESSIVE**
- **Type**: Lightweight TTS
- **Latency**: ~300-500ms
- **Quality**: Good, less emotive
- **GPU**: Limited acceleration
- **Status**: Fallback option

## 🔧 IndexTTS Setup (Recommended)

### Step 1: Install IndexTTS

```bash
# Clone the IndexTTS repository
cd /mnt/d/ARCHER_SWARM
git clone https://github.com/your-repo/index-tts.git
cd index-tts

# Set up Python environment (use uv for better dependency management)
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install torch torchaudio numpy
pip install -e .
```

### Step 2: Download Models

```bash
# Download the required models
cd checkpoints
wget https://huggingface.co/your-repo/indextts-models/resolve/main/gpt.pth
wget https://huggingface.co/your-repo/indextts-models/resolve/main/s2mel.pth
wget https://huggingface.co/your-repo/indextts-models/resolve/main/config.yaml
```

### Step 3: Configure ARCHER

Edit your `.env` file:

```env
# TTS Configuration
TTS_ENGINE="indextts"
INDEX_TTS_PATH="/mnt/d/ARCHER_SWARM/index-tts"
TTS_VOICE="examples/voice_01.wav"
TTS_DEVICE="cuda:0"
TTS_USE_FP16="true"
```

### Step 4: Test IndexTTS

```bash
# Test the TTS system
cd /mnt/d/ARCHER_SWARM/index-tts
python infer.py --text "Hello, this is ARCHER speaking." --output test.wav
```

## 🎛️ Coqui TTS Setup (Alternative)

### Step 1: Install Coqui TTS

```bash
pip install TTS
```

### Step 2: Download Models

```bash
# List available models
tts --list_models

# Download a model (e.g., LJ Speech)
tts --model_name tts_models/en/ljspeech/tacotron2-DDC_ph --download
```

### Step 3: Configure ARCHER

```env
# TTS Configuration
TTS_ENGINE="coqui"
COQUI_MODEL="tts_models/en/ljspeech/tacotron2-DDC_ph"
```

## 🔄 TTS Engine Selection Logic

ARCHER automatically detects and selects the best available TTS engine:

1. **First Priority**: IndexTTS (if installed and configured)
2. **Second Priority**: Coqui TTS (if installed)
3. **Third Priority**: Bark TTS (if installed)
4. **Fourth Priority**: Kokoro TTS (if installed)
5. **Fallback**: Text-only mode (no speech)

## 📊 Performance Comparison

| Engine | Latency | Quality | Emotive | GPU Support | Recommended |
|--------|---------|---------|---------|-------------|-------------|
| IndexTTS | ~200-400ms | ★★★★★ | ★★★★★ | ✅ Full CUDA | ✅ **YES** |
| Coqui | ~400-600ms | ★★★★☆ | ★★★★☆ | ✅ Optional | ✅ Yes |
| Bark | ~600-1000ms | ★★★★☆ | ★★★★★ | ✅ Full | ⚠️ Creative only |
| Kokoro | ~300-500ms | ★★★☆☆ | ★★☆☆☆ | ❌ Limited | ❌ Fallback |

## 🎯 Troubleshooting

### Issue: No TTS Engine Detected

**Solution**: Install at least one TTS engine

```bash
# Install IndexTTS (recommended)
pip install torch torchaudio numpy
# Follow IndexTTS setup above

# OR install Coqui TTS
pip install TTS
```

### Issue: High Latency

**Solutions**:
1. Ensure GPU acceleration is enabled
2. Use IndexTTS for best performance
3. Check for background processes consuming GPU
4. Reduce model complexity if needed

### Issue: Poor Audio Quality

**Solutions**:
1. Use high-quality voice samples
2. Adjust audio parameters in config
3. Ensure proper audio device setup
4. Check for audio driver conflicts

## 🔧 Advanced Configuration

### Custom Voice Cloning

```python
# Clone a custom voice for ARCHER
from src.voice.tts import TTSManager

tts = TTSManager()
# Use your own voice sample
custom_voice = "path/to/your/voice_sample.wav"
tts.speak("Hello, I'm ARCHER with your custom voice!", voice=custom_voice)
```

### Multiple Voices

```python
# Configure multiple voices in .env
TTS_VOICE_MAIN="examples/voice_01.wav"
TTS_VOICE_ALTERNATE="examples/voice_02.wav"
TTS_VOICE_EMOTIONAL="examples/voice_emotional.wav"
```

## 📚 Additional Resources

- [IndexTTS GitHub](https://github.com/your-repo/index-tts)
- [Coqui TTS Documentation](https://github.com/coqui-ai/TTS)
- [Bark TTS Documentation](https://github.com/suno-ai/bark)
- [NVIDIA CUDA Guide](https://developer.nvidia.com/cuda-zone)

## 🆘 Support

If you encounter TTS issues:

1. **Check ARCHER logs** for TTS initialization messages
2. **Test TTS independently** before ARCHER integration
3. **Verify GPU drivers** are up to date
4. **Check CUDA compatibility** with your RTX 5080
5. **Monitor GPU usage** during TTS operation

## 🎯 Recommendation

**For optimal ARCHER performance, use IndexTTS with GPU acceleration.**

IndexTTS provides the best combination of:
- Low latency for conversational flow
- High-quality, emotive speech
- Full GPU acceleration on RTX 5080
- Professional-grade voice synthesis

This ensures ARCHER delivers a natural, responsive, and engaging user experience.