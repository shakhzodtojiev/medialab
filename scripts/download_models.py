import os
import sys
from pathlib import Path
from huggingface_hub import hf_hub_download

ROOT_DIR = Path(__file__).resolve().parent.parent
BASE_DIR = str(ROOT_DIR / "pretrained_models" / "CosyVoice2-0.5B")
NAVOIY_DIR = str(ROOT_DIR / "pretrained_models" / "navoiy-tts")

os.makedirs(BASE_DIR, exist_ok=True)
os.makedirs(NAVOIY_DIR, exist_ok=True)

BASE_FILES = [
    "config.json",
    "configuration.json",
    "cosyvoice2.yaml",
    "campplus.onnx",
    "speech_tokenizer_v2.onnx",
    "flow.pt",
    "hift.pt",
    "CosyVoice-BlankEN/config.json",
    "CosyVoice-BlankEN/generation_config.json",
    "CosyVoice-BlankEN/merges.txt",
    "CosyVoice-BlankEN/model.safetensors",
    "CosyVoice-BlankEN/tokenizer_config.json",
    "CosyVoice-BlankEN/vocab.json"
]

print("=== 1. Downloading CosyVoice2-0.5B base components ===")
for f in BASE_FILES:
    dest_path = os.path.join(BASE_DIR, f)
    if os.path.exists(dest_path) and os.path.getsize(dest_path) > 0:
        print(f"Already exists: {f} ({os.path.getsize(dest_path)} bytes)")
        continue
    print(f"Downloading {f}...")
    hf_hub_download(
        repo_id="FunAudioLLM/CosyVoice2-0.5B",
        filename=f,
        local_dir=BASE_DIR
    )
    print(f"Done: {f}")

print("\n=== 2. Downloading navoiy-tts weights (emotion_600h_joint.pt) ===")
navoiy_pt = os.path.join(NAVOIY_DIR, "emotion_600h_joint.pt")
if os.path.exists(navoiy_pt) and os.path.getsize(navoiy_pt) > 1000000:
    print(f"Already exists: emotion_600h_joint.pt ({os.path.getsize(navoiy_pt)} bytes)")
else:
    print("Downloading emotion_600h_joint.pt (~2 GB)...")
    hf_hub_download(
        repo_id="aisha-org/navoiy-tts",
        filename="emotion_600h_joint.pt",
        local_dir=NAVOIY_DIR
    )
    print("Done: emotion_600h_joint.pt")

print("\nAll downloads complete!")
