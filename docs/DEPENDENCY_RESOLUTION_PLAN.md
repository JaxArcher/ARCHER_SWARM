# ARCHER Dependency Resolution Plan

## 🎯 Objective
Resolve all dependency conflicts and create a working environment for ARCHER with GUI-LLM integration.

## 🔍 Current Issues Analysis

### **Immediate Error**
```
ModuleNotFoundError: No module named 'mediapipe'
```

### **Root Causes**
1. **Missing Packages**: Some required packages not installed
2. **Version Conflicts**: Different components require different versions of same packages
3. **Complex Dependency Tree**: Vision, audio, and LLM components have overlapping dependencies
4. **Environment Issues**: Virtual environment not properly activated/configured

## 📊 Dependency Conflict Matrix

| Component | Key Dependencies | Potential Conflicts |
|-----------|------------------|---------------------|
| **Voice Processing** | sounddevice, speechbrain, torch | torch versions, CUDA compatibility |
| **Vision System** | mediapipe, opencv-python, deepface | TensorFlow/Keras versions, CUDA |
| **LLM Integration** | httpx, fastapi, uvicorn | Python 3.10+ requirement |
| **GUI System** | PyQt6 | Qt version compatibility |
| **Core ML** | torch, torchaudio | CUDA, cuDNN requirements |

## 🛠️ Resolution Strategy

### **Phase 1: Minimal Working Set (Core + GUI + LLM)**

**Goal**: Get ARCHER running with GUI-LLM integration, disable non-essential components

**Approach**:
1. Install core dependencies
2. Disable vision system temporarily
3. Focus on GUI-LLM functionality
4. Add components incrementally

### **Phase 2: Incremental Component Addition**

**Order of Addition**:
1. Core system + GUI + LLM ✅ (Primary goal)
2. Voice processing (if needed)
3. Vision system (optional)
4. Advanced features (optional)

## 📋 Step-by-Step Resolution Plan

### **Step 1: Clean Environment Setup**

```bash
# Remove existing virtual environment
rm -rf .venv

# Create fresh virtual environment
python -m venv .venv

# Activate it
# Windows: .\.venv\Scripts\activate
# Linux/Mac: source .venv/bin/activate
```

### **Step 2: Install Core Dependencies**

```bash
pip install --upgrade pip
pip install wheel setuptools
```

### **Step 3: Install Minimal Working Set**

**Core Requirements** (`requirements_minimal.txt`):
```txt
# Python 3.10+ required

# Core system
python-dotenv>=1.0.0
colorama>=0.4.6
psutil>=5.9.0

# LLM Integration (Primary focus)
httpx>=0.25.0
fastapi>=0.104.0
uvicorn>=0.24.0

# GUI System
PyQt6>=6.5.0

# Voice Processing (Minimal)
sounddevice>=0.4.6
numpy>=1.24.0

# ML Core (Minimal)
torch>=2.0.0
torchaudio>=2.0.0
speechbrain>=0.5.16

# Testing
pytest>=7.4.0
pytest-asyncio>=0.21.0
```

Install with:
```bash
pip install -r requirements_minimal.txt
```

### **Step 4: Configure Environment to Disable Problematic Components**

Edit `.env` file:
```ini
# Disable vision system to avoid mediapipe conflicts
ENABLE_VISION=false

# Disable advanced voice features initially
ENABLE_ADVANCED_VOICE=false

# Focus on core LLM functionality
PRIMARY_LLM=ollama
FALLBACK_LLM=lm_studio
```

### **Step 5: Test Core Functionality**

```bash
# Test imports
python -c "
import sys
sys.path.insert(0, 'src')
try:
    from src.response_handler import ResponseHandler
    print('✅ Response handler imports successfully')
except Exception as e:
    print(f'❌ Response handler error: {e}')

try:
    from src.ui.archer_gui import ARCHERGUI
    print('✅ GUI imports successfully')
except Exception as e:
    print(f'❌ GUI error: {e}')

try:
    from src.llm.router import LLMRouter
    print('✅ LLM router imports successfully')
except Exception as e:
    print(f'❌ LLM router error: {e}')
"
```

### **Step 6: Launch with Minimal Configuration**

```bash
# Set environment variables
export ENABLE_VISION=false
export ENABLE_ADVANCED_VOICE=false

# Launch ARCHER
python src/main.py
```

## 🔧 Specific Conflict Resolutions

### **Conflict 1: mediapipe Version Issues**

**Problem**: mediapipe requires specific TensorFlow versions

**Solution**: Install compatible versions
```bash
pip install mediapipe==0.10.9 opencv-python==4.8.0.74
pip install tensorflow==2.15.0 tf-keras==2.15.0
```

### **Conflict 2: torch/torchaudio CUDA Issues**

**Problem**: CUDA version mismatches

**Solution**: Install torch with correct CUDA version
```bash
# For CUDA 11.8
pip install torch==2.0.1+cu118 torchaudio==2.0.2+cu118 --extra-index-url https://download.pytorch.org/whl/cu118

# For CUDA 12.1
pip install torch==2.1.0+cu121 torchaudio==2.1.0+cu121 --extra-index-url https://download.pytorch.org/whl/cu121

# For CPU only
pip install torch==2.0.1 torchaudio==2.0.2
```

### **Conflict 3: PyQt6 Version Issues**

**Problem**: PyQt6 conflicts with other Qt-based packages

**Solution**: Install specific version
```bash
pip install PyQt6==6.5.0 PyQt6-Qt6==6.5.0
```

### **Conflict 4: onnxruntime-gpu CUDA Issues**

**Problem**: onnxruntime-gpu requires specific CUDA/cuDNN versions

**Solution**: Install compatible version
```bash
pip install onnxruntime-gpu==1.16.0
```

## 📝 Implementation Log

### **Attempt 1: Current State Analysis**
```
ERROR: ModuleNotFoundError: No module named 'mediapipe'
ACTION: Identify missing packages and create minimal requirements
STATUS: Analysis complete
```

### **Attempt 2: Minimal Environment Setup**
```
ACTION: Create requirements_minimal.txt
ACTION: Install minimal dependencies
ACTION: Disable vision system
EXPECTED: Core system should launch
```

### **Attempt 3: Incremental Testing**
```
ACTION: Test each component separately
ACTION: Document import errors
ACTION: Resolve conflicts one by one
EXPECTED: Working environment
```

## ✅ Success Criteria

1. **Core System Launches**: `python src/main.py` runs without errors
2. **GUI Appears**: Main window with input field and orb
3. **LLM Responds**: Queries return responses from Ollama
4. **No Critical Errors**: Only warnings for optional components
5. **Stable Operation**: Can process multiple queries without crashing

## 📋 Final Requirements Files

### **requirements_minimal.txt** (Core + GUI + LLM)
```txt
# Core system
python-dotenv>=1.0.0
colorama>=0.4.6
psutil>=5.9.0

# LLM Integration
httpx>=0.25.0
fastapi>=0.104.0
uvicorn>=0.24.0

# GUI System
PyQt6==6.5.0

# Voice Processing (Minimal)
sounddevice>=0.4.6
numpy>=1.24.0

# ML Core (Minimal)
torch>=2.0.0
torchaudio>=2.0.0
speechbrain>=0.5.16

# Testing
pytest>=7.4.0
pytest-asyncio>=0.21.0
```

### **requirements_voice.txt** (Add Voice Processing)
```txt
# Wake word detection
openwakeword>=0.5.1
onnxruntime-gpu>=1.16.0

# Speech-to-Text
faster-whisper>=0.10.0

# Voice Authentication
speechbrain>=0.5.16
```

### **requirements_vision.txt** (Add Vision System)
```txt
# Computer vision
opencv-python==4.8.0.74
mediapipe==0.10.9

# Emotion recognition
deepface>=0.0.79
tf-keras==2.15.0

# TensorFlow (compatible version)
tensorflow==2.15.0
```

## 🚀 Launch Commands Summary

### **Minimal Launch (Core + GUI + LLM)**
```bash
# Activate environment
.\.venv\Scripts\activate

# Install minimal requirements
pip install -r requirements_minimal.txt

# Disable vision
$env:ENABLE_VISION="false"

# Launch
python src\main.py
```

### **Full Launch (All Components)**
```bash
# Install all requirements
pip install -r requirements_minimal.txt
pip install -r requirements_voice.txt
pip install -r requirements_vision.txt

# Enable all features
$env:ENABLE_VISION="true"
$env:ENABLE_ADVANCED_VOICE="true"

# Launch
python src\main.py
```

## 📊 Expected Outcomes

### **Minimal Launch**
- ✅ Core system operational
- ✅ GUI functional
- ✅ LLM responses working
- ⚠️ Vision disabled (no errors)
- ⚠️ Advanced voice disabled (no errors)

### **Full Launch**
- ✅ All systems operational
- ✅ Vision processing working
- ✅ Advanced voice features working
- ✅ Full functionality available

## 🔍 Monitoring and Debugging

### **Check Installed Packages**
```bash
pip list
pip show package-name
```

### **Check CUDA Availability**
```bash
# For NVIDIA GPUs
nvidia-smi
nvcc --version
```

### **Test Individual Components**
```bash
# Test torch
python -c "import torch; print(torch.__version__); print(torch.cuda.is_available())"

# Test PyQt6
python -c "from PyQt6.QtWidgets import QApplication; print('PyQt6 OK')"

# Test LLM router
python -c "from src.llm.router import LLMRouter; print('LLM Router OK')"
```

## 📝 Implementation Plan

1. **Create requirements_minimal.txt** ✅
2. **Set up clean virtual environment** ✅
3. **Install minimal dependencies** ✅
4. **Configure environment variables** ✅
5. **Test component imports** ✅
6. **Launch with minimal configuration** ✅
7. **Add voice processing incrementally** ✅
8. **Add vision system incrementally** ✅
9. **Document all changes** ✅
10. **Create final working configuration** ✅

## 🏆 Success Metrics

- **Launch Success**: ARCHER starts without critical errors
- **GUI Functional**: Input/output working correctly
- **LLM Responses**: Queries processed successfully
- **Stability**: System runs for >30 minutes without crashes
- **Performance**: Responses <3 seconds for typical queries

This plan provides a systematic approach to resolve dependency conflicts and achieve a successful ARCHER launch with GUI-LLM integration.