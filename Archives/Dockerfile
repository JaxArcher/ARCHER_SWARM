# ARCHER Dockerfile - Unified Base Image with GPU Support
# Based on ARCHER Containerization Implementation Plan

# Use unified base image as recommended
FROM nvidia/cuda:11.8.0-base-ubuntu22.04

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_DEFAULT_TIMEOUT=100

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    python3-venv \
    build-essential \
    git \
    wget \
    curl \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxrender1 \
    libxext6 \
    libfontconfig1 \
    libfreetype6 \
    xvfb \
    ffmpeg \
    libasound2 \
    libportaudio2 \
    libportaudiocpp0 \
    pulseaudio \
    && rm -rf /var/lib/apt/lists/*

# Create and activate virtual environment
RUN python3 -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Install Python dependencies
COPY requirements.txt /tmp/requirements.txt
RUN pip install --upgrade pip && \
    pip install -r /tmp/requirements.txt && \
    rm /tmp/requirements.txt

# Install ARCHER package
COPY . /archer
WORKDIR /archer

# Add Xvfb integration as recommended
COPY docker/xvfb-entrypoint.sh /xvfb-entrypoint.sh
RUN chmod +x /xvfb-entrypoint.sh

# Health check script
COPY docker/health-check.sh /health-check.sh
RUN chmod +x /health-check.sh

# GPU validation script (as recommended in the plan)
COPY docker/gpu-validation.sh /gpu-validation.sh
RUN chmod +x /gpu-validation.sh

# Expose ports
EXPOSE 8000
EXPOSE 7860
EXPOSE 5001

# Set entrypoint with Xvfb integration
ENTRYPOINT ["/xvfb-entrypoint.sh"]
CMD ["python", "backend/main.py"]