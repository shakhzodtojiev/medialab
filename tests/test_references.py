"""Style references: local sets, stills of a clip, Pinterest boards at full size through the official API."""
import json
import shutil
import subprocess
import urllib.error
from pathlib import Path

import pytest

from src.media import references as refs

ROOT = Path(__file__).resolve().parent.parent


def test_sets_group_pictures_and_clips_and_skip_stills(tmp_path):
    (tmp_path / "calm keynote").mkdir()
    (tmp_path / "calm keynote" / "a.jpg").write_bytes(b"x")
    (tmp_path / "calm keynote" / "b.mp4").write_bytes(b"x")
    (tmp_path / "calm keynote" / "b_frames").mkdir()
    (tmp_path / "calm keynote" / "b_frames" / "01.jpg").write_bytes(b"x")
    (tmp_path / "calm keynote" / "notes.txt").write_text("x")
    (tmp_path / ".hidden.jpg").write_bytes(b"x")
    found = refs.sets(tmp_path)
    assert list(found) == ["calm keynote"]
    assert [p.name for p in found["calm keynote"]["images"]] == ["a.jpg"]
    assert [p.name for p in found["calm keynote"]["clips"]] == ["b.mp4"]


def test_image_pin_is_taken_at_its_original_size():
    pin = {"media": {"media_type": "image", "images": {
        "150x150": {"url": "https://i.pinimg.com/150x150/ab/cd/ef/x.png", "width": 150, "height": 150},
        "1200x": {"url": "https://i.pinimg.com/1200x/ab/cd/ef/x.png", "width": 1200, "height": 1800}}}}
    urls, ext = refs.media_urls(pin)
    assert urls[0] == "https://i.pinimg.com/originals/ab/cd/ef/x.png"
    assert urls[1:] == ["https://i.pinimg.com/1200x/ab/cd/ef/x.png", "https://i.pinimg.com/150x150/ab/cd/ef/x.png"]
    assert ext == ".png"


def test_video_pin_is_taken_as_video():
    pin = {"media": {"media_type": "video", "video_url": "https://v1.pinimg.com/videos/x.m3u8",
                     "cover_image_url": "https://i.pinimg.com/c.jpg"}}
    assert refs.media_urls(pin) == (["https://v1.pinimg.com/videos/x.m3u8"], ".mp4")
    assert refs.media_urls({"media": {}}) is None


def test_original_missing_falls_back_to_the_largest_listed(tmp_path):
    tried = []

    def download(url, dst):
        tried.append(url)
        if "originals" in url:
            raise urllib.error.HTTPError(url, 403, "no", {}, None)
        dst.write_bytes(b"img")

    dst = tmp_path / "1.jpg"
    refs._fetch_first(["https://i.pinimg.com/originals/x.jpg", "https://i.pinimg.com/1200x/x.jpg"], dst, download)
    assert tried == ["https://i.pinimg.com/originals/x.jpg", "https://i.pinimg.com/1200x/x.jpg"]
    assert dst.read_bytes() == b"img"


def test_pinterest_sync_pages_boards_skips_known_pins_and_flags_small_ones(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("PINTEREST_ACCESS_TOKEN", "test")
    pin = lambda i, w: {"id": str(i), "title": f"pin {i}", "dominant_color": "#112233", "media": {  # noqa: E731
        "media_type": "image", "images": {"1200x": {"url": f"https://i.pinimg.com/1200x/a/b/c/{i}.jpg", "width": w, "height": w}}}}
    pages = {
        "/boards?page_size=100": {"items": [{"id": "B1", "name": "Keynote / calm"}], "bookmark": "n"},
        "/boards?page_size=100&bookmark=n": {"items": [{"id": "B2", "name": "Other"}], "bookmark": None},
        "/boards/B1/pins?page_size=100": {"items": [pin(1, 4000), pin(2, 800)], "bookmark": None},
        "/boards/B2/pins?page_size=100": {"items": [pin(3, 4000)], "bookmark": None},
    }
    seen_auth = set()

    def fetch(url, headers):
        seen_auth.add(headers["Authorization"])
        return pages[url.removeprefix(refs.API)]

    downloads = []

    def download(url, dst):
        downloads.append(url)
        dst.write_bytes(b"x")

    sizes = {"1.jpg": (4000, 4000), "2.jpg": (800, 800)}
    new = refs.pinterest("keynote / CALM", root=tmp_path, fetch=fetch, download=download,
                         measure=lambda f: sizes[f.name])
    folder = tmp_path / "pinterest" / "Keynote - calm"
    assert seen_auth == {"Bearer test"}
    assert [p.name for p in new] == ["1.jpg", "2.jpg"]
    assert all("/originals/" in u for u in downloads)
    notes = json.loads((folder / "pins.json").read_text(encoding="utf-8"))
    assert [(n["file"], n["width"], n["dominant_color"]) for n in notes] == [("1.jpg", 4000, "#112233"), ("2.jpg", 800, "#112233")]
    assert "2.jpg 800x800" in capsys.readouterr().out
    assert refs.pinterest("keynote / calm", root=tmp_path, fetch=fetch, download=download,
                          measure=lambda f: sizes[f.name]) == []  # already there: nothing downloaded again


def test_pinterest_needs_the_owners_token(monkeypatch):
    monkeypatch.setenv("PINTEREST_ACCESS_TOKEN", "")
    monkeypatch.setattr("src.core.model_settings.load_dotenv", lambda *a, **k: None)
    with pytest.raises(SystemExit, match="PINTEREST_ACCESS_TOKEN"):
        refs.pinterest(fetch=lambda u, h: {})


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_frames_spread_over_a_clip(tmp_path):
    clip = tmp_path / "clip.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=25:duration=4",
                    "-pix_fmt", "yuv420p", str(clip)], check=True)
    stills = refs.frames(clip, n=4, width=160)
    assert [p.name for p in stills] == ["01_000.5s.jpg", "02_001.5s.jpg", "03_002.5s.jpg", "04_003.5s.jpg"]
    assert refs.size(stills[0]) == (160, 120)


def test_references_never_enter_a_video_or_the_public_repo():
    """their pixels are other people's: no composition loads them, and git ignores everything but the README"""
    hits = [str(f.relative_to(ROOT)) for f in (ROOT / "studio" / "src").rglob("*.ts*")
            if "references/" in f.read_text(encoding="utf-8")]
    assert not hits, hits
    ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert "references/*" in ignore and "!references/README.md" in ignore


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_video_playlist_is_saved_from_its_highest_resolution(tmp_path):
    """a video pin's HLS playlist lists several sizes: the largest one is kept (stream copy, with sound)"""
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=size=1280x720:rate=25:duration=2",
                    "-f", "lavfi", "-i", "sine=duration=2", "-filter_complex", "[0:v]split=2[a][b];[a]scale=320:180[s]",
                    "-map", "[s]", "-map", "[b]", "-map", "1:a", "-map", "1:a", "-c:v", "libx264", "-preset", "ultrafast",
                    "-c:a", "aac", "-f", "hls", "-hls_time", "1", "-master_pl_name", "master.m3u8",
                    "-var_stream_map", "v:0,a:0 v:1,a:1", str(tmp_path / "v%v" / "p.m3u8")], check=True)
    out = tmp_path / "pin.mp4"
    refs._download(str(tmp_path / "master.m3u8"), out)
    assert refs.size(out) == (1280, 720)
    kinds = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(out)],
                           capture_output=True, text=True).stdout.split()
    assert kinds == ["video", "audio"]


def test_youtube_format_takes_4k_sdr_before_hdr_and_still_works_without_the_field():
    from yt_dlp import YoutubeDL

    from src.media.youtube import ytdlp_format

    fmt = ytdlp_format("4k")
    pick = YoutubeDL({"quiet": True}).build_format_selector(fmt)
    fmts = [  # yt-dlp lists formats worst first
        {"format_id": "1080", "ext": "mp4", "url": "https://x/3", "width": 1920, "height": 1080, "vcodec": "avc1",
         "acodec": "none", "aspect_ratio": 1.78, "dynamic_range": "SDR"},
        {"format_id": "sdr", "ext": "webm", "url": "https://x/2", "width": 3840, "height": 2160, "vcodec": "vp9",
         "acodec": "none", "aspect_ratio": 1.78, "dynamic_range": "SDR"},
        {"format_id": "hdr", "ext": "webm", "url": "https://x/1", "width": 3840, "height": 2160, "vcodec": "vp09.02",
         "acodec": "none", "aspect_ratio": 1.78, "dynamic_range": "HDR10"},
        {"format_id": "aud", "ext": "m4a", "url": "https://x/4", "vcodec": "none", "acodec": "aac"},
    ]
    assert list(pick({"formats": fmts}))[0]["format_id"] == "sdr+aud"
    no_field = [{k: v for k, v in f.items() if k != "dynamic_range"} for f in fmts if f["format_id"] != "hdr"]
    assert list(pick({"formats": no_field}))[0]["format_id"] == "sdr+aud"


def test_youtube_reference_is_saved_with_its_source_and_stills(tmp_path):
    seen = {}

    class FakeYDL:
        def __init__(self, opts):
            seen.update(opts)

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def extract_info(self, url, download):
            f = Path(seen["outtmpl"]).parent / "Keynote style.mp4"
            f.write_bytes(b"x")
            return {"title": "Keynote style", "channel": "Studio", "webpage_url": url, "duration": 60, "fps": 30,
                    "requested_downloads": [{"filepath": str(f)}]}

    stills, converted = [], []
    clips = refs.youtube("https://youtu.be/abc", "calm / keynote", start="1:15", end="90", root=tmp_path, ydl_cls=FakeYDL,
                         measure=lambda f: (3840, 2160), stills=lambda c, n: stills.append((c.name, n)),
                         convert=lambda c: converted.append(c.name))
    assert [c.name for c in clips] == ["Keynote style.mp4"] and clips[0].parent.name == "calm - keynote"
    assert seen["noplaylist"] is True and "download_ranges" in seen and "dynamic_range=SDR" in seen["format"]
    assert stills == [("Keynote style.mp4", 12)] and converted == ["Keynote style.mp4"]
    log = json.loads((clips[0].parent / "videos.json").read_text(encoding="utf-8"))
    assert log == [{"file": "Keynote style.mp4", "url": "https://youtu.be/abc", "title": "Keynote style", "channel": "Studio",
                    "upload_date": None, "duration": 60, "part": ["1:15", "90"], "width": 3840, "height": 2160, "fps": 30,
                    "vcodec": None}]


def test_timestamps():
    from src.media.youtube import seconds

    assert [seconds("75"), seconds("1:15"), seconds("0:01:15"), seconds(None), seconds(2.5)] == [75, 75, 75, None, 2.5]


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_a_clip_quicktime_cannot_play_becomes_hevc_aac_at_the_same_size(tmp_path):
    clip = tmp_path / "c.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc=size=640x360:rate=25:duration=1",
                    "-f", "lavfi", "-i", "sine=duration=1", "-c:v", "libvpx-vp9", "-c:a", "libopus", str(clip)], check=True)
    encoders = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
    if "hevc_videotoolbox" not in encoders:
        pytest.skip("needs the Mac hardware HEVC encoder")
    assert refs.playable(clip) is True
    assert refs._codecs(clip) == ("hevc", "aac") and refs.size(clip) == (640, 360)
    assert refs.playable(clip) is False
