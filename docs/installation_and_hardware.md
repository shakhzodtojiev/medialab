# Installation, Hardware Requirements & Production Deployment

This guide outlines setup instructions, dependencies, and deployment strategies for running the AI Video Dubbing pipeline on **macOS (Apple Silicon)** and **Linux (NVIDIA CUDA GPU)** environments.

---

## 1. System Requirements

| Specification | macOS (Apple Silicon) | Linux (NVIDIA CUDA GPU) |
| :--- | :--- | :--- |
| **OS** | macOS 14+ (Sonoma, Sequoia) | Ubuntu 22.04 / 24.04 LTS |
| **Processor** | Apple M1/M2/M3/M4 (8+ CPU cores) | Intel Xeon / AMD EPYC / Ryzen (4+ cores) |
| **GPU / Accelerator** | Metal Performance Shaders (MPS) | NVIDIA GPU (RTX 3060+, RTX 4090, A10, T4, A100) |
| **VRAM / Unified RAM** | Minimum 8 GB, Recommended 16 GB+ | Minimum 8 GB VRAM, Recommended 16 GB+ VRAM |
| **Disk Space** | ~15 GB (5 GB models + venv + stems) | ~15 GB (5 GB models + venv + stems) |
| **Python Runtime** | Python 3.11.x | Python 3.11.x |
| **External Binaries** | FFmpeg 6.0+ (with VideoToolbox) | FFmpeg 6.0+ (with NVENC support) |

---

## 2. macOS (Apple Silicon) Setup Guide

### 2.1 System Prerequisites
Install [Homebrew](https://brew.sh), FFmpeg, and the `uv` fast Python package manager:
```bash
# Install Homebrew dependencies
brew install ffmpeg git git-lfs

# Install uv (blazing-fast Python package installer)
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2.2 Clone Repository & Initialize Submodules
```bash
git clone https://github.com/USER/ai-video-dubbing.git
cd ai-video-dubbing

# Clone CosyVoice runtime with submodules
git submodule update --init --recursive
```

### 2.3 Virtual Environment Setup with `uv`
Create a dedicated Python 3.11 environment:
```bash
# Create virtual environment
uv venv --python 3.11 .venv
source .venv/bin/activate

# Install core PyTorch & audio processing
uv pip install torch torchvision torchaudio soundfile numpy==1.26.4

# Install critical compatibility packages (pinned)
uv pip install "setuptools<70" "pyarrow==18.1.0" "diffusers==0.32.2" "huggingface-hub==0.36.2"

# Install remaining pipeline dependencies
uv pip install demucs pillow edge-tts hyperpyyaml onnxruntime pyworld wetext wget inflect lightning
```

### 2.4 Download Model Weights
Run the automated model downloader:
```bash
python scripts/download_models.py
```
This downloads:
1. `FunAudioLLM/CosyVoice2-0.5B` base files (`campplus.onnx`, `speech_tokenizer_v2.onnx`, `flow.pt`, `hift.pt`, `CosyVoice-BlankEN/`).
2. `aisha-org/navoiy-tts` fine-tuned Uzbek checkpoint (`emotion_600h_joint.pt`).

---

## 3. Critical macOS Compatibility Patches

The codebase includes built-in mitigations for known Apple Silicon and PyTorch 2.6+ quirks:

### 1. PyTorch 2.6+ `weights_only` Bottleneck
* **Issue:** Default `weights_only=True` performs recursive AST pickle inspection on the 2 GB model file, taking 4 minutes to load on macOS.
* **Solution:** Bypassed using memory-mapped zero-copy deserialization:
  ```python
  torch.load(ckpt_path, map_location="cpu", weights_only=False, mmap=True)
  ```
  **Result:** Cold start loads in **0.04 seconds**.

### 2. Torchaudio 2.11+ TorchCodec Dependency
* **Issue:** Recent torchaudio releases on macOS mandate `torchcodec` for `torchaudio.load()` and `torchaudio.save()`.
* **Solution:** Seamless monkeypatch routing through `soundfile`:
  ```python
  def _patched_torchaudio_load(filepath, **kwargs):
      data, samplerate = sf.read(filepath)
      tensor = torch.from_numpy(data).float().T
      return tensor, samplerate
  torchaudio.load = _patched_torchaudio_load
  ```

### 3. CPU Core Parallelism
To maximize M-series performance, intra-op thread pooling is automatically pinned to 8 physical execution cores:
```python
if hasattr(torch, "set_num_threads"):
    torch.set_num_threads(8)
```

---

## 4. Linux + NVIDIA CUDA Production Deployment

Deploying on Linux with an NVIDIA GPU provides a **15x to 30x inference speedup** (Real-Time Factor drops from ~4.0 to ~0.2).

### 4.1 System Setup (Ubuntu 22.04 / 24.04 LTS)
```bash
# Update system & install FFmpeg with NVENC
sudo apt update && sudo apt install -y ffmpeg git git-lfs python3.11 python3.11-venv build-essential

# Ensure NVIDIA drivers & CUDA toolkit 12.1+ are installed
nvidia-smi
```

### 4.2 Python Environment Setup
```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip

# Install PyTorch with CUDA 12.1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# Install requirements
pip install -r requirements.txt
pip install onnxruntime-gpu
```

### 4.3 GPU Acceleration Features in CosyVoice2
On Linux/CUDA, CosyVoice2 unlocks:
1. **FP16 Half-Precision:** Automatic 2x speedup and 50% VRAM reduction.
2. **TensorRT (TRT):** Compiles the Flow matching estimator into optimized CUDA engine plans.
3. **vLLM Engine:** Continuous batching and PagedAttention for large-scale video dubbing APIs.

---

## 5. Dockerized Deployment

A production-ready Dockerfile for containerized deployment on cloud GPU instances (AWS EC2, RunPod, Vast.ai):

```dockerfile
# syntax=docker/dockerfile:1
FROM nvidia/cuda:12.1.1-cudnn8-runtime-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y \
    ffmpeg \
    git \
    git-lfs \
    python3.11 \
    python3.11-venv \
    python3-pip \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt /app/

RUN python3.11 -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

RUN pip install --no-cache-dir torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121 && \
    pip install --no-cache-dir -r requirements.txt

COPY . /app/
RUN python scripts/download_models.py

ENTRYPOINT ["python", "src/pipeline.py"]
CMD ["--engine", "navoiy", "--emotion", "calm"]
```

### Running with Docker:
```bash
# Build the image
docker build -t ai-video-dubbing:latest .

# Run container with full GPU access
docker run --gpus all -v $(pwd)/data:/app/data ai-video-dubbing:latest \
    --engine navoiy --emotion calm
```
