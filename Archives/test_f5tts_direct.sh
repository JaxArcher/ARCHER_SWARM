#!/bin/bash
# Simple test of F5-TTS API without GUI complications
echo "Testing F5-TTS API fix..."

cd /d/ARCHER_SWARM

# Try to run a simple Python test using any available method
if command -v python3 >/dev/null 2>&1; then
    echo "Found python3"
    python3 -c "
import sys
sys.path.insert(0, 'src')
sys.path.insert(0, 'venv_f5tts/lib/python3.12/site-packages')
try:
    from f5_tts.api import F5TTS
    print('✅ F5-TTS import successful')
    
    import torch
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f'Device: {device}')
    
    # Test constructor with correct parameters
    model = F5TTS(model='F5TTS_v1_Base', device=device)
    print('✅ F5-TTS constructor successful')
    
    print('🎉 F5-TTS API is working!')
except Exception as e:
    print(f'❌ Error: {e}')
    import traceback
    traceback.print_exc()
"
elif command -v python >/dev/null 2>&1; then
    echo "Found python"
    python -c "import sys; print('Python available')"
elif command -v py >/dev/null 2>&1; then
    echo "Found py"
    py -c "import sys; print('Python available')"
else
    echo "❌ No Python interpreter found"
fi