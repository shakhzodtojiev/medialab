# Installation and hardware

How to set up medialab on **macOS (Apple Silicon)**, the main machine (an M2), and on **Linux with an NVIDIA GPU**,
plus the hardware limits that shaped the design.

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

## 1.1 The machine in use

Read from the machine on 2026-12-28. Update this section the same day a part, a version or a setting changes; the commands
are below the tables. No serial numbers, names of the computer or addresses here: the repository is public.

| Hardware | |
| :--- | :--- |
| Computer | MacBook Pro (Mac14,7), Apple M2 |
| Processor | 8 cores: 4 performance, 4 efficiency |
| GPU | 10 cores, Metal 4; VideoToolbox encodes H.264, HEVC and ProRes |
| Memory | 8 GB, shared by the processor and the GPU |
| Disk | 228 GB SSD (APFS), 66 GB free that day |

| Software | Version | Used for |
| :--- | :--- | :--- |
| macOS | 27.3.1 | |
| Python (`.venv`) | 3.11.15, packages pinned in `uv.lock` | the kit |
| torch / torchaudio / transformers | 2.14.1 / 2.11.0 / 4.43.4 | the local voice on the processor, the judges |
| demucs, librosa, yt-dlp | 4.1.0, 0.11.0, 2026.12.6 | stems, pitch, downloads |
| Python (`.venv-mlx`) | 3.12.13, mlx 0.33.0, mlx-audio-plus 0.1.8 | the local voice on the GPU |
| Node / npm | 26.15.1 / 11.21.3 | Remotion |
| Remotion, three | 4.0.549, 0.169.0 | every picture |
| FFmpeg | 9.1 (Homebrew, without `drawtext`) | sound and video files |
| uv, git, gh | 0.11.21, 2.54.0, 2.108.0 | packages, repository, CI |

| Space on the disk | |
| :--- | :--- |
| `pretrained_models/` | 6.5 GB (Navoiy-TTS, its MLX copy, CosyVoice2, whisper-small-uzbek, Real-ESRGAN) |
| Hugging Face cache | 2.2 GB (letter judge `sarahai/uzbek-stt-3`, HTDemucs, Big-LaMa and others) |
| `.venv`, `.venv-mlx`, `studio/node_modules` | 1.7, 2.1, 1.5 GB |

| Setting | Value | Why |
| :--- | :--- | :--- |
| Heavy jobs at once | one | with 8 GB two of them push each other into swap |
| `MEDIALAB_TTS_DEVICE` | not set: the GPU through MLX once it is installed; `cpu` goes back to the processor | the GPU is 2 to 3 times faster |
| `MEDIALAB_ASR_DEVICE` | not set: the recognisers on the GPU; `cpu` goes back to the processor | the same text in two thirds of the time |
| Voicing and judging | separate processes, one after the other | the voice model and the judges do not fit together |
| Remotion | concurrency 2, ANGLE, `bt709`, PNG frames (`studio/remotion.config.ts`); DocFilm 4 tabs with JPEG frames for a draft, 3 with PNG for a final (`src/films/docfilm.py`) | more tabs are slower on 8 GB; right colours |

| Measured on it | |
| :--- | :--- |
| One local take, processor | about 20 s |
| One local take, GPU | about 8 s when nothing else runs; 13 s on average over 82 takes of a day with other programs open |
| Dub of 25:47 at 4K, from finished takes to the file | about 15 min; the picture alone about 13 |
| 4K encoding of 15 s, scaled by the processor or by the GPU (`scale_vt`) | 7.1 s and 7.3 s: the video chip's own encoder, used already, is the limit |
| Remotion, 60 frames of a DocFilm scene (`lumen`) at 4K, 3 tabs, start included (2026-12-28) | 17.8 s with `--gl=angle` (the GPU, the kit's setting); 162 s with `--gl=swangle` (no GPU); 16.6 s with the video chip encoding (`--hardware-acceleration=required`, 40 Mbit/s), a file 2.8 times as large: not worth it |

**What runs where.** Not everything gains from the GPU; each step stands where it was measured or can only run:

| Step | Runs on | Measured, or why |
| :--- | :--- | :--- |
| Local voice (Navoiy-TTS) | GPU (MLX) | 8 to 13 s a take instead of about 20 |
| Uzbek recogniser, letter judge | GPU (MPS) | 49.5 s of speech: 7.2 and 1.7 s instead of 10.4 and 3.9, letter for letter the same text |
| Voice separation (Demucs) | GPU (MPS), its own default | 30 s of sound: 10 s instead of 14, start included |
| Speech recognition of the original (Whisper), Big-LaMa | GPU (MPS) | |
| Real-ESRGAN upscaling | GPU (Vulkan over Metal) | |
| Drawing Remotion's frames | GPU (ANGLE), with the processor for the page and the PNG files | 9 times slower without it |
| Encoding a dub's 4K picture | the chip's video encoder | not needed at all when only the voice is new |
| Encoding DocFilm's picture | processor (x264) | the video encoder saves 7 % and makes the file 2.8 times as large |
| Scaling a dub to 4K, laying labels over it | processor | `scale_vt` was no faster, the encoder is the limit |
| Pitch, pauses, mixing, loudness | processor | librosa, numpy and FFmpeg have no GPU path here |
| Word times of a film's subtitles (`forced_align`, local) | GPU (MPS), with the recogniser | |
| Word times (`word_aligner`) | processor | not tried on the GPU |

Close the browser during a long job: the swap was at 4.2 of 5 GB while voicing. Keep the lid open, a closed lid stops a render.

```bash
system_profiler SPHardwareDataType SPDisplaysDataType | grep -E "Model|Chip|Cores|Memory|Metal"   # leaves the serial number out
sw_vers -productVersion; df -h /; sysctl vm.swapusage
.venv/bin/python -V; .venv-mlx/bin/python -V; node -v; npm -v; ffmpeg -version | head -1; uv --version
uv pip list --python .venv/bin/python; uv pip list --python .venv-mlx/bin/python
./medialab status                                    # models, voices and jobs of the kit
```

---

## 2. Inpainting Hardware Constraints: Big-LaMa vs. ProPainter

A crucial design consideration in this pipeline is video inpainting memory consumption.

### The 8 GB Unified Memory Reality (e.g. MacBook Pro M2, 8 GB RAM)
* On an 8 GB Apple Silicon Mac, macOS system processes, WindowServer, and background applications consume **3.0 to 4.0 GB of RAM**.
* This leaves approximately **3.5 to 4.5 GB of free RAM** available for AI models and video processing.

### Why Big-LaMa is the Optimal Architecture:
1. **Streaming Memory Architecture:**
   - In [`src/media/ai_inpaint.py`](../src/media/ai_inpaint.py), frames are piped on-the-fly via uncompressed FFmpeg `rawvideo` streams in mini-batches ($B = 4$).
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
* **Inpainting:** Big-LaMa (`src/media/ai_inpaint.py`) accelerated via Apple Silicon Metal Performance Shaders (`mps`).
* **Vocal Separation:** Meta Demucs (`htdemucs`) on CPU/MPS.
* **TTS Engine:** Aisha Navoiy-TTS / CosyVoice2 voice cloner running 100% offline locally on CPU (MPS measured slower) or, 2 to 3 times faster, on the GPU through MLX ([TTS_AND_VOICE_CLONING.md](TTS_AND_VOICE_CLONING.md)) with zero-copy memory mapping (`mmap=True`, 0.04s cold start); or a cloud engine (ElevenLabs / VoiceLab) selected with `medialab models use`.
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
git clone https://github.com/shakhzodtojiev/medialab.git
cd medialab

# One command: creates .venv (Python 3.11) and installs every dependency pinned in uv.lock,
# plus the dev tools (pytest, ruff). Run it again after a `git pull` to stay in step.
uv sync
source .venv/bin/activate

# Add or upgrade a package: `uv add <name>==<version>` (updates pyproject.toml and uv.lock).
```

### 4.3 Download Model Weights (Only if using Navoiy-TTS)
The local voices need two runtimes beside the code (git-ignored) and the weights. The versions below are the ones medialab
runs with; a newer one is untested:
```bash
git clone --recursive https://github.com/FunAudioLLM/CosyVoice.git        # the engine, with Matcha-TTS
git -C CosyVoice checkout 074ca6d && git -C CosyVoice submodule update --init --recursive
GIT_LFS_SKIP_SMUDGE=1 git clone https://huggingface.co/aisha-org/navoiy-tts   # only emotions_40h.json is read from it
GIT_LFS_SKIP_SMUDGE=1 git -C navoiy-tts checkout 7060e5e
uv run python scripts/download_models.py      # about 5 GB into pretrained_models/ (--skip-lama, --skip-uz-asr leave parts out)
```
The Uzbek ASR judge (`pretrained_models/whisper-small-uzbek`) is needed by **every** engine (TTS QC);
it is downloaded by the same script or fetched from `navai-uz/whisper-small-uzbek` on first use.

### 4.4 ElevenLabs (required for clinic videos) and other cloud engines
Clinic videos speak with Farruh: ElevenLabs, or the same speaker on VoiceLab when its credits run out. A Short's captions are
always timed by ElevenLabs.
```bash
# ElevenLabs (credential stored in the macOS Keychain by the CLI)
npm install -g @elevenlabs/cli && elevenlabs auth login
elevenlabs user subscription get                 # credits left; check before voicing
# VoiceLab.uz: put the key in .env (gitignored, never committed)
echo 'VOICELAB_API_KEY=...' >> .env

./medialab models                              # engines and model slots
./medialab models test --engine elevenlabs --text "Salom!"
```
See [MODEL_SELECTION.md](MODEL_SELECTION.md).

### 4.5 Style references (optional)
* **YouTube:** nothing to set up; yt-dlp is a Python dependency and ffmpeg converts clips to HEVC + AAC
  (`hevc_videotoolbox`). `--cookies-from-browser chrome` for age-restricted videos.
* **Pinterest:** an app on developers.pinterest.com with Trial access, then "Generate access token" with
  `boards:read` and `pins:read` (a test token lasts 24 hours):
  ```bash
  echo 'PINTEREST_ACCESS_TOKEN=...' >> .env      # gitignored, never committed or printed
  ./medialab refs pinterest
  ```

### 4.6 Remotion Studio (every picture)
```bash
cd studio && npm install          # Remotion 4.0.549; every @remotion/* is pinned to the same version
npx tsc --noEmit                  # type check
npx remotion studio               # preview: DocFilm, DocShort, MedKit, dubbing
cd .. && ./medialab remotion icons   # list MedKit's SVG pictograms (studio/src/medkit/art/icons.tsx)
```
* Node 18+ and Chrome Headless Shell (downloaded by Remotion on first render). `remotion.config.ts` sets the ANGLE GL renderer.
* npm may warn that the `esbuild` install script was not approved; Remotion still bundles (checked with `require('esbuild')`).
* First render after a change can exceed the 30 s load timeout: renders pass `--timeout` ≥ 60000 (MedKit uses 120000-180000).
* Upgrade only with `npx remotion upgrade` so all `@remotion/*` stay on one version.

### 4.7 Claude Code tooling (optional, for AI-assisted video work)
* Remotion plugin (`remotion@remotion`, user scope): best-practices, markup, render, studio, elements ... skills.
* Skills in the repo (`.claude/skills/`, loaded by themselves): `medialab-video`, `docfilm` and `uzbek-writing` (how work is done here) and the borrowed ones with their licences; what each is for is in [SKILLS.md](SKILLS.md).
* LottieFiles `creator-mcp` (local scope): `claude mcp add --transport http --scope local creator-mcp https://creator.mcp.lottiefiles.com/mcp`, then sign in with `/mcp`. Used to make the MedKit Lottie objects.
* Also used, installed as plugins with `/plugin`: `superpowers`, `frontend-design`, `ui-ux-pro-max`, `engineering`. `dataviz` comes with Claude Code.

### 4.8 Optional: Remotion Lambda (AWS cloud rendering)
```bash
brew install awscli
aws login --region eu-central-1     # browser sign-in, temporary credentials; no access keys stored
aws configure set region eu-central-1
# one-time: IAM role "remotion-lambda-role" (trust: lambda.amazonaws.com, inline policy = `npx remotion lambda policies role`)
cd studio && npm install --save-exact @remotion/lambda@4.0.549
AWS_PROFILE=default npx remotion lambda functions deploy --memory=3008 --disk=10240 --timeout=900
cd .. && ./medialab remotion lambda-deploy
aws lambda get-account-settings --query 'AccountLimit.ConcurrentExecutions'   # 10 on a new account
```
* Remotion's credential pre-check does not see `aws login` sessions; `AWS_PROFILE=default` fixes it (the MedKit bridge sets it).
* License: Remotion is free for teams of 3 or fewer people (cloud rendering included). AWS cost is cents per render.
* For daily use prefer an IAM user limited to Remotion's user policy over the root account.

---

### 4.9 Where the output goes
Finished videos are written to `~/Downloads/medialab/<project>/` (`MEDIALAB_OUTPUT_DIR` overrides it; the tests set
it to a temp folder). Nothing needs to be created by hand: `data/jobs/`, `data/input/` and the Downloads folder are
made when first needed.

### 4.10 What a fresh clone lacks
The repository is public, so it leaves out keys, logos, other people's sounds and everything that can be made again:

| Missing | Needed for | Where it comes from |
| :--- | :--- | :--- |
| `studio/node_modules/` | every picture | `cd studio && npm install` (§4.6) |
| `studio/public/sfx/keynote/*.wav`, `studio/public/music/` | the kit's sounds and the styles' music | `uv run python -m src.audio.keynote_sfx --music` (Mixkit) |
| `studio/public/brand/logo_latin.png`, `logo_cyrillic.png` | every video of the clinic's two projects | copy them from the old computer |
| `data/jobs/clinic_card/`, the sound in `studio/public/jobs/clinic_card/` | the clinic's voiced end card | copy them too, or the next clinic film voices the card again (credits) |
| `.env`, the ElevenLabs sign-in | VoiceLab, Pinterest; ElevenLabs | §4.4, §4.5 |
| `CosyVoice/`, `navoiy-tts/`, `pretrained_models/` | the local voices, the Uzbek ASR judge | §4.3 |
| `pretrained_models/realesrgan/` | `upscale-ai` only | the macOS or Ubuntu archive of `realesrgan-ncnn-vulkan` from [Real-ESRGAN's releases](https://github.com/xinntao/Real-ESRGAN/releases): the program and its `models/`; `MEDIALAB_REALESRGAN_BIN` points to another place |
| `templates/**/*.mp4` | watching the style samples | `uv run python -m src.films.templates build` (24 renders) |

---

## 5. Critical macOS Compatibility Patches

The codebase includes built-in mitigations for known Apple Silicon and PyTorch 2.6+ quirks:

### 1. PyTorch 2.6+ `weights_only` Bottleneck
* **Issue:** Default `weights_only=True` performs recursive byte-by-byte AST opcode parsing on the 2.02 GB Navoiy checkpoint, taking over 4 minutes to load on macOS.
* **Solution:** Bypassed in [`src/voice/tts/navoiy_engine.py`](../src/voice/tts/navoiy_engine.py) using memory-mapped zero-copy deserialization:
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
* **Solution:** Dimensions in [`src/media/ai_inpaint.py`](../src/media/ai_inpaint.py) are multiples of 32 px (at least 64) and stay the same for the whole video, ensuring zero JIT recompilations and full GPU throughput on Apple Silicon.
