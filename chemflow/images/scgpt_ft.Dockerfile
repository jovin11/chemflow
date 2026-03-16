# Base image with CUDA 11.7 and cuDNN 8
FROM nvidia/cuda:11.7.1-cudnn8-devel-ubuntu20.04

# Suppress interactive prompts
ENV DEBIAN_FRONTEND=noninteractive

# Target architecture for NVIDIA A100 (Ampere, compute capability 8.0)
ENV TORCH_CUDA_ARCH_LIST="8.0"

# Install OS-level dependencies + Python 3.10 + build tools + rclone
RUN apt-get update && \
    apt-get install -y software-properties-common && \
    add-apt-repository ppa:deadsnakes/ppa -y && \
    apt-get update && \
    apt-get install -y \
       python3.10 python3.10-dev python3.10-venv python3.10-distutils \
       curl wget unzip git build-essential ninja-build rclone && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# Pip for Python 3.10 and upgrade packaging tools
RUN curl -sS https://bootstrap.pypa.io/get-pip.py | python3.10 && \
    python3.10 -m pip install --upgrade pip setuptools wheel

# Set python3 default to point to Python 3.10
RUN update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.10 1

# Check versions
RUN python3.10 --version && python3.10 -m pip --version

# Create and set the working directory 
WORKDIR /workspace
RUN chmod -R 777 /workspace

# Copy rclone config
RUN mkdir -p /root/.config/rclone/
COPY rclone.conf /root/.config/rclone/rclone.conf

# Install Python dependencies from requirements.txt
COPY requirements.txt /workspace/requirements.txt
RUN python3.10 -m pip install -r /workspace/requirements.txt \
    --extra-index-url https://download.pytorch.org/whl/cu117

# Install scGPT
RUN python3.10 -m pip install scGPT

# Build FlashAttention from source (v1.0.4)
RUN git clone https://github.com/HazyResearch/flash-attention && \
    cd flash-attention && \
    git checkout v1.0.4 && \
    export FORCE_CUDA=1 && \
    python3.10 setup.py install && \
    cd .. && rm -rf flash-attention

# Default shell on container start
CMD ["/bin/bash"]
