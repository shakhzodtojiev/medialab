import sys
from pathlib import Path
import time

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.tts import NavoiyTTSEngine

print("=== Testing Navoiy-TTS Voice Cloning ===")
engine = NavoiyTTSEngine()

ref_wav = ROOT_DIR / "data" / "voices" / "najot_nur" / "reference.wav"
if not ref_wav.exists():
    ref_wav = ROOT_DIR / "data" / "audio" / "stems" / "ref_speaker.wav"
out_wav = ROOT_DIR / "data" / "audio" / "navoiy_test.wav"

test_text = "Jimlik orzularni asraydi."
print(f"Text: '{test_text}'")
print(f"Reference Audio: {ref_wav}")

t0 = time.time()
engine.synthesize(
    text=test_text,
    speaker_wav=ref_wav,
    output_path=out_wav,
    emotion="calm",
    speed=1.0
)
t1 = time.time()

print(f"Generation completed in {t1 - t0:.2f}s!")
print(f"Output saved to: {out_wav}")
