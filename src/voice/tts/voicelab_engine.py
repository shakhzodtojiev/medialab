#!/usr/bin/env python3
"""
VoiceLab.uz cloud TTS (models `lison` / `lison-v2`, Uzbek-first voices).

* API key: `VOICELAB_API_KEY` from the environment or the project `.env` (never committed).
* POST https://api.voicelab.uz/v1/tts -> 200 WAV (24 kHz mono PCM16), or 202 -> poll status_url.
* Quality loop (best-of-N, Uzbek-ASR judge, even tempo, credit reserve) from `CloudTTSEngine`.
* lison-v2 costs 1.5 credits per character, lison 1.0.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from typing import Any, Dict, Optional

from src.voice.tts.base import CloudTTSEngine

API = "https://api.voicelab.uz"
DEFAULT_VOICE = "voice_8bae02c6-d078-4757-9d62-0fce6da23cf7"  # "Amir — Warm storyteller"
DEFAULT_MODEL = "lison-v2"
CREDITS_PER_CHAR = {"lison": 1.0, "lison-v1": 1.0, "lison-v2": 1.5}


def _api_key() -> str:
    from src.core.model_settings import load_dotenv

    load_dotenv()
    key = os.environ.get("VOICELAB_API_KEY", "")
    if not key:
        raise RuntimeError("VOICELAB_API_KEY is not set (put it in .env or the environment)")
    return key


def _request(method: str, url: str, body: Optional[Dict[str, Any]] = None, timeout: float = 215,
             extra_headers: Optional[Dict[str, str]] = None, auth: bool = True):
    headers = {"Accept": "*/*"}
    if auth:
        headers["Authorization"] = f"Bearer {_api_key()}"
    if extra_headers:
        headers.update(extra_headers)
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.headers.get("Content-Type", ""), r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type", ""), e.read()


class VoiceLabTTSEngine(CloudTTSEngine):
    name = "voicelab"

    def __init__(self, voice_id: str = DEFAULT_VOICE, model_id: str = DEFAULT_MODEL, language_code: str = "uz",
                 max_takes: int = 3, char_budget: Optional[int] = None, sample_rate: int = 24000, **_ignored):
        super().__init__(voice_id=voice_id, model_id=model_id, language_code=language_code, max_takes=max_takes,
                         char_budget=char_budget, sample_rate=sample_rate,
                         credits_per_char=CREDITS_PER_CHAR.get(model_id, 1.0))

    def _render(self, text: str, output_path: Path, *, attempt: int, seed: Optional[int],
                previous_text: Optional[str], next_text: Optional[str], speed: Optional[float]) -> None:
        body: Dict[str, Any] = {"text": text, "language": self.language_code, "voice_id": self.voice_id,
                                "model_id": self.model_id}
        if speed:
            body["speed"] = max(0.5, min(2.0, float(speed)))
        if attempt > 0:
            body["use_cache"] = False  # a retry must be a fresh take, not the cached one
        status, ctype, payload = _request("POST", f"{API}/v1/tts", body, extra_headers={"Idempotency-Key": str(uuid.uuid4())})
        if status == 202:
            job = json.loads(payload)
            url = job.get("status_url") or f"{API}/v1/tts/generations/{job['id']}"
            url = url if url.startswith("http") else API + url
            for _ in range(120):
                time.sleep(2)
                _, _, st = _request("GET", url)
                info = json.loads(st)
                if info.get("status") == "completed":
                    status, ctype, payload = _request("GET", info["audio_url"], auth=False)
                    break
                if info.get("status") in ("failed", "cancelled"):
                    raise RuntimeError(f"VoiceLab job {info.get('status')}: {str(info)[:300]}")
            else:
                raise RuntimeError("VoiceLab job timed out")
        if status != 200 or not ctype.startswith("audio"):
            raise RuntimeError(f"VoiceLab TTS failed: HTTP {status} {payload[:300]!r}")
        output_path.write_bytes(payload)

    @staticmethod
    def list_voices(language: str = "uz") -> list:
        status, _, payload = _request("GET", f"{API}/v1/voices?language={language}&page_size=100")
        if status != 200:
            raise RuntimeError(f"VoiceLab voices failed: HTTP {status}")
        return json.loads(payload).get("data", [])
