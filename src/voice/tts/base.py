"""
Model-agnostic TTS contract shared by every engine (local or cloud).

Every engine exposes the same three calls, so pipelines never know which model speaks:

    synthesize(text, speaker_wav, output_path, emotion=, speed=, seed=, prompt_text=) -> Path
    synthesize_with_qc(text, speaker_wav, output_path, *, caption_text=, segment_start=, slot_sec=,
                       emotion=, speed=, seed=, prompt_text=, overwrite=, use_whisper=,
                       previous_text=, next_text=) -> (path, word_timings, transcript, speech_sec)
    generate_all_segments(segments, speaker_wav, out_dir, emotion=, speed=, overwrite=,
                          prompt_text=, qc_check=, use_whisper=) -> [(start, end, wav)]

`speaker_wav` / `prompt_text` / `emotion` / `seed` are used by cloning engines (Navoiy) and
ignored by catalogue-voice engines (ElevenLabs, VoiceLab), which speak with `voice_id` instead.

`CloudTTSEngine` implements the whole Uzbek quality loop once (best-of-N takes judged by the
Uzbek ASR, sentence-breath-aware gap check, even tempo, credit budget, `.qc.json` report):
a new cloud provider only implements `_render()`.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Protocol, Tuple, runtime_checkable

import numpy as np
import soundfile as sf


@runtime_checkable
class TTSBackend(Protocol):
    name: str

    def synthesize(self, text: str, speaker_wav: Any, output_path: Any, **kw: Any) -> Path: ...

    def synthesize_with_qc(self, text: str, speaker_wav: Any, output_path: Any, **kw: Any) -> Tuple[Path, List[Any], str, float]: ...

    def generate_all_segments(self, segments_data: list, speaker_wav: Any, out_dir: Any, **kw: Any) -> List[Tuple[float, float, Path]]: ...


class CreditBudgetExceeded(RuntimeError):
    pass


EVEN_MIN_SEC = 1.2  # a shorter line is a word or two, always slower than a sentence: it keeps its own pace
EVEN_MAX = 1.2  # the most a take is stretched or squeezed; beyond it one hears the machine


def tempo_factor(rate: float, target: Optional[float], speech_sec: float, share: float = 1.0) -> float:
    """How much faster (>1) or slower a chosen take is played so that its pace comes near `target` syllables a second."""
    if not target or rate <= 0 or speech_sec < EVEN_MIN_SEC:
        return 1.0
    return min(EVEN_MAX, max(1.0 / EVEN_MAX, target / rate)) ** share


def _sentence_breaks(text: str) -> int:
    """Inner sentence ends / colons: places where a 0.45-0.9 s breath is natural narration."""
    inner = re.sub(r"[.!?…:]+\s*$", "", (text or "").strip())
    return len(re.findall(r"[.!?…:](?=\s)", inner))


def _unlicensed_gaps(gaps: List[Tuple[float, float]], text: str, max_breath: float = 0.9) -> List[Tuple[float, float]]:
    """Cloud voices breathe 0.45-0.65 s between sentences; only extra or over-long silences are defects."""
    allowed = _sentence_breaks(text)
    long_ones = [g for g in gaps if g[1] > max_breath]
    normal = sorted((g for g in gaps if g[1] <= max_breath), key=lambda g: -g[1])
    return sorted(long_ones + normal[allowed:], key=lambda g: g[0])


_CYRILLIC = re.compile(r"[\u0400-\u04FF]")


def voice_text(text: Optional[str]) -> Optional[str]:
    """The words as a voice model gets them: always Latin. A model reads Uzbek Cyrillic wrong (owner, 2026-12-27), so Cyrillic is
    turned here, in the one place every caller passes through; Latin goes on untouched."""
    if not text or not _CYRILLIC.search(text):
        return text
    from src.voice.uzbek_normalizer import cyrillic_to_latin

    return cyrillic_to_latin(text.replace("ХОЛЕП", "HoLEP").replace("МИЛЕП", "MiLEP"))


def take_matches(report_path: Path, text: str, engine: str, voice_id: Optional[str] = None) -> bool:
    """True when an existing `.qc.json` was made from this exact text by this engine (and voice).

    Reports written before engines were pluggable carry no `engine` field: they are Navoiy takes.
    """
    try:
        d = json.loads(Path(report_path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    if d.get("text") != text:
        return False
    if d.get("engine", "navoiy") != engine:
        return False
    if voice_id and d.get("voice_id") and d.get("voice_id") != voice_id:
        return False
    return True


class CloudTTSEngine:
    """Shared QC loop for catalogue-voice TTS services. Subclasses implement `_render`."""

    name = "cloud"
    kind = "cloud"
    SEEDS = [1986, 2024, 42, 777, 314]
    supports_context = False  # previous/next sentence conditioning

    def __init__(
        self,
        voice_id: str,
        model_id: str,
        language_code: str = "uz",
        max_takes: int = 3,
        char_budget: Optional[int] = None,
        sample_rate: int = 44100,
        credits_per_char: float = 1.0,
    ):
        self.voice_id = voice_id
        self.model_id = model_id
        self.language_code = language_code
        self.max_takes = max(1, int(max_takes))
        self.char_budget = char_budget
        self.credits_per_char = float(credits_per_char)
        self.chars_used = 0
        self.sample_rate = sample_rate
        # Credits still needed for first takes of later segments; retries may not dip into it.
        self.reserve = 0

    # -- provider hook ---------------------------------------------------------
    def _render(self, text: str, output_path: Path, *, attempt: int, seed: Optional[int],
                previous_text: Optional[str], next_text: Optional[str], speed: Optional[float]) -> None:
        """Write a mono WAV of `text` to `output_path` (raise on failure)."""
        raise NotImplementedError

    # -- raw synthesis (common signature) -----------------------------------------
    def _cost(self, text: str) -> int:
        return int(np.ceil(len(text) * self.credits_per_char))

    def synthesize(self, text: str, speaker_wav: Any = None, output_path: Any = None, emotion: str = "calm",
                   speed: float = 1.0, seed: Optional[int] = None, prompt_text: Optional[str] = None,
                   previous_text: Optional[str] = None, next_text: Optional[str] = None, attempt: int = 0,
                   **_ignored: Any) -> Path:
        if output_path is None:
            raise ValueError("output_path is required")
        text, previous_text, next_text = voice_text(text), voice_text(previous_text), voice_text(next_text)
        cost = self._cost(text)
        if self.char_budget is not None and self.chars_used + cost > self.char_budget:
            raise CreditBudgetExceeded(f"{self.name}: credit budget {self.char_budget} would be exceeded")
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        self._render(text, out, attempt=attempt, seed=seed, previous_text=previous_text, next_text=next_text,
                     speed=None if not speed or abs(float(speed) - 1.0) < 1e-3 else float(speed))
        self.chars_used += cost
        return out

    # -- QC'd synthesis ------------------------------------------------------------
    def synthesize_with_qc(
        self,
        text: str,
        speaker_wav: Any = None,
        output_path: Any = None,
        *,
        caption_text: Optional[str] = None,
        segment_start: float = 0.0,
        slot_sec: Optional[float] = None,
        emotion: str = "calm",
        speed: float = 1.0,
        seed: Optional[int] = None,
        prompt_text: Optional[str] = None,
        overwrite: bool = False,
        use_whisper: bool = False,
        target_rate: Optional[float] = None,
        rate_tolerance: float = 0.04,
        previous_text: Optional[str] = None,
        next_text: Optional[str] = None,
        target_cer: float = 0.05,
        **_ignored: Any,
    ) -> Tuple[Path, List[Any], str, float]:
        from src.audio.audio_mixer import AudioMixer
        from src.voice.uzbek_asr import UzbekASR, articulation_rate, find_unnatural_pauses

        if output_path is None:
            raise ValueError("output_path is required")
        caption_text, text = caption_text or text, voice_text(text)  # the captions keep the script they were written in
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        report = out.with_suffix(".qc.json")
        if not overwrite and out.exists() and take_matches(report, text, self.name, self.voice_id):
            dur = float(sf.info(str(out)).duration)
            return out, self._words(out, caption_text or text, segment_start, dur, use_whisper), "", dur
        try:
            from src.voice.tts_lexicon import warn_hard_words

            warn_hard_words(text, f"{out.name}: ")
        except Exception:
            pass

        asr = UzbekASR()
        if target_rate is None and os.environ.get("MEDIALAB_TARGET_SYL_RATE"):
            target_rate = float(os.environ["MEDIALAB_TARGET_SYL_RATE"])

        def score(path: Path, take_seed: Optional[int], factor: float = 1.0) -> Dict[str, Any]:
            data, sr = sf.read(str(path))
            if data.ndim > 1:
                data = data.mean(axis=1)
            trimmed = AudioMixer.trim_silence(data, sr)
            dur = len(trimmed) / float(sr)
            gaps = _unlicensed_gaps(AudioMixer.find_internal_gaps(trimmed, sr, min_gap_sec=0.45), text)
            odd = find_unnatural_pauses(trimmed, sr, text)
            sc = asr.score(trimmed, text, sr=sr)
            overflow = max(0.0, dur - float(slot_sec)) if slot_sec else 0.0
            penalty = (sc.cer * 100.0 + 4.0 * len(sc.missing_words) + 25.0 * len(gaps)
                       + 8.0 * sum(p.dur_sec / 0.3 for p in odd) + 30.0 * overflow)
            return {
                "path": path, "seed": take_seed, "tempo_factor": round(factor, 4), "penalty": round(penalty, 2),
                "cer": sc.cer, "missing_words": sc.missing_words, "uz_transcript": sc.transcript,
                "internal_gaps": [list(map(float, g)) for g in gaps] if gaps else [],
                "unnatural_pauses": [[p.at_sec, p.dur_sec] for p in odd], "foreign_leak": None,
                "speech_dur": round(dur, 3), "overflow_sec": round(overflow, 3),
                "syl_rate": round(articulation_rate(trimmed, sr, text), 3),
                "clean": (not gaps and not odd and overflow <= 0.10 and sc.cer <= target_cer and not sc.missing_words),
            }

        tag = f"[{self.name}]"
        takes: List[Dict[str, Any]] = []
        for i, take_seed in enumerate(self.SEEDS[: self.max_takes]):
            cand = out.with_name(out.stem + f".take{i}.wav")
            if i > 0 and self.char_budget is not None and self.chars_used + self._cost(text) + self.reserve > self.char_budget:
                print(f"{tag} credit reserve kept for later segments: no retry for {out.name}")
                break
            try:
                self.synthesize(text, None, cand, speed=speed, seed=take_seed, previous_text=previous_text,
                                next_text=next_text, attempt=i)
            except CreditBudgetExceeded:
                if takes:
                    print(f"{tag} credit budget reached: keeping best of {len(takes)} take(s) for {out.name}")
                    break
                raise
            take = score(cand, take_seed)
            takes.append(take)
            print(f"{tag} QC take {i} ({out.name}): penalty={take['penalty']} cer={take['cer']} "
                  f"missing={take['missing_words']} odd_pauses={len(take['unnatural_pauses'])}"
                  + (" -> CLEAN" if take["clean"] else ""))
            if take["clean"]:
                break
        best = min(takes, key=lambda t: t["penalty"])

        rate = best["syl_rate"]
        if abs(1.0 / tempo_factor(rate, target_rate, best["speech_dur"]) - 1.0) > rate_tolerance:
            for step, frac in enumerate((1.0, 0.5)):
                factor = tempo_factor(rate, target_rate, best["speech_dur"], frac)
                cand = out.with_name(out.stem + f".tempo{step}.wav")
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(best["path"]), "-af", f"atempo={factor:.4f}",
                                str(cand)], check=True)
                tk = score(cand, best["seed"], factor)
                takes.append(tk)
                ok = tk["penalty"] <= best["penalty"] + 1.0 and abs(tk["syl_rate"] / target_rate - 1) < abs(rate / target_rate - 1)
                print(f"{tag} Tempo {out.name} (step {frac:g}): {rate:.2f} -> {tk['syl_rate']:.2f} syl/s, "
                      f"penalty {best['penalty']} -> {tk['penalty']} -> {'KEPT' if ok else 'rejected'}")
                if ok:
                    best = tk
                    break

        data, sr = sf.read(str(best["path"]))
        if data.ndim > 1:
            data = data.mean(axis=1)
        trimmed = AudioMixer.trim_silence(data, sr).astype(np.float32)
        sf.write(str(out), trimmed, sr)
        if not best["clean"]:
            print(f"{tag} QC: no fully clean take for {out.name}; kept best (penalty={best['penalty']})")
        report.write_text(json.dumps({
            "engine": self.name, "model": self.model_id, "voice_id": self.voice_id, "text": text,
            "chosen_seed": best["seed"], "chosen_penalty": best["penalty"], "syl_rate": best["syl_rate"],
            "takes": [{k: (str(v) if k == "path" else v) for k, v in t.items()} for t in takes],
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        for t in takes:
            Path(t["path"]).unlink(missing_ok=True)
        dur = len(trimmed) / float(sr)
        return out, self._words(out, caption_text or text, segment_start, dur, use_whisper), best["uz_transcript"], dur

    @staticmethod
    def _words(path: Path, caption: str, start: float, dur: float, use_whisper: bool) -> List[Any]:
        """Word timings for captions (Whisper-aligned when asked, else proportional)."""
        try:
            from src.voice.word_aligner import WordAligner

            words, _ = WordAligner.align_segment(path, canonical_text=caption, segment_start=round(start, 3),
                                                 segment_end=round(start + dur, 3), use_whisper=use_whisper)
            return words
        except Exception:
            return []

    def generate_all_segments(self, segments_data: list, speaker_wav: Any = None, out_dir: Any = None,
                              emotion: str = "calm", speed: float = 1.0, overwrite: bool = False,
                              prompt_text: Optional[str] = None, qc_check: bool = True, use_whisper: bool = False,
                              file_prefix: Optional[str] = None, **_ignored: Any) -> List[Tuple[float, float, Path]]:
        """Voice manifest segments with neighbour-sentence context and a credit reserve."""
        target = Path(out_dir)
        target.mkdir(parents=True, exist_ok=True)
        prefix = file_prefix or f"{self.name}_seg"
        written = [str(s.get("text", "")).strip() for s in segments_data]
        texts = [voice_text(t) for t in written]
        outs = [target / f"{prefix}_{i}.wav" for i in range(len(segments_data))]
        results = []
        for i, seg in enumerate(segments_data):
            if not texts[i]:
                continue
            self.reserve = sum(self._cost(texts[j]) for j in range(i + 1, len(texts))
                               if texts[j] and not (not overwrite and take_matches(outs[j].with_suffix(".qc.json"), texts[j], self.name, self.voice_id)))
            slot = (float(seg["end"]) - float(seg["start"])) if seg.get("end") is not None else None
            self.synthesize_with_qc(texts[i], None, outs[i], caption_text=written[i], slot_sec=slot, overwrite=overwrite,
                                    segment_start=float(seg.get("start", 0.0)), speed=float(seg.get("speed", speed)),
                                    previous_text=texts[i - 1] if i > 0 else None,
                                    next_text=texts[i + 1] if i + 1 < len(texts) else None)
            results.append((seg["start"], seg["end"], outs[i]))
        return results

    def close(self) -> None:
        pass
