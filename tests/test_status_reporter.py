import json

from src.core.status_reporter import StatusReporter, finished_videos, jobs


def test_status_report_runs(capsys):
    StatusReporter.report()
    output = capsys.readouterr().out
    for part in ("medialab SYSTEM STATUS & HEALTH REPORT", "Compute Hardware", "Neural Models", "Studio Voice Profiles", "yangizamonurologiya"):
        assert part in output


def test_a_job_shows_its_kind_project_and_title(tmp_path):
    for job, spec, fields in [("kidney", "shots.json", {"project": "yangizamonurologiya", "title": "Buyrak toshi"}),
                              ("water", "shots.json", {"project": "prostataadenomasi", "title": "Қанча сув ичиш керак?", "format": "short"}),
                              ("clip", "manifest.json", {"name": "clip"})]:
        (tmp_path / job).mkdir()
        (tmp_path / job / spec).write_text(json.dumps(fields), encoding="utf-8")
    (tmp_path / "remotion").mkdir()  # drafts, not a job
    assert jobs(tmp_path) == [("clip", "dubbing", "", ""),
                              ("kidney", "YouTube video", "yangizamonurologiya", "Buyrak toshi"),
                              ("water", "Short", "prostataadenomasi", "Қанча сув ичиш керак?")]


def test_finished_videos_are_counted_per_project(tmp_path):
    for f in ("Film/Film.mp4", "Film/Film.jpg", "shorts/Bir/Bir.mp4", "shorts/Ikki/Ikki.mp4", "shorts/Ikki/Ikki.txt"):
        p = tmp_path / "tizimmuhandisi" / f
        p.parent.mkdir(parents=True, exist_ok=True)
        p.touch()
    found = finished_videos(tmp_path)
    assert found["tizimmuhandisi"] == (1, 2)
    assert found["shakhzodtojiev"] == (0, 0)


def test_videos_waiting_in_input_are_not_finished_films(tmp_path):
    (tmp_path / "shakhzodtojiev" / "input").mkdir(parents=True)
    (tmp_path / "shakhzodtojiev" / "input" / "IMG_0001.mp4").touch()
    assert finished_videos(tmp_path)["shakhzodtojiev"] == (0, 0)
