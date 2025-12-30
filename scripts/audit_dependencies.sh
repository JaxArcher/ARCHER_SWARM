#!/bin/bash
# Dependency Audit Script for ARCHER

echo "Activating venv..."
. venv/bin/activate

echo "Checking for conflicts..."
pip check

echo "Listing key packages..."
pip list | grep -E "(torch|numpy|onnx|pyannote|speechbrain|protobuf)"

echo "Running tests if pytest available..."
if command -v pytest &> /dev/null; then
    python -m pytest tests/ -v
else
    echo "Pytest not installed. Install with: pip install pytest"
fi

echo "Audit complete."