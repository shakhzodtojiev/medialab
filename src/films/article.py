"""Article -> DocFilm draft: turn a clinic article into a first `shots.json` in the golden style.

    ./medialab article <article URL | file.md | file.html | file.json> --project <project> [--job NAME]
    # -> data/jobs/<job>/shots.json (+ article.json, the text it was cut from)
    uv run python -m src.films.docfilm check  <job>    # kinds exist, no digits in speech
    uv run python -m src.films.docfilm stills <job>    # look at the frames, then pick better kinds
    uv run python -m src.films.docfilm voice  <job>    # ... the usual DocFilm path from here

What it writes is a DRAFT, not a script: narration is whole sentences cut from the article (Uzbek
Latin, numbers as words), each section of the article becomes a numbered chapter, and every sentence
gets a neutral shot (a question card for a question, a laser-written key phrase otherwise). On-screen
texts are in the project's script; the clinic's projects end on the clinic card. A person
then swaps in the right catalogue objects (studio/src/docfilm/CATALOG.md) and tightens the words.
Python only reads and writes text here: nothing is voiced, rendered or published (Rule 0).

Sources it reads:
- an article page URL (the site's HTML: <h1> title, <h2>/<h3> sections, <p>/<li> paragraphs), or a
  URL that answers with the JSON shape below;
- a local .html, .md (# title, ## sections, paragraphs) or .json file.
JSON shape: {"title", "summary"?, "slug"?, "url"?, "sections": [{"heading"?, "paragraphs": [...]}]}.
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from src.core.projects import get_project
from src.films.docfilm import latin_screen, to_cyr
from src.voice.uzbek_normalizer import UzbekNormalizer, cyrillic_to_latin

ROOT = Path(__file__).resolve().parents[2]
JOBS_DIR = ROOT / "data" / "jobs"

DEFAULT_MAX_WORDS = 450       # about three minutes at the DocFilm tempo
DEFAULT_MAX_CHAPTERS = 6      # numbered chapters (the docfilm check knows ordinals up to eight)
MAX_CHAPTERS = 8
SENTENCES_PER_CHAPTER = 4
TITLE_CHARS = 34              # CATALOG.md: headline at most 34 characters
PHRASE_WORDS = 3

ORDINALS = ["birinchi", "ikkinchi", "uchinchi", "to'rtinchi", "beshinchi", "oltinchi", "yettinchi", "sakkizinchi"]
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]

_CYRILLIC = re.compile(r"[Ѐ-ӿ]")
_SENTENCE_END = re.compile(r"(?<=[.!?…])\s+(?=[\"'«“‘A-ZА-ЯЎҚҒҲO0-9])")
# "Prostata adenomasi: HoLEP bilan davolash" -> the topic alone names the video
_SECOND_PART = re.compile(r"\s*[:|]\s*|\s+[—–-]\s+")


class ArticleError(RuntimeError):
    """The article could not be read or has nothing to turn into a film."""


# ─────────────────────────────── reading ───────────────────────────────

class _ArticleHTML(HTMLParser):
    """Title and sections from an article page, ignoring navigation, scripts and footers."""

    SKIP = {"script", "style", "noscript", "nav", "header", "footer", "aside", "form", "button", "svg"}
    BLOCKS = {"h1", "h2", "h3", "p", "li", "blockquote"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.scope = 0           # depth inside <article> / <main>
        self.saw_scope = False
        self.block: Optional[str] = None
        self.buf: List[str] = []
        self.items: List[tuple[str, str, bool]] = []   # (tag, text, inside article/main)
        self.meta_title = ""
        self._in_title = False

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in self.SKIP:
            self.skip += 1
        elif tag in ("article", "main"):
            self.scope += 1
            self.saw_scope = True
        elif tag == "title":
            self._in_title = True
        elif tag in self.BLOCKS and not self.skip:
            self._flush()
            self.block = tag
        elif tag == "br" and self.block:
            self.buf.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag in self.SKIP and self.skip:
            self.skip -= 1
        elif tag in ("article", "main") and self.scope:
            self._flush()
            self.scope -= 1
        elif tag == "title":
            self._in_title = False
        elif tag == self.block:
            self._flush()

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.meta_title += data
        elif self.block and not self.skip:
            self.buf.append(data)

    def _flush(self) -> None:
        if self.block:
            text = re.sub(r"\s+", " ", "".join(self.buf)).strip()
            if text:
                self.items.append((self.block, text, self.scope > 0))
        self.block, self.buf = None, []


def parse_html(html: str, url: Optional[str] = None) -> Dict[str, Any]:
    p = _ArticleHTML()
    p.feed(html)
    p.close()
    p._flush()
    items = [(t, x) for t, x, inside in p.items if inside or not p.saw_scope]
    title = next((x for t, x in items if t == "h1"), "") or p.meta_title.split("|")[0].strip()
    sections: List[Dict[str, Any]] = [{"heading": None, "paragraphs": []}]
    for tag, text in items:
        if tag == "h1":
            continue
        if tag in ("h2", "h3"):
            sections.append({"heading": text, "paragraphs": []})
        else:
            sections[-1]["paragraphs"].append(text)
    article = {"title": title, "url": url, "sections": [s for s in sections if s["paragraphs"]]}
    if url:
        article["slug"] = urllib.parse.unquote(urllib.parse.urlsplit(url).path.rstrip("/").rsplit("/", 1)[-1])
    return _checked(article, url or "page")


def parse_markdown(text: str) -> Dict[str, Any]:
    title, sections, para = "", [{"heading": None, "paragraphs": []}], []

    def end_para() -> None:
        if para:
            sections[-1]["paragraphs"].append(" ".join(para))
            para.clear()

    for line in text.splitlines():
        s = line.strip()
        m = re.match(r"^(#{1,3})\s+(.*)$", s)
        if m:
            end_para()
            if len(m.group(1)) == 1 and not title:
                title = m.group(2).strip()
            else:
                sections.append({"heading": m.group(2).strip(), "paragraphs": []})
        elif not s:
            end_para()
        else:
            para.append(re.sub(r"^[-*]\s+|^\d+[.)]\s+", "", s))
            if re.match(r"^[-*]\s+|^\d+[.)]\s+", s):
                end_para()
    end_para()
    return _checked({"title": title, "sections": [s for s in sections if s["paragraphs"]]}, "markdown")


def _checked(article: Dict[str, Any], where: str) -> Dict[str, Any]:
    if not str(article.get("title") or "").strip():
        raise ArticleError(f"No title found in the {where} (expected an <h1> or a '# Title' line)")
    if not isinstance(article.get("sections"), list) or not any(
        isinstance(s, dict) and s.get("paragraphs") for s in article["sections"]
    ):
        raise ArticleError(f"No paragraphs found in the {where}")
    return article


def read_article(source: str, timeout: float = 20.0) -> Dict[str, Any]:
    """An article from a URL or a local .html / .md / .json file."""
    source = source.strip()
    if re.match(r"^https?://", source, re.I):
        req = urllib.request.Request(source, headers={"User-Agent": "medialab-article/2",
                                                      "Accept": "text/html,application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                body = resp.read().decode(resp.headers.get_content_charset() or "utf-8", "replace")
                kind = resp.headers.get_content_type()
        except urllib.error.HTTPError as e:
            raise ArticleError(f"{source} answered HTTP {e.code}") from e
        except (urllib.error.URLError, TimeoutError) as e:
            raise ArticleError(f"Could not reach {source}: {getattr(e, 'reason', e)}") from e
        if kind == "application/json":
            article = _checked(json.loads(body), source)
        else:
            article = parse_html(body, source)
        article.setdefault("url", source)
        article.setdefault("slug", urllib.parse.unquote(urllib.parse.urlsplit(source).path.rstrip("/").rsplit("/", 1)[-1]))
        return article
    path = Path(source).expanduser()
    if not path.is_file():
        raise ArticleError(f"No such file or URL: {source}")
    text = path.read_text(encoding="utf-8")
    suffix = path.suffix.lower()
    if suffix == ".json":
        article = _checked(json.loads(text), path.name)
    elif suffix in (".html", ".htm"):
        article = parse_html(text)
    else:
        article = parse_markdown(text)
    article.setdefault("slug", path.stem)
    return article


# ─────────────────────────────── text ───────────────────────────────

def to_latin(text: str) -> str:
    text = (text or "").strip()
    return cyrillic_to_latin(text) if _CYRILLIC.search(text) else text


def to_speech(text: str) -> str:
    """Narration: Uzbek Latin with every number written as words (the docfilm check rejects digits)."""
    t = to_latin(text)
    t = UzbekNormalizer.expand_all_numbers(UzbekNormalizer.expand_percentages(t)).strip()
    if t and t[-1] not in ".!?…":
        t += "."                      # a list item becomes a spoken sentence
    return t[:1].upper() + t[1:]


def to_screen(text: str, latin: bool) -> str:
    """On-screen text in the project's script (Cyrillic also writes HoLEP and MiLEP as ХОЛЕП and МИЛЕП)."""
    text = (text or "").strip()
    return latin_screen(to_latin(text)) if latin else to_cyr(text)


def headline(text: str, latin: bool, limit: int = TITLE_CHARS) -> str:
    t = to_screen(text, latin).upper().rstrip(".!…")
    if len(t) <= limit:
        return t
    cut = t[:limit].rsplit(" ", 1)[0]
    return (cut or t[:limit]).rstrip(",:;—–- ") + "…"


def split_sentences(text: str) -> List[str]:
    text = re.sub(r"\s+", " ", text or "").strip()
    return [s.strip() for s in _SENTENCE_END.split(text) if s.strip()] if text else []


def key_phrase(sentence: str, words: int = PHRASE_WORDS) -> str:
    """The first clause of a sentence, at most `words` words: what the laser writes."""
    first = re.split(r"[:;—–]|,\s", sentence)[0].strip().rstrip(".!?…")
    return " ".join(first.split()[:words])


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", to_latin(text).lower()).strip("_")[:40] or "article"


def _sentences(paragraphs: Sequence[str], limit: int, budget: int) -> List[str]:
    out: List[str] = []
    used = 0
    for para in paragraphs:
        for s in split_sentences(str(para)):
            n = len(s.split())
            if out and (len(out) >= limit or used + n > budget):
                return out
            out.append(s)
            used += n
    return out


# ─────────────────────────────── shots ───────────────────────────────

def _shot(sid: str, chapter: str, era: str, sentence: str, latin: bool) -> Dict[str, Any]:
    speech = to_speech(sentence)
    if sentence.rstrip().endswith("?"):
        return {"id": sid, "chapter": chapter, "era": era, "narration": speech, "kind": "question",
                "title": headline(sentence, latin), "p": {"text": headline(sentence, latin)}}
    return {"id": sid, "chapter": chapter, "era": era, "narration": speech, "kind": "laserWrite",
            "title": headline(sentence, latin), "p": {"words": [headline(key_phrase(sentence), latin, 22)], "foot": ""}}


def build_shots(article: Dict[str, Any], project: str, name: Optional[str] = None, max_words: int = DEFAULT_MAX_WORDS,
                max_chapters: int = DEFAULT_MAX_CHAPTERS) -> Dict[str, Any]:
    """Article -> draft DocFilm shots.json: a hook, one numbered chapter per section, in a clinic project the clinic's
    card at the end."""
    owner = get_project(project, "--project")
    latin = owner.latin
    title = str(article.get("title") or "").strip()
    if not title:
        raise ArticleError("The article has no title")
    sections = [s for s in article.get("sections", []) if isinstance(s, dict) and s.get("paragraphs")]
    intro = [p for s in sections if not s.get("heading") for p in s["paragraphs"]]
    body = [s for s in sections if s.get("heading")][:max(0, min(max_chapters, MAX_CHAPTERS))]
    if not intro and article.get("summary"):
        intro = [str(article["summary"])]
    if not intro and not body:
        raise ArticleError("The article has no paragraphs")

    topic = _SECOND_PART.split(title)[0]
    per_part = max(20, max_words // max(1, len(body) + 1))
    chapters: List[Dict[str, str]] = [{"id": "hook", "label": ""}]
    shots: List[Dict[str, Any]] = []

    for j, sentence in enumerate(_sentences(intro or [title], SENTENCES_PER_CHAPTER, per_part), start=1):
        shots.append(_shot(f"h{j}", "hook", "modern" if j % 2 else "archive", sentence, latin))

    for i, sec in enumerate(body):
        heading = str(sec["heading"]).strip()
        cid, num = ROMAN[i], ROMAN[i]
        chapters.append({"id": cid, "label": headline(f"{num} · {to_screen(heading, latin)}", latin, 28)})
        shots.append({"id": f"c{i + 1}", "chapter": cid, "era": "archive", "kind": "chapter",
                      "narration": f"{ORDINALS[i].capitalize()} qism: {to_speech(heading).rstrip('.')}.",
                      "p": {"num": num, "name": headline(heading, latin, 26), "noTimeline": True}})
        for j, sentence in enumerate(_sentences(sec["paragraphs"], SENTENCES_PER_CHAPTER, per_part), start=1):
            shots.append(_shot(f"s{i + 1}_{j}", cid, "modern" if j % 2 else "archive", sentence, latin))

    if owner.clinic:
        chapters.append({"id": "clinic", "label": ""})
        shots.append({"id": "end", "chapter": "clinic", "era": "modern", "kind": "clinicCall",
                      "narration": "Savollaringiz bo'lsa, Navoiydagi Yangi Zamon tibbiyot markaziga murojaat qiling.",
                      "p": {}})

    return {
        "name": name or f"article_{slugify(str(article.get('slug') or title))}",
        "project": owner.name,
        "title": to_latin(topic) if latin else to_cyr(topic),
        "fps": 30,
        "draft": True,
        "source": {"kind": "article", "url": article.get("url"), "slug": article.get("slug")},
        "chapters": chapters,
        "timeline": [],
        "shots": shots,
    }


def narration_words(shots: Dict[str, Any]) -> int:
    return sum(len(str(s.get("narration", "")).split()) for s in shots.get("shots", []))


def write_job(article: Dict[str, Any], shots: Dict[str, Any], jobs_dir: Optional[Path] = None, force: bool = False) -> Path:
    """data/jobs/<name>/shots.json + article.json. An existing shots.json (maybe edited) is kept unless forced."""
    job = Path(jobs_dir or JOBS_DIR) / shots["name"]
    path = job / "shots.json"
    if path.exists() and not force:
        raise ArticleError(f"{path} already exists (it may hold your edits); pass --force to replace it")
    job.mkdir(parents=True, exist_ok=True)
    (job / "article.json").write_text(json.dumps(article, ensure_ascii=False, indent=2), encoding="utf-8")
    path.write_text(json.dumps(shots, ensure_ascii=False, indent=1), encoding="utf-8")
    return path
