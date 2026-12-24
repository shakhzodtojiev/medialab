"""Article -> DocFilm draft (src/films/article.py): reading pages and files, and a shots.json the
docfilm check accepts."""

import json
import re
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from src.core.projects import load_projects
from src.films import article as art
from src.films import docfilm, kit

PAGE = """<!doctype html><html><head><title>Prostata adenomasi | Yangi Zamon</title>
<script>window.x = "<p>not text</p>";</script></head><body>
<nav><a href="/">Bosh sahifa</a><p>Menyu matni</p></nav>
<main><article>
<h1>Prostata adenomasi: HoLEP bilan davolash</h1>
<p>Kechasi ko'p marta hojatga turasizmi? Bu prostata kattalashganining belgisi bo'lishi mumkin.</p>
<h2>Kasallik belgilari</h2>
<p>Siydik oqimi sustlashadi. 60 yoshdan keyin erkaklarning 50% ida uchraydi.</p>
<ul><li>Tez-tez hojatga borish</li><li>Kechasi uyg'onish</li></ul>
<h2>HoLEP usuli</h2>
<p>HoLEP lazer bilan bajariladi, tanani kesmasdan. Bemor 1-2 kunda uyiga qaytadi.</p>
</article></main>
<footer><p>Navoiy, 2026</p></footer></body></html>"""

MARKDOWN = """# Buyrak toshlari

Buyrakda tosh paydo bo'lsa, og'riq kuchli bo'ladi.

## Sabablari

Kam suv ichish toshga olib keladi. Sho'r ovqat ham xavfli.

## Davolash

- Ko'p suv ichish
- Shifokor ko'rigi
"""


def test_html_page_keeps_article_and_skips_menus_scripts_footer():
    a = art.parse_html(PAGE, "https://yangizamon.uz/blog/prostata")
    assert a["title"] == "Prostata adenomasi: HoLEP bilan davolash"
    headings = [s["heading"] for s in a["sections"]]
    assert headings == [None, "Kasallik belgilari", "HoLEP usuli"]
    text = json.dumps(a, ensure_ascii=False)
    assert "Menyu" not in text and "not text" not in text and "2026" not in text
    assert "Kechasi uyg'onish" in a["sections"][1]["paragraphs"]


def test_markdown_title_sections_and_list_items():
    a = art.parse_markdown(MARKDOWN)
    assert a["title"] == "Buyrak toshlari"
    assert [s["heading"] for s in a["sections"]] == [None, "Sabablari", "Davolash"]
    assert a["sections"][2]["paragraphs"] == ["Ko'p suv ichish", "Shifokor ko'rigi"]


def test_missing_title_or_text_is_a_clear_error():
    with pytest.raises(art.ArticleError, match="title"):
        art.parse_markdown("just text")
    with pytest.raises(art.ArticleError, match="paragraphs"):
        art.parse_html("<h1>Only a title</h1>")


def _shots(project="prostataadenomasi"):
    return art.build_shots(art.parse_html(PAGE, "https://yangizamon.uz/blog/prostata"), project)


def test_shots_keep_the_kits_rules():
    sb = _shots()
    known = kit.kinds()
    for s in sb["shots"]:
        assert s["kind"] in known, s
        assert not re.search(r"\d", s["narration"]), s["narration"]
        assert len(s.get("title", "")) <= 35
        assert s["chapter"] in {c["id"] for c in sb["chapters"]}
    assert docfilm.chapter_number_mismatches(sb["shots"]) == []
    ids = [s["id"] for s in sb["shots"]]
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize("project", sorted(load_projects()))
def test_a_draft_needs_only_pictures_in_every_project(project, tmp_path, monkeypatch, capsys):
    """The project decides the draft's script, only the clinic's projects end on the clinic card, and what `check` still
    asks for is the writer's part: pictures instead of words."""
    monkeypatch.setattr(docfilm, "ROOT", tmp_path)
    monkeypatch.setattr(docfilm, "STUDIO", tmp_path / "studio")
    sb = _shots(project)
    art.write_job({}, sb, jobs_dir=tmp_path / "data" / "jobs")
    job = docfilm.Job(sb["name"])
    assert docfilm.spec_problems(job) == []
    assert not docfilm.check(job)
    asked = [line for line in capsys.readouterr().out.splitlines() if line.startswith("[c")][:-1]
    assert asked and all(line.startswith("[craft]") for line in asked)
    assert (sb["shots"][-1]["kind"] == "clinicCall") == job.clinic


def test_shape_hook_chapters_clinic_and_scripts():
    sb = _shots()
    kinds = [s["kind"] for s in sb["shots"]]
    assert kinds[0] == "question"                  # the article opens with a question
    assert kinds.count("chapter") == 2             # one per section
    assert kinds[-1] == "clinicCall"
    chapter = next(s for s in sb["shots"] if s["kind"] == "chapter")
    assert chapter["p"]["num"] == "I" and chapter["narration"].startswith("Birinchi")
    assert sb["title"] == "Простата аденомаси"     # the topic alone, short and exact
    assert "ХОЛЕП УСУЛИ" in json.dumps(sb, ensure_ascii=False)   # nothing Latin on a Cyrillic screen
    assert _shots("yangizamonurologiya")["title"] == "Prostata adenomasi"
    assert sb["name"] == "article_prostata" and sb["fps"] == 30
    numbers = next(s for s in sb["shots"] if "foiz" in s["narration"] or "ellik" in s["narration"])
    assert numbers["narration"].startswith("Oltmish yoshdan")
    assert all(s["narration"][-1] in ".!?…" for s in sb["shots"])


def test_word_budget_and_chapter_limit():
    sb = art.build_shots(art.parse_html(PAGE), "prostataadenomasi", max_words=10, max_chapters=1)
    assert sum(1 for s in sb["shots"] if s["kind"] == "chapter") == 1
    assert art.narration_words(sb) < 60


def test_write_job_keeps_an_edited_draft(tmp_path):
    a = art.parse_markdown(MARKDOWN)
    sb = art.build_shots(a, "yangizamonurologiya", name="toshlar")
    path = art.write_job(a, sb, jobs_dir=tmp_path)
    assert json.loads(path.read_text(encoding="utf-8"))["name"] == "toshlar"
    assert (tmp_path / "toshlar" / "article.json").exists()
    with pytest.raises(art.ArticleError, match="already exists"):
        art.write_job(a, sb, jobs_dir=tmp_path)
    art.write_job(a, sb, jobs_dir=tmp_path, force=True)


def test_local_files(tmp_path):
    md = tmp_path / "toshlar.md"
    md.write_text(MARKDOWN, encoding="utf-8")
    assert art.read_article(str(md))["slug"] == "toshlar"
    page = tmp_path / "p.html"
    page.write_text(PAGE, encoding="utf-8")
    assert art.read_article(str(page))["title"].startswith("Prostata")
    js = tmp_path / "a.json"
    js.write_text(json.dumps({"title": "T", "sections": [{"paragraphs": ["Bir gap."]}]}), encoding="utf-8")
    assert art.read_article(str(js))["title"] == "T"
    with pytest.raises(art.ArticleError, match="No such file"):
        art.read_article(str(tmp_path / "missing.md"))


@pytest.fixture
def site():
    pages = {
        "/blog/prostata": ("text/html; charset=utf-8", PAGE),
        "/api/a.json": ("application/json", json.dumps({"title": "JSON", "sections": [{"paragraphs": ["Gap."]}]})),
    }

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in pages:
                self.send_response(404)
                self.end_headers()
                return
            kind, body = pages[self.path]
            data = body.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}"
    srv.shutdown()


def test_urls_html_json_and_errors(site):
    a = art.read_article(f"{site}/blog/prostata")
    assert a["slug"] == "prostata" and a["url"].endswith("/blog/prostata")
    assert art.read_article(f"{site}/api/a.json")["title"] == "JSON"
    with pytest.raises(art.ArticleError, match="404"):
        art.read_article(f"{site}/blog/none")


def test_cli_article_command(tmp_path, monkeypatch, capsys):
    pytest.importorskip("scipy")                   # the CLI imports every command module
    import sys

    from src.cli import app

    md = tmp_path / "toshlar.md"
    md.write_text(MARKDOWN, encoding="utf-8")
    monkeypatch.setattr(art, "JOBS_DIR", tmp_path / "jobs")
    monkeypatch.setattr(sys, "argv", ["medialab", "article", str(md), "--project", "yangizamonurologiya", "--job", "toshlar"])
    app.main()
    assert json.loads((tmp_path / "jobs" / "toshlar" / "shots.json").read_text(encoding="utf-8"))["project"] == "yangizamonurologiya"
    assert "docfilm check  toshlar" in capsys.readouterr().out
