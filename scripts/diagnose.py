#!/usr/bin/env python3
"""
Diagnostic script to test ARCHER startup and capture all errors.
"""

import sys
import traceback
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

print("=" * 70)
print("ARCHER DIAGNOSTIC SCRIPT")
print("=" * 70)
print()

def test_import(module_name, import_statement):
    """Test a single import and report status."""
    try:
        print(f"Testing: {module_name}...", end=" ")
        exec(import_statement)
        print("✅ OK")
        return True
    except Exception as e:
        print(f"❌ FAILED")
        print(f"  Error: {e}")
        print(f"  Traceback:")
        traceback.print_exc(limit=3)
        print()
        return False

print("STEP 1: Testing Individual Imports")
print("-" * 70)

imports = [
    ("Voice Wake Word", "from src.voice.wake_word import WakeWordDetector"),
    ("Voice VAD", "from src.voice.vad import VadGate"),
    ("Voice Auth", "from src.voice.voice_auth import VoiceAuthenticator"),
    ("Voice STT", "from src.voice.stt import SpeechToText"),
    ("Voice TTS", "from src.voice.tts import TTSEngine"),
    ("Voice Fillers", "from src.voice.fillers import FillerPlayer"),
    ("Audio Buffer", "from src.voice.audio_buffer import AudioBuffer"),
    ("LLM Router", "from src.llm.router import LLMRouter"),
    ("Vision Observer", "from src.vision.observer import Observer"),
    ("Semantic Memory", "from src.memory.semantic_memory import SemanticMemory"),
    ("Agents", "from src.agents import TherapistAgent, TrainerAgent, ProfileLearner"),
    ("Event Bus", "from src.events.bus import bus"),
    ("Voice Pipeline", "from src.voice.voice_pipeline import VoicePipeline"),
]

results = {}
for name, stmt in imports:
    results[name] = test_import(name, stmt)

print()
print("STEP 2: Testing Main Initialization")
print("-" * 70)

try:
    print("Importing main components...")
    from src.voice.voice_pipeline import VoicePipeline
    from src.memory.semantic_memory import SemanticMemory
    from src.llm.router import LLMRouter
    from src.agents import TherapistAgent, TrainerAgent, ProfileLearner
    print("✅ Imports successful")

    print()
    print("Initializing semantic memory...")
    memory = SemanticMemory()
    print("✅ Memory initialized")

    print()
    print("Initializing LLM router...")
    llm = LLMRouter()
    print("✅ LLM router initialized")

    print()
    print("Initializing agents...")
    profile_learner = ProfileLearner(memory)
    therapist = TherapistAgent(llm, memory)
    trainer = TrainerAgent(llm, memory)
    print("✅ Agents initialized")

    print()
    print("Initializing voice pipeline...")
    pipeline = VoicePipeline()
    print("✅ Voice pipeline initialized")

    print()
    print("=" * 70)
    print("✅ ALL INITIALIZATION TESTS PASSED")
    print("=" * 70)
    print()
    print("NOTE: The system is ready to run, but will fall back to text mode")
    print("because faster-whisper is not installed and no microphone is available.")
    print()

except Exception as e:
    print()
    print("❌ INITIALIZATION FAILED")
    print("=" * 70)
    print(f"Error: {e}")
    print()
    print("Full traceback:")
    traceback.print_exc()
    print()
    sys.exit(1)

print()
print("STEP 3: Summary")
print("-" * 70)

passed = sum(1 for v in results.values() if v)
total = len(results)

print(f"Import Tests: {passed}/{total} passed")
print()

if passed == total:
    print("✅ System is ready to run!")
    print()
    print("To start ARCHER:")
    print("  python src/main.py")
    print()
    print("Note: Will run in text mode without microphone/camera")
else:
    print("⚠️  Some components have issues")
    print()
    print("Failed imports:")
    for name, success in results.items():
        if not success:
            print(f"  - {name}")
    print()
    print("The system may still run with degraded functionality.")

print()
print("=" * 70)
