"""Finished projects are copied to one folder in Downloads (src/core/delivery.py)."""
import os
import time

from src.core import delivery


def _tree(out):
    film = out / "Фильм"
    (film / "Инстаграм").mkdir(parents=True)
    (film / "Фильм.mp4").write_bytes(b"v" * 10)
    (film / "Фильм.jpg").write_bytes(b"j")
    (film / "Фильм — YouTube.txt").write_text("desc", encoding="utf-8")
    (film / "Инстаграм" / "Фильм.mp4").write_bytes(b"r")
    (film / "Фильм.qa_pending.mp4").write_bytes(b"x")
    (film / "Фильм.REJECTED.mp4").write_bytes(b"x")
    (film / ".DS_Store").write_bytes(b"x")
    (out / "shorts").mkdir()
    (out / "shorts" / "Шорт.mp4").write_bytes(b"s")
    (out / "local_voices").mkdir()
    (out / "local_voices" / "a.wav").write_bytes(b"w")
    (out / "sfx_audition").mkdir()
    (out / "sfx_audition" / "index.html").write_text("x")


def test_only_finished_media_are_delivered_in_their_project_folders(tmp_path):
    out, dest = tmp_path / "output", tmp_path / "Medialab"
    _tree(out)
    got = sorted(str(p.relative_to(dest)) for p in delivery.sync(out, dest, quiet=True))
    assert got == sorted(["Фильм/Фильм.mp4", "Фильм/Фильм.jpg", "Фильм/Фильм — YouTube.txt",
                          "Фильм/Инстаграм/Фильм.mp4", "shorts/Шорт.mp4"])
    assert (dest / "Фильм" / "Фильм.mp4").read_bytes() == b"v" * 10


def test_nothing_is_copied_twice_or_back_after_the_owner_moves_it(tmp_path):
    out, dest = tmp_path / "output", tmp_path / "Medialab"
    _tree(out)
    delivery.sync(out, dest, quiet=True)
    assert delivery.sync(out, dest, quiet=True) == []
    (dest / "shorts" / "Шорт.mp4").unlink()  # the owner moved it elsewhere
    assert delivery.sync(out, dest, quiet=True) == []


def test_a_new_version_is_delivered_again(tmp_path):
    out, dest = tmp_path / "output", tmp_path / "Medialab"
    _tree(out)
    delivery.sync(out, dest, quiet=True)
    f = out / "Фильм" / "Фильм.mp4"
    f.write_bytes(b"new version")
    later = time.time() + 5
    os.utime(f, (later, later))
    assert [p.name for p in delivery.sync(out, dest, quiet=True)] == ["Фильм.mp4"]
    assert (dest / "Фильм" / "Фильм.mp4").read_bytes() == b"new version"


def test_off_in_tests(tmp_path):
    assert delivery.delivery_dir() is None  # conftest: MEDIALAB_DELIVERY=off
    assert delivery.sync(tmp_path) == []
