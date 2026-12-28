"""A dubbed video belongs to a project like any other: its title names the folder, the file and the cover."""
import argparse
import subprocess
from pathlib import Path
from unittest.mock import MagicMock

import numpy as np
import pytest
import soundfile as sf
from PIL import Image

from src.cli.commands.dubbing import cmd_cover
from src.core.config import OUTPUT_DIR
from src.core.manifest import JobManifest, SpeechSegment, SubtitleCard
from src.dubbing import pipeline
from src.remotion import covers

TITLE = "Algoritm so'zi qayerdan kelgan?"


def clip(path: Path, size: str = "320x180") -> Path:
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"testsrc=s={size}:r=25:d=1", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                    "-t", "1", "-c:v", "libx264", "-c:a", "aac", str(path)], check=True, capture_output=True)
    return path


def job(tmp_path: Path, size: str = "320x180", **fields) -> Path:
    d = {"name": "clip", "input_video": str(clip(tmp_path / "clip.mp4", size)), "project": "tizimmuhandisi", "title": TITLE,
         "speech_segments": [SpeechSegment(start=0.1, end=0.9, text="Salom, dunyo.")], **fields}
    return JobManifest(**d).save(tmp_path / "manifest.json")


@pytest.fixture
def fakes(monkeypatch):
    """No models, no Remotion: the voice, the stems and the pictures are stand-ins; ffmpeg and the paths are real."""
    seen = {}

    def separate(_src, folder):
        out = [Path(folder) / n for n in ("no_vocals.wav", "vocals.wav")]
        for f in out:
            sf.write(str(f), np.zeros((24000, 2), dtype=np.float32), 24000)
        seen["separated"] = True
        return tuple(out)

    def takes(segments, _ref, folder, **kw):
        f = Path(folder) / "navoiy_seg_0.wav"
        sf.write(str(f), np.zeros(12000, dtype=np.float32), 24000)
        seen["segments"], seen["voice"] = segments, kw
        return [(0.1, 0.9, f)]

    def cover(_background, out, platform="youtube", lines=(), sizes=None, **_kw):
        seen["cover"] = {"platform": platform, "lines": tuple(lines), "sizes": sizes}
        Image.new("RGB", (320, 180), (200, 90, 10)).save(out)
        return Path(out)

    def cards(items, folder, layout=None):
        seen["cards"] = [c.lines for c in items]
        Path(folder).mkdir(parents=True, exist_ok=True)
        for name in ["blank_card", *(f"card_{i}" for i, _ in enumerate(items))]:
            Image.new("RGBA", (40, 20), (0, 0, 0, 255)).save(Path(folder) / f"{name}.png")
        return []

    engine = MagicMock()
    engine.name = "navoiy"
    engine.generate_all_segments.side_effect = takes
    monkeypatch.setattr(pipeline.VocalSeparator, "separate", staticmethod(separate))
    monkeypatch.setattr(pipeline.VocalSeparator, "extract_reference_clip", staticmethod(lambda *a, **k: None))
    monkeypatch.setattr(pipeline, "create_tts_engine", lambda *a, **k: engine)
    monkeypatch.setattr(pipeline.covers, "render_cover", cover)
    monkeypatch.setattr(pipeline, "render_cards", cards)
    return seen


def test_manifest_keeps_the_project_and_the_title(tmp_path):
    f = JobManifest(name="clip", input_video="data/input/clip.mp4", project="shakhzodtojiev", title="Sun'iy intellekt").save(tmp_path / "m.json")
    back = JobManifest.load(f)
    assert (back.project, back.title) == ("shakhzodtojiev", "Sun'iy intellekt")


def test_manifest_without_a_video_is_refused(tmp_path):
    f = tmp_path / "m.json"
    f.write_text('{"name": "clip"}', encoding="utf-8")
    with pytest.raises(ValueError, match="input_video"):
        JobManifest.load(f)


def test_a_wide_video_is_a_film_and_a_vertical_one_a_short(tmp_path):
    m = JobManifest(name="clip", input_video="clip.mp4", project="tizimmuhandisi", title=TITLE)
    project = OUTPUT_DIR / "tizimmuhandisi"
    assert pipeline.output_file(m, vertical=False) == project / TITLE / f"{TITLE}.mp4"
    assert pipeline.output_file(m, vertical=True) == project / "shorts" / TITLE / f"{TITLE}.mp4"


@pytest.mark.parametrize("fields, says", [
    ({"project": ""}, "tizimmuhandisi"),
    ({"project": "boshqa"}, "tizimmuhandisi"),
    ({"title": ""}, "needs a title"),
    ({"title": "Algoritm | Al-Xorazmiy merosi"}, "topic alone"),
    ({"project": "prostataadenomasi"}, "script"),
    ({"thumbnail": {"text1": "АЛГОРИТМ"}}, "script"),
])
def test_a_job_that_breaks_a_project_rule_stops_before_any_work(tmp_path, fakes, fields, says):
    with pytest.raises(SystemExit, match=says):
        pipeline.run_pipeline(manifest_path=job(tmp_path, **fields), job_dir=tmp_path / "job")
    assert not fakes


def test_the_video_and_its_cover_are_named_by_the_title(tmp_path, fakes):
    out = pipeline.run_pipeline(manifest_path=job(tmp_path), job_dir=tmp_path / "job")
    folder = OUTPUT_DIR / "tizimmuhandisi" / TITLE
    assert out == folder / f"{TITLE}.mp4"
    assert sorted(f.name for f in folder.iterdir()) == [f"{TITLE}.jpg", f"{TITLE}.mp4", f"{TITLE}.srt"]
    assert "Salom, dunyo." in (folder / f"{TITLE}.srt").read_text(encoding="utf-8"), "a long video brings its subtitles as a file"
    assert fakes["cover"]["platform"] == "youtube"
    assert " ".join(fakes["cover"]["lines"]) == TITLE.upper()


def test_the_takes_are_checked_and_the_aligner_released(tmp_path, fakes, monkeypatch):
    released = []
    monkeypatch.setattr(pipeline.WordAligner, "unload", staticmethod(lambda: released.append(True)))
    pipeline.run_pipeline(manifest_path=job(tmp_path), job_dir=tmp_path / "job")
    assert fakes["voice"]["qc_check"] and fakes["voice"]["use_whisper"]
    assert released == [True]


def test_the_command_line_names_the_project_and_title_too(tmp_path, fakes):
    out = pipeline.run_pipeline(manifest_path=job(tmp_path, "180x320", project="", title=""), job_dir=tmp_path / "job",
                                project="shakhzodtojiev", title="Jimlik kuchi")
    assert out == OUTPUT_DIR / "shakhzodtojiev" / "shorts" / "Jimlik kuchi" / "Jimlik kuchi.mp4" and not out.with_suffix(".srt").exists()
    assert fakes["cover"]["platform"] == "reels"


def test_an_output_path_needs_no_project(tmp_path, fakes):
    out = pipeline.run_pipeline(manifest_path=job(tmp_path, project="", title=""), job_dir=tmp_path / "job", output_path=tmp_path / "x.mp4")
    assert out == tmp_path / "x.mp4" and (tmp_path / "x.jpg").exists()


def test_a_cyrillic_project_reads_cyrillic(tmp_path, fakes):
    """The voice text stays Latin; the plates and the cover's own words follow the project."""
    f = job(tmp_path, project="prostataadenomasi", title="Простата аденомаси")
    pipeline.run_pipeline(manifest_path=f, job_dir=tmp_path / "job", burn_subtitles=True)
    assert fakes["cards"] == [["Салом, дунё."]]
    assert fakes["cover"]["lines"][:2] == ("ПРОСТАТА", "АДЕНОМАСИ")
    assert not any("A" <= c <= "Z" for c in "".join(fakes["cover"]["lines"]))
    assert fakes["segments"][0]["text"] == "Salom, dunyo."


def test_a_job_without_translations_is_refused(tmp_path, fakes):
    for segments in ([], [SpeechSegment(start=0.1, end=0.9, text="", source_text="Hello world")]):
        with pytest.raises(ValueError, match="text"):
            pipeline.run_pipeline(manifest_path=job(tmp_path, speech_segments=segments), job_dir=tmp_path / "job")
    assert not fakes


def test_the_watermark_box_comes_from_the_job(tmp_path, fakes, monkeypatch):
    boxes = []

    class Remover:
        def __init__(self, bbox, mask_path=None):
            boxes.append((bbox, mask_path))

        def inpaint_video(self, src, _dst, **_kw):
            return Path(src)

    monkeypatch.setattr(pipeline, "AIWatermarkRemover", Remover)
    with pytest.raises(ValueError, match="watermark_bbox"):
        pipeline.run_pipeline(manifest_path=job(tmp_path, clean_watermark=True), job_dir=tmp_path / "job")
    assert not fakes
    pipeline.run_pipeline(manifest_path=job(tmp_path, clean_watermark=True, watermark_bbox=[10, 20, 210, 90]), job_dir=tmp_path / "job")
    assert boxes == [([10, 20, 210, 90], None)]


def cover_args(target, **kw):
    return argparse.Namespace(**{"target": str(target), "platform": "youtube", "timestamp": None, "candidates": False, "title": None,
                                 "text1": None, "text2": None, "text3": None, "output": None, **kw})


def test_the_cover_of_a_finished_video_replaces_the_one_beside_it_and_inside_it(tmp_path, fakes):
    video = clip(tmp_path / "Jimlik kuchi.mp4")
    cmd_cover(cover_args(video))
    assert (tmp_path / "Jimlik kuchi.jpg").exists()
    assert fakes["cover"]["lines"][:2] == ("JIMLIK", "KUCHI")
    pictures = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream_disposition=attached_pic",
                               "-of", "csv=p=0", str(video)], capture_output=True, text=True).stdout.split()
    assert pictures == ["0", "1"]


def test_the_cover_of_a_picture_needs_a_place(tmp_path, fakes):
    Image.new("RGB", (320, 180)).save(tmp_path / "frame.jpg")
    with pytest.raises(SystemExit, match="--output"):
        cmd_cover(cover_args(tmp_path / "frame.jpg"))
    cmd_cover(cover_args(tmp_path / "frame.jpg", output=str(tmp_path / "cover.jpg"), title="Jimlik kuchi"))
    assert (tmp_path / "cover.jpg").exists()


def test_headline_fillers_follow_the_titles_script():
    assert covers.derive_headline_lines("Jimlik") == ("JIMLIK", "O'ZBEK TILIDA", "TO'LIQ TAHLIL")
    assert covers.derive_headline_lines("Простата аденомаси") == ("ПРОСТАТА", "АДЕНОМАСИ", "ЎЗБЕК ТИЛИДА")


def test_burned_cards_are_kept_from_the_manifest(tmp_path, fakes):
    f = job(tmp_path, subtitle_cards=[SubtitleCard(start=0.0, end=1.0, lines=["Salom,", "dunyo."])])
    pipeline.run_pipeline(manifest_path=f, job_dir=tmp_path / "job", burn_subtitles=True)
    assert fakes["cards"] == [["Salom,", "dunyo."]]


def test_a_dub_keeps_the_originals_full_title(tmp_path, fakes):
    """The owner, 2026-12-28: the original's title, translated in full, not the topic alone."""
    title = "Muallim oddiy savollarga besh xil murakkablikda qanday javob berishini ko‘rsatadi"
    m = JobManifest.load(job(tmp_path, title=title))
    assert pipeline.output_file(m, vertical=False).name == f"{title}.mp4"
    m.title = "Juda uzun nom " * 8
    with pytest.raises(SystemExit, match="at most 100"):
        pipeline.job_project(m)


def test_the_words_of_the_originals_cover_keep_the_projects_script(tmp_path):
    words = [{"text": "АЛГОРИТМ", "at": [836, 102]}]
    m = JobManifest.load(job(tmp_path, thumbnail={"base_image": "cover.jpg", "words": words}))
    with pytest.raises(SystemExit, match="script"):
        pipeline.job_project(m)
    words[0]["text"] = "ALGORITM"
    m = JobManifest.load(job(tmp_path, thumbnail={"base_image": "cover.jpg", "words": words}))
    pipeline.job_project(m)
    assert pipeline.cover_plan(m, tmp_path / "clip.mp4")[3] == {"words": words, "pictures": []}


def test_the_original_speech_stays_quietly_under_a_voice_over(tmp_path):
    music, speech = tmp_path / "no_vocals.wav", tmp_path / "vocals.wav"
    sf.write(str(music), np.full((4800, 2), 0.1, dtype=np.float32), 48000, subtype="FLOAT")
    sf.write(str(speech), np.full((4800, 2), 0.2, dtype=np.float32), 48000, subtype="FLOAT")
    assert pipeline.background_bed(music, speech, 0.0, tmp_path / "bed.wav") == music
    bed, _ = sf.read(str(pipeline.background_bed(music, speech, 0.5, tmp_path / "bed.wav")))
    assert bed.mean() == pytest.approx(0.2, abs=1e-3)


def test_subtitles_write_a_name_as_it_is_spelled():
    names = {"Gugl": "Google", "Jipiti": "GPT", "Chat Jipiti": "ChatGPT"}
    assert pipeline.written("Guglda yoki Chat Jipitiga, Jipitidagi", names) == "Googleda yoki ChatGPTga, GPTdagi"


def test_uzbek_labels_cover_the_originals_at_their_frames(tmp_path, fakes, monkeypatch):
    """The label's clip lies over frames 5 to 9 and nowhere else; the upload's text comes with the video."""
    def render(_composition, output, props=None, scale=1.0, extra=()):
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=red:s=320x180:r=25:d=0.08", "-c:v", "prores_ks", "-profile:v", "4444",
                        "-pix_fmt", "yuva444p10le", str(output)], check=True, capture_output=True)
        return Path(output)

    monkeypatch.setattr("src.dubbing.labels.bridge.render", render)
    label = {"kind": "name", "first": 5, "last": 9, "box": [0, 0, 10, 10], "title": "Ism", "sub": "Lavozim", "motion": [[5, 5], [10, 10]]}
    f, folder = job(tmp_path, labels=[label]), tmp_path / "job"
    (folder / "labels").mkdir(parents=True)
    (folder / "upload").mkdir()
    (folder / "upload" / "description.txt").write_text("SARLAVHA", encoding="utf-8")
    out = pipeline.run_pipeline(manifest_path=f, output_path=tmp_path / "out" / "dub.mp4", job_dir=folder)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out), "-map", "0:v:0", "-vf", "scale=1:1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], check=True, capture_output=True).stdout
    px = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(int)
    assert [i for i, (r, g, b) in enumerate(px) if r > 200 and g < 60 and b < 60] == [5, 6, 7, 8, 9]
    assert out.with_suffix(".txt").read_text(encoding="utf-8") == "SARLAVHA"


def test_a_new_voice_keeps_the_finished_picture(tmp_path, fakes, monkeypatch):
    """Encoding 26 minutes in 4K takes 13 minutes; a new voice alone does not need it. Anything else does."""
    def picture(video):
        return subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-map", "0:v:0", "-c", "copy", "-f", "framemd5", "-"],
                              check=True, capture_output=True).stdout

    f, folder, out = job(tmp_path), tmp_path / "job", tmp_path / "out" / "dub.mp4"
    encode, encoded = pipeline.VideoBuilder.build_dubbed, []
    monkeypatch.setattr(pipeline.VideoBuilder, "build_dubbed", staticmethod(lambda *a, **k: encoded.append(1) or encode(*a, **k)))

    def run():
        pipeline.run_pipeline(manifest_path=f, output_path=out, job_dir=folder)
        return len(encoded)

    assert run() == 1
    before = picture(out)
    mix = pipeline.AudioMixer.mix

    def louder(bed, voice, to, **k):
        mix(bed, voice, to, **k)
        old, sr = sf.read(str(to), always_2d=True)
        sf.write(str(to), 0.3 * np.sin(np.arange(len(old)) / 9)[:, None].repeat(2, 1), sr)

    monkeypatch.setattr(pipeline.AudioMixer, "mix", staticmethod(louder))
    assert run() == 1 and picture(out) == before  # only the sound is new
    heard = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out), "-map", "0:a:0", "-f", "f32le", "-"], check=True, capture_output=True).stdout
    assert np.abs(np.frombuffer(heard, np.float32)).max() > 0.2
    streams = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(out)],
                             check=True, capture_output=True, text=True).stdout.split()
    assert sorted(streams) == ["audio", "video", "video"]  # the picture, its sound, one cover
    clip(tmp_path / "clip.mp4", "640x360")  # another source
    assert run() == 2
    out.write_bytes(out.read_bytes() + b"0")  # somebody touched the finished file
    assert run() == 3
