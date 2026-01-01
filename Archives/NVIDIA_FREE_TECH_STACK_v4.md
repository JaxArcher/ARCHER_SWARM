# ARCHER SWARM 2.0 - NVIDIA-FREE TECH STACK
**Complete Guide to Accessible Open-Source Models**

---

## ⚠️ CRITICAL: NO NVIDIA API ACCESS

**Status:** NVIDIA NGC API access pending approval  
**Impact:** Cannot use NVIDIA-specific models (Nemotron, Riva, NeMo)  
**Solution:** Use fully accessible open-source alternatives below

---

## 🎯 COMPLETE REPLACEMENT MODELS

### **1. CONVERSATIONAL LLM**

**OLD (NVIDIA):** Nemotron Nano 8B
**NEW (Accessible):** 

**Option A: Llama 3.1 8B (Recommended)**
```bash
# Via Ollama
ollama pull llama3.1:8b

# Via LM Studio
# Download from: lmstudio.ai
# Search for: "llama-3.1-8b"
```
- **Size:** ~5GB (Q4 quantization)
- **VRAM:** 6-8GB
- **Performance:** Excellent for conversation
- **License:** Open (Meta)

**Option B: Qwen2.5 7B**
```bash
# Via Ollama
ollama pull qwen2.5:7b

# Via LM Studio
# Search for: "qwen2.5-7b"
```
- **Size:** ~4.5GB (Q4)
- **VRAM:** 5-7GB
- **Performance:** Very good, multilingual
- **License:** Apache 2.0

---

### **2. VISION MODEL (CPU-Based for Observer)**

**OLD (NVIDIA):** Nemotron Nano VL 8B
**NEW (Accessible):**

**Option A: Qwen2-VL-7B (Recommended)**
```bash
# Via LM Studio
# Download: "Qwen2-VL-7B-Instruct"

# Via HuggingFace Transformers
pip install transformers torch pillow
```

**Python Implementation:**
```python
from transformers import Qwen2VLForConditionalGeneration, AutoTokenizer, AutoProcessor
from PIL import Image

# Load model (CPU inference)
model = Qwen2VLForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2-VL-7B-Instruct",
    torch_dtype="auto",
    device_map="cpu"  # Force CPU
)
processor = AutoProcessor.from_pretrained("Qwen/Qwen2-VL-7B-Instruct")

# Analyze image
def analyze_image(image_path, question="What's happening in this image?"):
    image = Image.open(image_path)
    
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "image", "image": image},
                {"type": "text", "text": question}
            ]
        }
    ]
    
    text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = processor(text=[text], images=[image], return_tensors="pt")
    
    outputs = model.generate(**inputs, max_new_tokens=128)
    response = processor.batch_decode(outputs, skip_special_tokens=True)[0]
    
    return response

# Usage
result = analyze_image("webcam_capture.jpg", "What is the person doing? What food is visible?")
# Returns: "The person is sitting at a desk working on a computer. A coffee mug is visible."
```

- **Size:** ~8GB
- **RAM:** 10-12GB CPU
- **Speed:** 10-15 seconds per analysis (acceptable for 30-sec interval monitoring)
- **Accuracy:** Very good for behavioral monitoring
- **License:** Apache 2.0

**Option B: Llama 3.2 Vision 11B**
```bash
# Via Ollama
ollama pull llama3.2-vision:11b

# Or via LM Studio
# Search for: "llama-3.2-vision-11b"
```
- **Size:** ~7GB (Q4)
- **RAM:** 12-14GB CPU
- **Speed:** 12-18 seconds per analysis
- **License:** Meta Llama 3.2 license

**Option C: CLIP + Simple Detection (Lightweight)**
```python
# For basic scene understanding if above models too slow
from transformers import CLIPProcessor, CLIPModel
import torch

model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

def quick_scene_classification(image_path):
    image = Image.open(image_path)
    
    # Predefined categories for behavioral monitoring
    categories = [
        "person eating food",
        "person working at computer",
        "person exercising",
        "person sleeping",
        "person sitting with good posture",
        "person sitting with poor posture",
        "empty room"
    ]
    
    inputs = processor(text=categories, images=image, return_tensors="pt", padding=True)
    outputs = model(**inputs)
    
    probs = outputs.logits_per_image.softmax(dim=1)[0]
    top_idx = probs.argmax().item()
    
    return {
        'activity': categories[top_idx],
        'confidence': float(probs[top_idx])
    }
```
- **Size:** ~600MB
- **RAM:** 2-3GB
- **Speed:** <1 second
- **Limitation:** Predefined categories only (no open-ended Q&A)

---

### **3. TTS (Text-to-Speech)**

**OLD (NVIDIA):** NVIDIA Riva TTS
**NEW (Accessible):**

**Option A: Chatterbox TTS (Docker - Already Working)**
```yaml
# docker-compose.yml
services:
  chatterbox-tts:
    image: chatterbox-tts:latest
    ports:
      - "5002:5002"
    volumes:
      - ./tts_cache:/cache
    environment:
      - GPU_ENABLED=true
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
```

**Python Client:**
```python
import requests

def speak(text, emotion='neutral'):
    response = requests.post(
        'http://localhost:5002/api/tts',
        json={'text': text, 'emotion': emotion}
    )
    return response.content  # Audio bytes
```

**Option B: F5-TTS (Docker - Already Working)**
```yaml
services:
  f5-tts:
    image: f5-tts:latest
    ports:
      - "5003:5003"
    volumes:
      - ./tts_cache:/cache
```

**Option C: Piper TTS (Lightweight, Local)**
```bash
# Install
pip install piper-tts

# Usage
echo "Hello, this is ARCHER" | piper --model en_US-lessac-medium --output_file speech.wav
```
- **Size:** ~50MB per voice model
- **Quality:** Good (neural voices)
- **Speed:** Real-time on CPU
- **License:** MIT

---

### **4. STT (Speech-to-Text)**

**Faster Whisper (Already Chosen - Perfect)**
```bash
pip install faster-whisper
```

```python
from faster_whisper import WhisperModel

# Load model (GPU preferred, CPU fallback)
model = WhisperModel("base", device="cuda", compute_type="float16")
# Or for CPU: device="cpu", compute_type="int8"

def transcribe(audio_path):
    segments, info = model.transcribe(audio_path, beam_size=5)
    text = " ".join([segment.text for segment in segments])
    return text
```

- **Models:** tiny, base, small, medium, large-v3
- **Recommended:** base (74M params) for real-time, medium (769M) for accuracy
- **GPU:** 1-2GB VRAM for base model
- **CPU:** Works but slower (3-5x real-time vs 0.2x real-time on GPU)
- **License:** MIT

---

### **5. EMBEDDINGS (for Memory/RAG)**

**OLD (NVIDIA):** NeMo 300M
**NEW (Accessible):**

**Option A: all-MiniLM-L6-v2 (Recommended)**
```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')

# Generate embeddings
texts = ["User talked about project deadline", "User discussed investment portfolio"]
embeddings = model.encode(texts)

# ChromaDB integration
import chromadb

client = chromadb.Client()
collection = client.create_collection("memories")

collection.add(
    documents=texts,
    embeddings=embeddings.tolist(),
    ids=["1", "2"]
)
```
- **Size:** 80MB
- **Dimensions:** 384
- **Speed:** Very fast (~5ms per sentence on CPU)
- **Quality:** Excellent for semantic search
- **License:** Apache 2.0

**Option B: BGE-small-en-v1.5**
```python
model = SentenceTransformer('BAAI/bge-small-en-v1.5')
```
- **Size:** 130MB
- **Dimensions:** 384
- **Quality:** Slightly better than MiniLM

---

### **6. CODING MODEL**

**Qwen2.5-Coder-7B (Already Chosen - Perfect)**
```bash
# Via Ollama
ollama pull qwen2.5-coder:7b

# Via LM Studio
# Search for: "qwen2.5-coder-7b"
```
- **Size:** ~4.5GB (Q4)
- **VRAM:** 5-7GB
- **Quality:** Excellent for code generation/debugging
- **License:** Apache 2.0

---

### **7. IMAGE GENERATION**

**FLUX-schnell (Already Chosen - Good)**
```bash
# Via ComfyUI or Automatic1111
# Download from: HuggingFace

# Or via Diffusers
pip install diffusers transformers accelerate
```

```python
from diffusers import FluxPipeline
import torch

pipe = FluxPipeline.from_pretrained("black-forest-labs/FLUX.1-schnell", torch_dtype=torch.float16)
pipe.to("cuda")

image = pipe(
    "A detailed diagram of a neural network architecture",
    num_inference_steps=4,  # Fast mode
    guidance_scale=0  # Schnell uses classifier-free guidance
).images[0]

image.save("output.png")
```
- **Size:** ~24GB (full), ~12GB (schnell quantized)
- **VRAM:** 8-12GB
- **Speed:** 1-2 seconds for 4 steps
- **Quality:** Very good
- **License:** Apache 2.0

**Alternative: Stable Diffusion Turbo**
- **Size:** ~7GB
- **VRAM:** 6-8GB
- **Speed:** 0.5-1 second
- **Quality:** Good

---

### **8. REASONING MODEL**

**DeepSeek-R1-Distill-8B (Already Chosen - Perfect)**
```bash
# Via Ollama
ollama pull deepseek-r1:8b

# Via LM Studio
# Search for: "deepseek-r1-distill-8b"
```
- **Size:** ~5GB (Q4)
- **VRAM:** 6-8GB
- **Quality:** Excellent chain-of-thought reasoning
- **License:** MIT

---

### **9. MENTAL HEALTH MODEL (Research Needed)**

**Option A: Fine-tune Llama 3.1 8B**
```python
# Use mental health conversation datasets
# Fine-tune on empathy, active listening, therapeutic responses
```

**Option B: Use Llama 3.1 8B with Specialized System Prompt**
```python
MENTAL_HEALTH_PROMPT = """You are a compassionate mental health companion.
Your training includes:
- Empathetic listening and validation
- CBT (Cognitive Behavioral Therapy) techniques
- Recognizing crisis situations
- Non-judgmental support
- Appropriate resource referrals

Respond with warmth, understanding, and evidence-based approaches."""
```

**Option C: Evaluate Mental-RoBERTa or MentalBERT**
```bash
pip install transformers

# For mental health text classification
from transformers import AutoTokenizer, AutoModelForSequenceClassification

model = AutoTokenizer.from_pretrained("mental/mental-roberta-base")
```


## 👁️ Observer & Sensor Signal Limitations (NO-NVIDIA)

The NVIDIA-free stack relies on open-source vision and sensor tooling
(e.g., OpenCV, MediaPipe, webcam inference, heuristic analysis).

⚠️ **Critical Limitation**

All observer-derived signals (vision, posture, activity inference,
environmental context, noise, presence) are **MEDIUM-LOW-CONFIDENCE inputs**.

These signals:
- Are heuristic or statistical
- May be incomplete, noisy, or misleading
- MUST NOT be treated as ground truth

### Downstream Usage Rules

Observer outputs:
- MAY inform prompts and contextual awareness
- MUST NOT directly trigger health, mental health, financial, or lifestyle
  interventions without corroboration

Valid corroboration includes:
- Temporal consistency (patterns over time)
- Memory history alignment
- Explicit user confirmation

Until validated sensor pipelines (e.g., RMS/Leq, calibrated vision models)
are implemented, observer signals remain **advisory only**.

---

## 🔧 COMPLETE DEPLOYMENT STACK

### **Local LLM Server**

**Option A: Ollama (Easiest)**
```bash
# Install
curl -fsSL https://ollama.ai/install.sh | sh

# Pull models
ollama pull llama3.1:8b
ollama pull qwen2.5-coder:7b
ollama pull deepseek-r1:8b
ollama pull llama3.2-vision:11b

# Server runs automatically at http://localhost:11434
```

**Option B: LM Studio (GUI + API)**
- Download from: lmstudio.ai
- Load models via GUI
- Start local server on port 1234
- Compatible with OpenAI API format

**Option C: Text Generation WebUI**
```bash
git clone https://github.com/oobabooga/text-generation-webui
cd text-generation-webui
pip install -r requirements.txt
python server.py --api
```

---

### **Python Environment Setup**

```bash
# Create environment
python -m venv venv_archer
source venv_archer/bin/activate  # Linux/Mac
# or
venv_archer\Scripts\activate  # Windows

# Install core dependencies
pip install --upgrade pip

# LLM interaction
pip install openai  # Works with local servers
pip install langchain langchain-openai

# Vision
pip install transformers torch pillow accelerate

# TTS/STT
pip install faster-whisper
pip install piper-tts  # If using Piper

# Embeddings & Vector DB
pip install sentence-transformers
pip install chromadb

# Memory
pip install mem0ai

# Investment Agent
pip install yfinance pandas numpy

# Utilities
pip install requests python-dotenv pydantic

# GUI
pip install PyQt6 opencv-python mediapipe

# Testing
pip install pytest pytest-asyncio
```

---

## 📊 VRAM BUDGET (16GB RTX 5080)

### **Typical Workload:**
```
Base Load:
- STT (Faster Whisper base): 1-2GB
- TTS (Chatterbox/F5 in Docker): 1-2GB
- Conversational LLM (Llama 3.1 8B): 6-8GB
  TOTAL: 8-12GB

Swappable (load on-demand):
- Vision Q&A (Llama 3.2 Vision 11B): 8-10GB
- Coding (Qwen2.5-Coder 7B): 5-7GB
- Image Gen (FLUX-schnell): 8-12GB
- Reasoning (DeepSeek-R1 8B): 6-8GB

Observer Vision runs on CPU (~10GB RAM)
```

### **Management Strategy:**
```python
class ModelSwapManager:
    def __init__(self):
        self.base_models = {
            'stt': 'faster-whisper',
            'tts': 'docker://chatterbox:5002',
            'conversational': 'ollama://llama3.1:8b'
        }
        self.current_specialized = None
        
    async def swap_to(self, model_type):
        """Unload current specialized, load new one"""
        if self.current_specialized:
            await self.unload(self.current_specialized)
        
        await self.load(model_type)
        self.current_specialized = model_type
        
    async def load(self, model_type):
        models = {
            'coding': 'ollama://qwen2.5-coder:7b',
            'vision': 'ollama://llama3.2-vision:11b',
            'image_gen': 'comfyui://flux-schnell',
            'reasoning': 'ollama://deepseek-r1:8b'
        }
        # Trigger model load
        
    async def unload(self, model_type):
        # Ollama unloads automatically after timeout
        pass
```

---

## ✅ FINAL TECH STACK SUMMARY

| Component | Model | Size | Deployment |
|-----------|-------|------|------------|
| **Conversational** | Llama 3.1 8B | 5GB | Ollama/LM Studio |
| **Vision (Observer)** | Qwen2-VL-7B | 8GB | CPU via Transformers |
| **Vision (Real-time)** | Llama 3.2 Vision 11B | 7GB | GPU via Ollama |
| **TTS** | Chatterbox or F5-TTS | 2GB | Docker |
| **STT** | Faster Whisper base | 1GB | GPU via Python |
| **Embeddings** | all-MiniLM-L6-v2 | 80MB | CPU via sentence-transformers |
| **Coding** | Qwen2.5-Coder-7B | 5GB | GPU via Ollama |
| **Image Gen** | FLUX-schnell | 12GB | GPU via Diffusers/ComfyUI |
| **Reasoning** | DeepSeek-R1-Distill-8B | 5GB | GPU via Ollama |
| **Mental Health** | Llama 3.1 8B (specialized prompt) | 5GB | GPU via Ollama |
| **Memory** | Mem0 + ChromaDB | - | Local |
| **Database** | SQLite | - | Local |

---

## 🚨 CRITICAL REMINDERS

1. **NO NVIDIA NGC API** - Don't reference Nemotron, Riva, or NeMo
2. **All models accessible** via Ollama, LM Studio, or HuggingFace
3. **No proprietary APIs** - everything runs locally
4. **TTS already working** - Chatterbox/F5-TTS in Docker
5. **Observer on CPU** - Qwen2-VL or Llama Vision, acceptable 10-15sec latency
6. **GPU swap strategy** - Base models stay loaded, specialized swap on-demand

---

## 📖 QUICK REFERENCE

**Need a model? Check here first:**
- Conversation: Llama 3.1 8B (`ollama pull llama3.1:8b`)
- Vision: Qwen2-VL-7B (HuggingFace) or Llama 3.2 Vision (Ollama)
- Coding: Qwen2.5-Coder-7B (`ollama pull qwen2.5-coder:7b`)
- Reasoning: DeepSeek-R1 8B (`ollama pull deepseek-r1:8b`)
- Embeddings: all-MiniLM-L6-v2 (`pip install sentence-transformers`)
- TTS: Chatterbox/F5-TTS (Docker - already configured)
- STT: Faster Whisper (`pip install faster-whisper`)

**All NVIDIA references removed. Everything is accessible!** ✅

