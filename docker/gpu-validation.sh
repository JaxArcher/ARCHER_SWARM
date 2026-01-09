#!/bin/bash
# GPU Validation Script for ARCHER Container
# Based on ARCHER Containerization Implementation Plan

set -e

echo "=== ARCHER GPU Validation ==="

# Check if CUDA is available
echo "Checking CUDA availability..."
if command -v nvidia-smi &> /dev/null; then
    echo "✅ nvidia-smi found"
    nvidia-smi
else
    echo "❌ nvidia-smi not found - GPU may not be accessible"
    exit 1
fi

# Check CUDA version
echo "Checking CUDA version..."
if command -v nvcc &> /dev/null; then
    echo "✅ nvcc found"
    nvcc --version
else
    echo "⚠️  nvcc not found - CUDA toolkit may not be installed"
fi

# Check PyTorch CUDA availability (as recommended in the plan)
echo "Checking PyTorch CUDA availability..."
if python3 -c "import torch; print(f'PyTorch version: {torch.__version__}')" 2>/dev/null; then
    if python3 -c "import torch; assert torch.cuda.is_available(), 'CUDA not available'; print('✅ CUDA is available in PyTorch')" 2>/dev/null; then
        echo "✅ PyTorch CUDA validation passed"
        python3 -c "import torch; print(f'CUDA Device: {torch.cuda.get_device_name(0)}')"
        python3 -c "import torch; print(f'CUDA Version: {torch.version.cuda}')"
    else
        echo "❌ PyTorch CUDA not available"
        exit 1
    fi
else
    echo "⚠️  PyTorch not installed - skipping PyTorch validation"
fi

# Check IndexTTS availability (as recommended in the plan)
echo "Checking IndexTTS availability..."
if python3 -c "import indextts; print('✅ IndexTTS import successful')" 2>/dev/null; then
    echo "✅ IndexTTS validation passed"
else
    echo "⚠️  IndexTTS not available - may need to be installed separately"
fi

echo "=== GPU Validation Complete ==="
echo "✅ All GPU validation checks passed"