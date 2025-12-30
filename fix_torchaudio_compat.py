#!/usr/bin/env python3
"""
Temporary fix for torchaudio compatibility issue with SpeechBrain
"""

import sys
import torchaudio

# Add the missing attribute for compatibility
def dummy_list_audio_backends():
    """Dummy implementation for compatibility with older SpeechBrain versions"""
    return []

# Monkey patch torchaudio to add the missing function
torchaudio.list_audio_backends = dummy_list_audio_backends

print("[SUCCESS] Applied torchaudio compatibility fix")
print(f"[INFO] torchaudio version: {torchaudio.__version__}")
print(f"[INFO] list_audio_backends function: {hasattr(torchaudio, 'list_audio_backends')}")