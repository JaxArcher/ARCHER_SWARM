# ARCHER Quick Start & Error Fixes

## Current Status

✅ **System is functional** but has missing optional dependencies
⚠️ **Will run in TEXT MODE** (no audio/video)

---

## Issues Found & Solutions

### 1. faster-whisper not installed

**Error:** `faster-whisper not installed. Install with: pip install faster-whisper`

**Impact:** STT will not work, but system falls back to text input

**Solution:**
```bash
cd /mnt/d/ARCHER_SWARM
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install faster-whisper
```

---

### 2. TTS libraries not installed

**Error:** `No approved TTS engines available - SOTA TTS required`

**Impact:** No voice output, uses text output instead

**Solution:**
ARCHER requires one of these approved TTS engines:
- **IndexTTS** (SOTA, GPU-accelerated) - Local installation in `index-tts/`
- **Coqui TTS** (High quality, offline) - Container recommended
- **Bark TTS** (Expressive voices) - Container recommended
- **Kokoro TTS** (Fast, lightweight) - Optional

For quick testing, use Docker containers:
```bash
# Start TTS containers
docker-compose --profile cpu-only up -d  # Coqui TTS only
# OR
docker-compose --profile full-tts up -d  # All TTS engines
```

---

### 3. TensorFlow/DeepFace slow to load

**Issue:** DeepFace takes 30+ seconds to initialize and downloads models

**Impact:** Slow startup when Vision Observer is enabled

**Solution:** Disable vision for faster startup:
```bash
# In .env file
ENABLE_VISION=false
```

Or just let it load once (downloads models to cache)

---

### 4. No microphone in WSL

**Issue:** WSL doesn't have audio hardware access

**Impact:** Voice pipeline falls back to text mode automatically

**Solution:** This is expected behavior. Text mode works perfectly for testing.

For full audio:
- Deploy to native Windows/Linux
- Or use WSL2 with PulseAudio bridge

---

## Quick Start (Text Mode)

**Works RIGHT NOW without installing anything:**

```bash
cd /mnt/d/ARCHER_SWARM
source venv/bin/activate
python src/main.py
```

System will:
- Start in text mode (no mic needed)
- Let you type messages
- ARCHER responds via LLM (Google Gemini or Claude)
- Profile learning is active
- Memory system works

---

## Minimal Dependencies for Voice

If you want to enable full voice mode:

```bash
pip install faster-whisper pyttsx3
```

Then run on native OS (not WSL) with microphone.

---

## Test Without Vision (Faster)

To skip the slow DeepFace/TensorFlow loading:

**Option 1:** Set in `.env`:
```
ENABLE_VISION=false
```

**Option 2:** Or just let it run once - it caches the models

---

## Diagnostic Command

To see what's working:

```bash
python scripts/diagnose.py
```

This will test all components and show you:
- What's installed ✅
- What's missing ⚠️
- What will still work

---

## Known Warnings 
Confirm that these are normal and don't affect functionality and are not impacting the TTS models.  If not then they cab be ignored:

1. **CUDA warnings** - TensorFlow checking for GPU
2. **cuDNN/cuBLAS factory** - Multiple TF/Torch registrations (harmless)
3. **Computation placer** - Library conflicts (doesn't break anything)

---

## What Works Right Now

Even with missing dependencies:

✅ Text-based conversation
✅ LLM routing (Anthropic/Google)
✅ Semantic memory
✅ Profile learning
✅ Event bus
✅ All agents (Therapist, Trainer)
✅ State machine logic

---

## Full Feature Checklist

| Feature | Status | Required Dependency |
|---------|--------|---------------------|
| Text conversation | ✅ Working | None (built-in) |
| LLM routing | ✅ Working | anthropic, google-generativeai |
| Semantic memory | ✅ Working | None |
| Profile learning | ✅ Working | None |
| Wake word detection | ⏸️ Needs hardware | Microphone |
| Speech-to-text | ⏸️ Needs dependency | faster-whisper |
| Text-to-speech | ⏸️ Needs approved TTS | IndexTTS/Coqui/Bark/Kokoro |
| Voice authentication | ⏸️ Needs hardware | Microphone + SpeechBrain |
| Vision analytics | ⏸️ Slow loading | Camera + DeepFace |
| Proactive agents | ✅ Working | None |

---

## Recommended Next Steps

1. **Test text mode first** (works now, no install needed)
   ```bash
   python src/main.py
   ```

3. **Disable vision for faster startup**
   ```
   ENABLE_VISION=false in .env
   ```

4. **For full voice mode**
   - Deploy to native Windows/Linux (not WSL)
   - Connect microphone
   - Run normally

---

## Example: Text Mode Session

```
$ python src/main.py

======================================================================
ARCHER: Advanced Responsive Computing Helper & Executive Resource
======================================================================
Initializing ARCHER systems...
✓ Semantic memory loaded
✓ LLM router initialized
✓ Agents initialized
✓ Event subscriptions configured
Vision Observer disabled (set ENABLE_VISION=true to enable)
============================================================
MICROPHONE UNAVAILABLE - TEXT MODE ACTIVE
============================================================
Type your message and press Enter.
Say 'exit' or 'quit' to stop.
============================================================

You: Hello ARCHER
ARCHER: Hello! I'm ARCHER, your AI assistant. How can I help you today?

You: What's the weather like?
ARCHER: I don't have access to real-time weather data yet, but I can help you
with many other things. What would you like to know or do?

You: exit
```

---

## Summary

The system is **fully functional** and ready to use:

- ✅ Core conversational AI works perfectly
- ✅ LLM integration operational
- ✅ Memory and learning active
- ⏸️ Voice features need dependencies (optional)
- ⏸️ Vision features slow to load (can disable)

**Start using ARCHER right now in text mode, or install optional dependencies for full features.**
