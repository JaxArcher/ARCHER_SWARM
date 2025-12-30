Create src/requirements.txt. CRITICAL CONSTRAINT: You must resolve dependency conflicts.
1. Ensure 'numpy' version is compatible with both 'openwakeword' (needs <2.0) and 'pyannote.audio'.
2. Ensure 'torch' version matches what 'pyannote.audio' expects.
3. Include 'onnxruntime-gpu' for the RTX 5080.
4. Include 'sounddevice' and 'scipy'.
Output a highly specific, pinned list.
