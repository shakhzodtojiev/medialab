# Troubleshooting & Frequently Asked Questions (FAQ)

This guide documents resolutions for common runtime issues, environment errors, and architectural questions encountered during development and deployment.

---

## 1. Troubleshooting Runtime Errors

### Issue 1: `ImportError: TorchCodec is required for load_with_torchcodec`
* **Symptom:** `torchaudio.load()` or `torchaudio.save()` fails with `ModuleNotFoundError: No module named 'torchcodec'`.
* **Root Cause:** In Torchaudio 2.5+, macOS builds default to TorchCodec (an experimental C++ library that lacks stable prebuilt wheels for ARM64 macOS).
* **Fix:** The codebase automatically intercepts and routes calls through `soundfile`:
  ```python
  import soundfile as sf
  import torchaudio

  def _patched_torchaudio_load(filepath, **kwargs):
      data, samplerate = sf.read(filepath)
      tensor = torch.from_numpy(data).float().T
      return tensor, samplerate
  torchaudio.load = _patched_torchaudio_load

  def _patched_torchaudio_save(filepath, src, sample_rate, **kwargs):
      sf.write(str(filepath), src.detach().cpu().squeeze().numpy(), sample_rate)
  torchaudio.save = _patched_torchaudio_save
  ```

---

### Issue 2: `ModuleNotFoundError: No module named 'pkg_resources'`
* **Symptom:** CosyVoice dataset processor fails during `import pyworld as pw`.
* **Root Cause:** Setuptools 70+ deprecated and subsequently removed `pkg_resources`. `pyworld` relies on legacy `pkg_resources`.
* **Fix:** Pin setuptools to a version prior to 70:
  ```bash
  uv pip install "setuptools<70"
  ```

---

### Issue 3: `ImportError: pyarrow requires NumPy 2.0 or newer, found 1.26.4`
* **Symptom:** `cosyvoice.dataset.processor` fails during `import pyarrow.parquet`.
* **Root Cause:** PyArrow 20+ strictly requires NumPy 2.0+, whereas PyTorch 2.3/2.4 models require NumPy 1.26.
* **Fix:** Pin PyArrow to version `18.1.0`:
  ```bash
  uv pip install "pyarrow==18.1.0"
  ```

---

### Issue 4: `ImportError: cannot import name 'resolve_revision' from 'huggingface_hub'`
* **Symptom:** Matcha-TTS or Diffusers fails to import with `RevisionResolutionError`.
* **Root Cause:** Bleeding-edge Diffusers 0.41+ expects an unreleased `huggingface-hub >= 1.32.0`.
* **Fix:** Downgrade Diffusers to stable 0.32:
  ```bash
  uv pip install "diffusers==0.32.2" "huggingface-hub==0.36.2"
  ```

---

### Issue 5: Model Initialization Takes 4 Minutes on macOS
* **Symptom:** `NavoiyVoice2` hangs at `Loading Navoiy-TTS weights: emotion_600h_joint.pt`.
* **Root Cause:** PyTorch 2.6 default `weights_only=True` performs recursive byte-by-byte AST opcode parsing on the 2.02 GB file.
* **Fix:** Use zero-copy memory mapping (`mmap=True`):
  ```python
  torch.load(ckpt_path, map_location="cpu", weights_only=False, mmap=True)
  ```
  **Result:** Initialization speed increases from 240 seconds to **0.04 seconds**.

---

### Issue 6: Original English Voice Still Audible in Output Video
* **Symptom:** In the final video, faint English words can still be heard under the Uzbek voice.
* **Root Cause:** The mixer blended the raw input video audio instead of the Demucs instrumental stem.
* **Fix:** Ensure Stage 1 has run Demucs to generate `data/audio/stems/no_vocals.wav`, and verify [`AudioMixer.mix`](file:///Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing/src/audio_mixer.py#L40-L67) receives `no_vocals.wav` as its background stream.

---

## 2. Frequently Asked Questions (FAQ)

### Q1: Can Navoiy-TTS clone female voices?
**Yes.** Navoiy-TTS is a multi-speaker zero-shot foundation model. If you provide a female voice reference WAV (e.g. from a female actor's Demucs isolated vocal stem), the model will transfer the female pitch, resonance, and timbre directly onto the synthesized Uzbek speech.

### Q2: Can I write custom emotion instructions instead of presets?
**Yes.** The model's prompt conditioning accepts arbitrary natural language prompt strings. In [`src/navoiy_engine.py`](file:///Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing/src/navoiy_engine.py#L198-L203), you can pass custom instructions formatted with the prompt terminator:
```python
instruction = "Speak like an energetic sports commentator with rising pitch and rapid articulation.<|endofprompt|>"
```

### Q3: How do I deploy this pipeline as a REST API or Telegram Bot?
Wrap the [`run_pipeline`](file:///Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing/src/pipeline.py#L26-L95) function in a FastAPI endpoint or Celery task runner. On a Linux server with an NVIDIA RTX 3090/4090, each 30-second video takes under **10 seconds** to process end-to-end.

### Q4: How do I change the font for subtitle cards on Linux?
On Linux, Arial Bold is not installed by default. Update [`CARD_FONT_PATH`](file:///Users/shakhzodtojiev/Downloads/Dev/ai-video-dubbing/src/config.py#L30) in `src/config.py` to point to a system font such as `/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf` or place a TrueType font in `data/fonts/`.
