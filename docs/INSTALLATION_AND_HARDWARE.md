# Installation, Hardware Requirements & Production Deployment

> **Owner rule (PROJECT_RULES Rule 0):** all video picture, motion effects and thumbnails are made in Remotion only (`studio/`). Python never draws or animates a frame; it keeps its own role (voice/TTS + QC, ASR, timing, audio mix, props export, mux, QA).

This guide outlines setup instructions, hardware constraints, dependencies, and deployment strategies for running the AI Video Dubbing & Localization pipeline on **macOS (Apple Silicon)** and **Linux (NVIDIA CUDA GPU)** environments.

---

## 1. System Requirements & Hardware Comparison

| Specification | macOS (Apple Silicon M1/M2/M3/M4) | Linux (NVIDIA CUDA GPU) |
| :--- | :--- | :--- |
| **Target OS** | macOS 14+ (Sonoma, Sequoia) | Ubuntu 22.04 / 24.04 LTS |
| **Processor** | Apple M-series SoC (8+ CPU cores) | Intel Xeon / AMD EPYC / Ryzen (8+ cores) |
| **GPU / Neural Acceleration** | Metal Performance Shaders (`mps`) / VideoToolbox | NVIDIA GPU (RTX 3060+, RTX 4090, A10, T4, A100) |
| **Unified RAM / VRAM** | **Minimum 8 GB** (Fits Big-LaMa & Navoiy-TTS inference) | Minimum 12 GB VRAM (for GPU batching) |
| **Disk Space** | ~15 GB (with CosyVoice & Navoiy weights) | ~15 GB (5 GB models + venv + stems) |
| **Python Runtime** | Python 3.11.x | Python 3.11.x |
| **External Binaries** | FFmpeg 6.0+ (with VideoToolbox) | FFmpeg 6.0+ (with NVENC support) |

---

## 2. Inpainting Hardware Constraints: Big-LaMa vs. ProPainter

A crucial design consideration in this pipeline is video inpainting memory consumption.

### The 8 GB Unified Memory Reality (e.g. MacBook Pro M2, 8 GB RAM)
* On an 8 GB Apple Silicon Mac, macOS system processes, WindowServer, and background applications consume **3.0 to 4.0 GB of RAM**.
* This leaves approximately **3.5 to 4.5 GB of free RAM** available for AI models and video processing.

### Why Big-LaMa is the Optimal Architecture:
1. **Streaming Memory Architecture:**
   - In [`src/ai_inpaint.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/ai_inpaint.py), frames are piped on-the-fly via uncompressed FFmpeg `rawvideo` streams in mini-batches ($B = 4$).
   - The model never loads the full video into memory.
   - Total peak RAM usage is kept under **~1.5 GB**, leaving ample memory for the operating system and preventing memory paging (swap thrashing).
2. **Speed on Apple Silicon:**
   - Big-LaMa uses Fast Fourier Convolutions (FFC) which map efficiently onto Apple Silicon Metal Performance Shaders (`mps`).
   - Processes at **~5.7 fps** (~158 seconds for a 907-frame video).

### Why ProPainter is Infeasible on 8 GB Macs:
1. **High Memory Overhead:**
   - ProPainter computes optical flow completion (via RAFT) across multiple frames simultaneously and stores recurrent spatio-temporal attention features.
   - For 1080p video, ProPainter requires **8 to 14 GB+ of dedicated VRAM/RAM**.
   - Attempting to run ProPainter on an 8 GB unified memory machine causes immediate `OutOfMemoryError` or severe operating system freezes.
2. **Execution Latency:**
   - Optical flow computation on Apple Silicon without dedicated CUDA tensor cores runs at ~0.5 to 1.0 fps (requiring 20 to 30 minutes for a short 30-second video).

---

## 3. Choosing Your Setup Profile

Depending on your hardware, choose the most appropriate setup profile:

### Profile A: macOS Apple Silicon (M1/M2/M3/M4)
* **Inpainting:** Big-LaMa (`src/ai_inpaint.py`) accelerated via Apple Silicon Metal Performance Shaders (`mps`).
* **Vocal Separation:** Meta Demucs (`htdemucs`) on CPU/MPS.
* **TTS Engine:** Aisha Navoiy-TTS / CosyVoice2 voice cloner running 100% offline locally on CPU (MPS measured slower) with zero-copy memory mapping (`mmap=True`, 0.04s cold start); or a cloud engine (ElevenLabs / VoiceLab) selected with `medialab models use`.
* **Video Encoding:** Apple Silicon hardware-accelerated `h264_videotoolbox`.
* **RAM Footprint:** Streaming FFmpeg pipes keep peak memory under **~1.5 GB RAM**, ideal for 8 GB/16 GB Macs.

### Profile B: Linux Servers with NVIDIA CUDA GPU
* **Inpainting:** Big-LaMa on CUDA.
* **Vocal Separation:** Meta Demucs on CUDA.
* **TTS Engine:** Navoiy-TTS / CosyVoice2 (`fp16` on CUDA).
* **Video Encoding:** NVIDIA NVENC (`h264_nvenc`).
* **Benefits:** High-throughput batch inference and fast GPU dubbing.

---

## 4. macOS (Apple Silicon) Setup Guide

### 4.1 System Prerequisites
Install [Homebrew](https://brew.sh), FFmpeg, and `uv`:
```bash
# Install Homebrew dependencies
brew install ffmpeg git git-lfs

# Install uv (blazing-fast Python package installer)
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 4.2 Clone Repository & Create Virtual Environment
```bash
git clone https://github.com/USER/medialab.git
cd medialab

# Create virtual environment with uv
uv venv --python 3.11 .venv
source .venv/bin/activate

# Install all production dependencies
uv pip install -r requirements.txt
```

### 4.3 Download Model Weights (Only if using Navoiy-TTS)
If you plan to use local zero-shot voice cloning with Navoiy-TTS:
```bash
python scripts/download_models.py
```
The Uzbek ASR judge (`pretrained_models/whisper-small-uzbek`) is needed by **every** engine (TTS QC);
it is downloaded by the same script or fetched from `navai-uz/whisper-small-uzbek` on first use.

### 4.4 Optional: Cloud TTS Engines
```bash
# ElevenLabs (credential stored in the macOS Keychain by the CLI)
npm install -g @elevenlabs/cli && elevenlabs auth login
# VoiceLab.uz: put the key in .env (gitignored, never committed)
echo 'VOICELAB_API_KEY=...' >> .env

./medialab models                              # engines and model slots
./medialab models test --engine elevenlabs --text "Salom!"
./medialab models use elevenlabs --voice rustamjon   # make it the default
```
See [MODEL_SELECTION.md](MODEL_SELECTION.md).

### 4.5 Remotion Studio (motion graphics & MedKit)
```bash
cd studio && npm install          # Remotion 4.0.548; every @remotion/* is pinned to the same version
npx tsc --noEmit                  # type check
npx remotion studio               # preview: compositions MedExplainer, FxShowcase9x16, Viral*
cd .. && ./medialab remotion icons   # pictogram PNGs for MedKit (studio/public/medkit/icons/)
```
* Node 18+ and Chrome Headless Shell (downloaded by Remotion on first render). `remotion.config.ts` sets the ANGLE GL renderer.
* npm may warn that the `esbuild` install script was not approved; Remotion still bundles (checked with `require('esbuild')`).
* First render after a change can exceed the 30 s load timeout: renders pass `--timeout` ≥ 60000 (MedKit uses 120000-180000).
* Upgrade only with `npx remotion upgrade` so all `@remotion/*` stay on one version.

### 4.6 Claude Code tooling (optional, for AI-assisted video work)
* Remotion plugin (`remotion@remotion`, user scope): best-practices, markup, render, studio, elements ... skills.
* Skills in the repo: `.claude/skills/medialab-video/` (project rules for video work) and `.claude/skills/motion-design/` (LottieFiles, MIT).
* LottieFiles `creator-mcp` (local scope): `claude mcp add --transport http --scope local creator-mcp https://creator.mcp.lottiefiles.com/mcp`, then sign in with `/mcp`. Used to make the MedKit Lottie objects.

### 4.7 Optional: Remotion Lambda (AWS cloud rendering)
```bash
brew install awscli
aws login --region eu-central-1     # browser sign-in, temporary credentials; no access keys stored
aws configure set region eu-central-1
# one-time: IAM role "remotion-lambda-role" (trust: lambda.amazonaws.com, inline policy = `npx remotion lambda policies role`)
cd studio && npm install --save-exact @remotion/lambda@4.0.548
AWS_PROFILE=default npx remotion lambda functions deploy --memory=3008 --disk=10240 --timeout=900
cd .. && ./medialab remotion lambda-deploy
aws lambda get-account-settings --query 'AccountLimit.ConcurrentExecutions'   # 10 on a new account
```
* Remotion's credential pre-check does not see `aws login` sessions; `AWS_PROFILE=default` fixes it (the MedKit bridge sets it).
* License: Remotion is free for teams of 3 or fewer people (cloud rendering included). AWS cost is cents per render.
* For daily use prefer an IAM user limited to Remotion's user policy over the root account.

---

## 5. Critical macOS Compatibility Patches

The codebase includes built-in mitigations for known Apple Silicon and PyTorch 2.6+ quirks:

### 1. PyTorch 2.6+ `weights_only` Bottleneck
* **Issue:** Default `weights_only=True` performs recursive byte-by-byte AST opcode parsing on the 2.02 GB Navoiy checkpoint, taking over 4 minutes to load on macOS.
* **Solution:** Bypassed in [`src/tts/navoiy_engine.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/tts/navoiy_engine.py) using memory-mapped zero-copy deserialization:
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

### 3. Apple Silicon MPS Dynamic Shapes for Inpainting
* **Issue:** Early inpainting models fail or recompile repeatedly when input dimensions change between batches.
* **Solution:** Dimensions in [`src/ai_inpaint.py`](file:///Users/shakhzodtojiev/Downloads/Dev/medialab/src/ai_inpaint.py) are strictly fixed to multiples of 64 and 32 ($W=768, H=160$), ensuring zero JIT recompilations and full GPU throughput on Apple Silicon.
