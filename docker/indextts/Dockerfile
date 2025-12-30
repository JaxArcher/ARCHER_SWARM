# IndexTTS Service Dockerfile
# GPU-optimized container for state-of-the-art TTS

FROM nvidia/cuda:11.8.0-base-ubuntu22.04

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    python3.10 \
    python3-pip \
    python3.10-venv \
    build-essential \
    libsndfile1 \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set Python 3.10 as default
RUN update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.10 1
RUN update-alternatives --install /usr/bin/python python /usr/bin/python3.10 1

# Set working directory
WORKDIR /app

# Copy local IndexTTS instead of git clone
COPY ./index-tts /app/index-tts

# Install IndexTTS with GPU support
RUN pip install --no-cache-dir torch==2.8.1+cu121 torchaudio==2.8.1+cu121 --extra-index-url https://download.pytorch.org/whl/cu121
RUN pip install --no-cache-dir -e .

# Install additional dependencies
RUN pip install --no-cache-dir fastapi uvicorn
