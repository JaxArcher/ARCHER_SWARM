# ARCHER CUDA Setup Guide for RTX 5080 - 24DEC2025

## Executive Summary

This guide provides comprehensive instructions for setting up CUDA drivers for the RTX 5080 GPU to enable GPU acceleration for ARCHER's TTS and STT systems.

## System Requirements

### Hardware
- **GPU**: NVIDIA RTX 5080 (16GB VRAM)
- **OS**: Ubuntu 22.04 LTS (recommended)
- **Disk Space**: 10GB+ for CUDA toolkit

### Software Prerequisites
- Linux kernel headers
- GCC compiler
- Make utility
- Proper NVIDIA GPU detection

## Step 1: System Preparation

### Update System Packages
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y build-essential linux-headers-$(uname -r)
```

### Install Required Dependencies
```bash
sudo apt install -y gcc make perl dkms libglvnd-dev
```

### Verify GPU Detection
```bash
lspci | grep -i nvidia
# Should show: NVIDIA Corporation Device [RTX 5080]
```

## Step 2: Install NVIDIA Drivers

### Add NVIDIA Repository
```bash
sudo add-apt-repository -y ppa:graphics-drivers/ppa
sudo apt update
```

### Install Recommended Driver for RTX 5080
```bash
sudo apt install -y nvidia-driver-525
```

### Verify Driver Installation
```bash
nvidia-smi
# Should show: NVIDIA-SMI 525.xx | Driver Version: 525.xx
```

## Step 3: Install CUDA Toolkit 11.8

### Download CUDA 11.8
```bash
wget https://developer.download.nvidia.com/compute/cuda/11.8.0/local_installers/cuda_11.8.0_520.61.05_linux.run
chmod +x cuda_11.8.0_520.61.05_linux.run
```

### Install CUDA (Silent Mode)
```bash
sudo ./cuda_11.8.0_520.61.05_linux.run --silent --toolkit --override
```

### Add CUDA to PATH
```bash
echo 'export PATH=/usr/local/cuda-11.8/bin:$PATH' >> ~/.bashrc
echo 'export LD_LIBRARY_PATH=/usr/local/cuda-11.8/lib64:$LD_LIBRARY_PATH' >> ~/.bashrc
source ~/.bashrc
```

### Verify CUDA Installation
```bash
nvcc --version
# Should show: Cuda compilation tools, release 11.8
```

## Step 4: Install cuDNN for CUDA 11.8

### Download cuDNN
```bash
wget https://developer.download.nvidia.com/compute/cudnn/8.6.0/local_installers/11.8/cudnn-linux-x86_64-8.6.0.163_cuda11-archive.tar.xz
```

### Install cuDNN
```bash
tar -xvf cudnn-linux-x86_64-8.6.0.163_cuda11-archive.tar.xz
sudo cp cudnn-*-archive/include/cudnn*.h /usr/local/cuda-11.8/include/
sudo cp -P cudnn-*-archive/lib/libcudnn* /usr/local/cuda-11.8/lib64/
sudo chmod a+r /usr/local/cuda-11.8/include/cudnn*.h /usr/local/cuda-11.8/lib64/libcudnn*
```

## Step 5: Install NVIDIA Container Toolkit

### Add NVIDIA Docker Repository
```bash
distribution=$(. /etc/os-release;echo $ID$VERSION_ID) \
  && curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add - \
  && curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list
```

### Install Container Toolkit
```bash
sudo apt update
sudo apt install -y nvidia-docker2
sudo systemctl restart docker
```

### Test NVIDIA Docker
```bash
sudo docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi
```

## Step 6: Install PyTorch with CUDA 11.8

### Uninstall CPU-only PyTorch
```bash
pip uninstall -y torch torchaudio
```

### Install GPU-enabled PyTorch
```bash
pip install torch==2.0.1+cu118 torchaudio==2.0.2+cu118 --extra-index-url https://download.pytorch.org/whl/cu118
```

### Verify PyTorch CUDA Support
```bash
python3 -c "import torch; print('CUDA Available:', torch.cuda.is_available()); print('Device:', torch.cuda.get_device_name(0))
"
# Should show: CUDA Available: True
# Should show: Device: NVIDIA RTX 5080
```

## Step 7: Configure Environment Variables

### Add to ~/.bashrc
```bash
echo 'export CUDA_HOME=/usr/local/cuda-11.8' >> ~/.bashrc
echo 'export CUDA_VISIBLE_DEVICES=0' >> ~/.bashrc
echo 'export NVIDIA_VISIBLE_DEVICES=all' >> ~/.bashrc
echo 'export NVIDIA_DRIVER_CAPABILITIES=compute,utility' >> ~/.bashrc
source ~/.bashrc
```

## Step 8: Test GPU Acceleration

### Test PyTorch GPU
```bash
python3 -c "
import torch
import time

# Test GPU tensor operations
device = torch.device('cuda:0')
a = torch.randn(1000, 1000, device=device)
b = torch.randn(1000, 1000, device=device)

start = time.time()
c = torch.matmul(a, b)
end = time.time()

print(f'GPU Matrix Multiplication: {end-start:.4f} seconds')
print(f'Result shape: {c.shape}')
print(f'Result device: {c.device}')
"
```

### Test CUDA with ARCHER
```bash
cd /mnt/d/ARCHER_SWARM
python3 -c "
import torch
print('CUDA Available:', torch.cuda.is_available())
print('CUDA Device Count:', torch.cuda.device_count())
if torch.cuda.is_available():
    print('Device Name:', torch.cuda.get_device_name(0))
    print('Memory Total:', torch.cuda.get_device_properties(0).total_memory / 1024**3, 'GB')
"
```

## Step 9: Docker Configuration for GPU

### Create Dockerfile with CUDA Support
```dockerfile
FROM nvidia/cuda:11.8.0-base-ubuntu22.04

# Install Python and dependencies
RUN apt-get update && apt-get install -y \
    python3.10 \
    python3-pip \
    python3-venv \
    && rm -rf /var/lib/apt/lists/*

# Set up Python environment
ENV PYTHONUNBUFFERED=1
WORKDIR /app

# Install PyTorch with CUDA 11.8
RUN pip install torch==2.0.1+cu118 torchaudio==2.0.2+cu118

# Install other dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy application code
COPY . .

# Set environment variables
ENV CUDA_VISIBLE_DEVICES=0
ENV NVIDIA_VISIBLE_DEVICES=all

CMD ["python", "src/main.py"]
```

### Run Docker Container with GPU
```bash
cd /mnt/d/ARCHER_SWARM
docker build -t archer-gpu .
docker run --gpus all -it archer-gpu
```

## Troubleshooting Guide

### Issue 1: "NVIDIA-SMI has failed"
**Solution**: Reinstall drivers
```bash
sudo apt purge -y nvidia-*
sudo apt autoremove -y
sudo reboot
# Then reinstall drivers
```

### Issue 2: "CUDA driver version is insufficient"
**Solution**: Install matching driver version
```bash
sudo apt install -y nvidia-driver-520
```

### Issue 3: "Could not load dynamic library libcufft"
**Solution**: Reinstall CUDA toolkit
```bash
sudo apt install -y cuda-toolkit-11-8
```

### Issue 4: Docker GPU access denied
**Solution**: Add user to docker group
```bash
sudo usermod -aG docker $USER
newgrp docker
```

## Performance Verification

### Expected Performance Metrics
```
# Test with:
python3 -c "
import torch
import time

# GPU Performance Test
device = torch.device('cuda:0')
for size in [1000, 2000, 4000]:
    a = torch.randn(size, size, device=device)
    b = torch.randn(size, size, device=device)
    
    start = time.time()
    c = torch.matmul(a, b)
    elapsed = time.time() - start
    
    flops = 2 * size ** 3 / elapsed / 1e9
    print(f'Size {size}x{size}: {elapsed:.4f}s, {flops:.1f} GFLOPS')
"
```

**Expected Results for RTX 5080:**
- Size 1000x1000: ~0.5-1.0ms, 1-2 TFLOPS
- Size 2000x2000: ~3-5ms, 2-3 TFLOPS
- Size 4000x4000: ~20-30ms, 3-4 TFLOPS

## Maintenance and Updates

### Check for Driver Updates
```bash
sudo apt update
sudo apt list --upgradable | grep nvidia
```

### Update CUDA Toolkit
```bash
sudo apt upgrade cuda-11-8
```

### Monitor GPU Usage
```bash
watch -n 1 nvidia-smi
```

## Security Considerations

### Secure CUDA Installation
```bash
# Set proper permissions
sudo chmod 644 /usr/local/cuda-11.8/lib64/libcudart.so
sudo chmod 644 /usr/local/cuda-11.8/lib64/libcudnn*.so
```

### Docker Security
```bash
# Use non-root user in container
USER archer
RUN useradd -m archer
```

## Final Verification Checklist

- [ ] NVIDIA drivers installed (nvidia-smi works)
- [ ] CUDA toolkit installed (nvcc --version works)
- [ ] cuDNN installed and accessible
- [ ] PyTorch detects CUDA (torch.cuda.is_available() == True)
- [ ] Docker GPU access works
- [ ] ARCHER launches with GPU acceleration
- [ ] TTS uses GPU (IndexTTS on CUDA)
- [ ] STT uses GPU (Faster-Whisper on CUDA)

## Conclusion

This guide provides complete instructions for setting up CUDA 11.8 with the RTX 5080 GPU. The setup includes:

1. **NVIDIA Drivers**: Version 525 for RTX 5080 compatibility
2. **CUDA Toolkit**: Version 11.8 for PyTorch 2.0.1
3. **cuDNN**: Version 8.6.0 for deep learning acceleration
4. **PyTorch**: GPU-enabled version with CUDA 11.8 support
5. **Docker**: NVIDIA Container Toolkit for GPU access

**Estimated Time**: 60-90 minutes for complete setup
**Expected Outcome**: Full GPU acceleration for ARCHER's TTS and STT systems

**Next Step**: Proceed with Docker configuration and LM Studio setup.