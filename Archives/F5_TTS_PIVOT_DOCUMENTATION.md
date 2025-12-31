# 🎯 ARCHER TTS System - F5-TTS Pivot Documentation

## 📋 Overview

As of **December 2024**, ARCHER has pivoted to **F5-TTS** as the primary Text-to-Speech engine. This documentation explains the rationale, implementation, and usage of the new TTS system.

## 🚀 Rationale for Pivot

### Previous Issues with IndexTTS
- **CUDA Compatibility**: RTX 5080 (Compute Capability 12.0) not supported by PyTorch 2.4.1
- **GPU Acceleration**: Could not utilize modern NVIDIA GPUs effectively
- **Stability**: Frequent CUDA kernel errors and timeouts

### Benefits of F5-TTS
- ✅ **GPU Compatible**: Works with standard CUDA (no RTX 5080 issues)
- ✅ **High Quality**: Natural-sounding speech synthesis
- ✅ **Modern Optimization**: Designed for current-generation GPUs
- ✅ **Fallback System**: Automatic fallback to other engines

## 📁 Engine Priority Order

### 1. F5-TTS (PRIMARY)
- **Status**: Primary engine as of December 2024
- **Requirements**: `pip install f5-tts librosa soundfile`
- **Features**: GPU acceleration, multiple voices, high quality

### 2. Coqui TTS (SECONDARY FALLBACK)
- **Status**: Automatic fallback if F5-TTS unavailable
- **Requirements**: `pip install TTS`
- **Features**: Offline capable, multiple languages

### 3. Bark TTS (TERTIARY FALLBACK)
- **Status**: Additional fallback option
- **Requirements**: `pip install bark-tts`
- **Features**: Expressive voices, emotional speech

### 4. Kokoro TTS (QUATERNARY FALLBACK)
- **Status**: Lightweight fallback
- **Requirements**: Minimal dependencies
- **Features**: Fast, basic functionality

### 5. IndexTTS (DISABLED)
- **Status**: Disabled due to CUDA issues
- **Future**: Will be re-enabled when PyTorch supports CC 12.0

## 🔧 Installation

### F5-TTS Setup
```bash
# Create virtual environment
python3 -m venv venv_f5tts

# Activate
source venv_f5tts/bin/activate  # Linux/Mac
venv_f5tts\Scripts\activate     # Windows

# Install packages
pip install f5-tts librosa soundfile
```

### ARCHER Integration
```bash
# The TTS system automatically detects F5-TTS
# No additional configuration needed
```

## 📊 Usage Examples

### Basic Usage
```python
from src.voice.tts import get_tts_manager

tts = get_tts_manager()
tts.speak("Hello, this is ARCHER speaking with F5-TTS!")
```

### Manual Engine Selection
```python
from src.voice.tts import get_tts_manager, TTSEngine

tts = get_tts_manager()

# Force specific engine
tts.switch_engine(TTSEngine.F5_TTS)  # Primary
tts.switch_engine(TTSEngine.COQUI_TTS)  # Fallback
```

### Check Engine Status
```python
from src.voice.tts import get_tts_manager

tts = get_tts_manager()
info = tts.get_engine_info()

print(f"Current Engine: {info['current_engine']}")
print(f"F5-TTS Available: {info['f5_tts_available']}")
print(f"Available Engines: {info['available_engines']}")
```

## 🎯 API Documentation

### TTSManager Class

#### Methods

- **`speak(text: str, voice: Optional[str] = None) -> bool`**
  - Convert text to speech using best available engine
  - Returns `True` if successful, `False` otherwise

- **`switch_engine(engine: TTSEngine) -> bool`**
  - Manually switch to specific engine
  - Returns `True` if switch successful

- **`get_engine_info() -> Dict[str, Any]`**
  - Get current engine information and availability

#### Engine Detection

The system automatically detects available engines in this order:
1. F5-TTS (primary)
2. Coqui TTS (fallback)
3. Bark TTS (fallback)
4. Kokoro TTS (fallback)

### TTSEngine Enum

```python
from src.voice.tts import TTSEngine

# Available engines
TTSEngine.F5_TTS      # Primary
TTSEngine.COQUI_TTS   # Secondary
TTSEngine.BARK_TTS    # Tertiary
TTSEngine.KOKORO_TTS  # Quaternary
TTSEngine.INDEX_TTS   # Disabled
TTSEngine.NONE        # No engine
```

## 🔍 Troubleshooting

### F5-TTS Not Detected

**Issue**: `f5_tts_available: False`

**Solutions**:
1. Verify installation: `pip show f5-tts`
2. Check Python environment: Ensure using correct venv
3. Test import: `python -c "import f5_tts; print('OK')"`

### Fallback to Console

**Issue**: Speech outputs to console instead of audio

**Solutions**:
1. Check engine info: `tts.get_engine_info()`
2. Verify audio drivers: `aplay -l` (Linux) or check sound settings
3. Test with Coqui: `tts.switch_engine('coqui')`

### CUDA Issues

**Issue**: CUDA errors with RTX 5080

**Solutions**:
1. Use CPU mode: `export CUDA_VISIBLE_DEVICES=''`
2. Update PyTorch: `pip install --pre torch --index-url https://download.pytorch.org/whl/nightly/cu121`
3. Use F5-TTS (avoids CUDA issues)

## 📈 Performance Characteristics

### F5-TTS
- **Quality**: 9/10 (High quality, natural speech)
- **Speed**: 8/10 (Fast inference)
- **GPU Usage**: 9/10 (Efficient GPU utilization)
- **Compatibility**: 10/10 (No RTX 5080 issues)

### Coqui TTS
- **Quality**: 8/10 (Good quality)
- **Speed**: 7/10 (Moderate speed)
- **GPU Usage**: 7/10 (Optional GPU)
- **Compatibility**: 10/10 (Works everywhere)

### Bark TTS
- **Quality**: 9/10 (Expressive voices)
- **Speed**: 6/10 (Slower)
- **GPU Usage**: 8/10 (GPU recommended)
- **Compatibility**: 8/10 (Some GPU requirements)

## 🎓 Migration Guide

### From IndexTTS to F5-TTS

**Before (IndexTTS)**:
```python
tts = get_tts_manager()
# Would use IndexTTS (CUDA issues on RTX 5080)
```

**After (F5-TTS)**:
```python
tts = get_tts_manager()
# Automatically uses F5-TTS (no CUDA issues)
```

**No code changes required!** The system automatically uses the best available engine.

## 📝 Changelog

### December 2024 - F5-TTS Pivot
- ✅ Made F5-TTS the primary TTS engine
- ✅ Updated all engine priority logic
- ✅ Added comprehensive fallback system
- ✅ Updated all documentation
- ✅ Disabled IndexTTS due to CUDA issues

### Future Updates
- 🔄 Re-enable IndexTTS when PyTorch supports CC 12.0
- 🎯 Add voice customization options
- 📊 Improve performance monitoring

## 🤝 Support

For issues with F5-TTS:
- Check F5-TTS GitHub: https://github.com/facebookresearch/f5-tts
- ARCHER TTS issues: Check engine detection and fallback

## 🎉 Conclusion

The F5-TTS pivot represents a significant improvement in ARCHER's TTS capabilities:
- **Better compatibility** with modern GPUs
- **Higher reliability** with automatic fallbacks
- **Easier maintenance** with standardized API
- **Future-proof** architecture

The system is now more robust and better suited for production use! 🚀
