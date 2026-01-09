# ARCHER Core Application Dockerfile
# CUDA 11.8 optimized for RTX 5080 compatibility

FROM nvidia/cuda:11.8.0-base-ubuntu22.04

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3.10 \
    python3-pip \
    python3-venv \
    libsndfile1 \
    portaudio19-dev \
    libasound2-dev \
    libgl1-mesa-glx \
    libxcb-xinerama0 \
    libxcb-icccm4 \
    libxcb-image0 \
    libxcb-keysyms1 \
    libxcb-render-util0 \
    libxcb-util1 \
    libxkbcommon-x11-0 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set Python 3.10 as default
RUN update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.10 1
RUN update-alternatives --install /usr/bin/python python /usr/bin/python3.10 1

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies with exact versions for compatibility
RUN pip install --no-cache-dir --upgrade pip
RUN pip install --no-cache-dir torch==2.0.1+cu118 torchaudio==2.0.2+cu118 --extra-index-url https://download.pytorch.org/whl/cu118
RUN pip install --no-cache-dir -r requirements.txt

# Install GUI dependencies
RUN pip install --no-cache-dir PyQt6==6.4.0 pyvista==0.46.4 pyvistaqt==0.11.3

# Install additional core dependencies
RUN pip install --no-cache-dir \
    psutil==5.9.5 \
    opencv-python \
    pygame \
    python-dotenv \
    google-generativeai \
    tf-keras \
    faster-whisper \
    ctranslate2 \
    openwakeword \
    speechbrain \
    anthropic \
    openai \
    chromadb \
    pinecone-client \
    sentence-transformers

# Copy source code
COPY src/ ./src/
COPY *.py ./
# COPY *.md ./
# COPY .env ./

# Create necessary directories
RUN mkdir -p logs data models assets/fillers

# Set environment variables
ENV PYTHONPATH=/app
ENV CUDA_VISIBLE_DEVICES=0
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV TF_ENABLE_ONEDNN_OPTS=0
ENV ENABLE_GUI=true
ENV ENABLE_VISION=false

# Expose ports
EXPOSE 8000 5001

# Health check endpoint
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python3 -c "import torch; print('CUDA:', torch.cuda.is_available())" || exit 1

# Default command
CMD ["python3", "src/main.py"]