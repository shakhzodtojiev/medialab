"""Are a video's sources real, and do they say what its fact table says? PubMed answers, not memory.

    uv run python -m src.qa.source_check search "kidney stones water intake randomized" [--max 10]
    uv run python -m src.qa.source_check show 8583588,23676355        the abstracts, to read beside the sentence
    uv run python -m src.qa.source_check check <job | spec.json> …      every PMID of `sources` and RESEARCH.md

`check` finds a PMID that is not in PubMed, belongs to another paper (author, year, title) or was retracted, and stops
with 1. It lists the numbers of a fact that the abstract does not have: read those in the full text. A page without a
PMID is listed to be opened by hand. How to judge what the paper says: the `medical-fact-check` skill.
"""
from __future__ import annotations

import argparse
import json
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
PMID = re.compile(r"PMID:?\s*(\d{4,9})")


@dataclass
class Record:
    pmid: str
    title: str = ""
    journal: str = ""
    year: str = ""
    abstract: str = ""
    authors: list[str] = field(default_factory=list)
    kinds: list[str] = field(default_factory=list)

    @property
    def retracted(self) -> bool:
        return "Retracted Publication" in self.kinds

    def __str__(self) -> str:
        who = (self.authors[0] + (" et al." if len(self.authors) > 1 else "")) if self.authors else "no author"
        kinds = ", ".join(k for k in self.kinds if k != "Journal Article" and not k.startswith("Research Support"))
        return f"{who} {self.title} {self.journal} {self.year}. PMID {self.pmid}" + (f" [{kinds}]" if kinds else "")


def _get(tool: str, **query: str) -> str:
    """One question to PubMed's open service (at most three a second without a key); nothing about us goes with it."""
    url = f"{EUTILS}{tool}.fcgi?" + urllib.parse.urlencode({"db": "pubmed", **query})
    for attempt in (1, 2, 3):
        try:
            with urllib.request.urlopen(url, timeout=30) as answer:
                return answer.read().decode("utf-8", "replace")
        except OSError:
            if attempt == 3:
                raise
            time.sleep(attempt)
    raise AssertionError("unreachable")


def records(medline: str) -> dict[str, Record]:
    """PubMed's MEDLINE text: `TAG - value`, long values folded onto lines that begin with six spaces."""
    found: dict[str, Record] = {}
    now: Record | None = None
    for line in re.sub(r"\r?\n {6}", " ", medline).splitlines():
        tag, value = line[:4].strip(), re.sub(r"\s+", " ", line[6:]).strip()
        if line[4:6] != "- ":
            continue
        if tag == "PMID":
            now = found[value] = Record(value)
        elif now is None:
            continue
        elif tag in ("AU", "PT"):
            (now.authors if tag == "AU" else now.kinds).append(value)
        elif tag == "DP":
            now.year = value[:4]
        elif tag in ("TI", "TA", "AB"):
            setattr(now, {"TI": "title", "TA": "journal", "AB": "abstract"}[tag], value)
    return found


def fetch(pmids: list[str]) -> dict[str, Record]:
    return records(_get("efetch", id=",".join(pmids), rettype="medline", retmode="text")) if pmids else {}


def _plain(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)).casefold()


def _words(text: str) -> set[str]:
    return set(re.findall(r"[a-z]{4,}", _plain(text)))


def citation_problems(text: str, known: dict[str, Record]) -> list[str]:
    """What PubMed says against a citation; `text` names its paper by PMID."""
    out: list[str] = []
    ids = PMID.findall(text)
    for pmid in ids:
        r = known.get(pmid)
        if r is None:
            out.append(f"PMID {pmid}: not in PubMed")
            continue
        if r.retracted:
            out.append(f"PMID {pmid}: the paper was retracted, it proves nothing: {r}")
        if len(ids) > 1:
            continue          # two papers in one cell: which author and year belong to which is for a reader
        years = [int(y) for y in re.findall(r"\b(?:19|20)\d\d\b", text)]
        if years and r.year.isdigit() and min(abs(y - int(r.year)) for y in years) > 1:   # online one year, in print the next
            out.append(f"PMID {pmid}: cited as {years[-1]}, PubMed has {r.year}: {r}")
        names = [_plain(a.rsplit(" ", 1)[0]) for a in r.authors]
        if names and not any(n in _plain(text) for n in names):
            out.append(f"PMID {pmid}: none of its authors is named, the first is {r.authors[0]}: {r}")
        titles = [s for s in re.split(r"\.\s+", text) if len(s.split()) >= 5 and not re.search(r"et al|PMID|\d{4};", s)]
        if titles and r.title:
            said = _words(max(titles, key=len))
            if said and len(said & _words(r.title)) < len(said) / 2:
                out.append(f"PMID {pmid}: another title, PubMed has: {r}")
    return out


def _numbers(text: str) -> set[str]:
    return {n.rstrip("0").rstrip(".") if "." in n else n for n in re.findall(r"\d+(?:\.\d+)?", text)}


def unseen_numbers(fact: str, abstract: str) -> list[str]:
    """Numbers of a fact (Uzbek: 1 057 and 8,8) that its abstract (English: 1,057 and 8.8) does not have."""
    ours = re.sub(r"(?<=\d),(?=\d)", ".", re.sub(r"(?<=\d)[ \u00a0\u202f](?=\d{3}(?!\d))", "", fact))
    theirs = re.sub(r"(?<=\d)[,\u2009\u202f ](?=\d{3}(?!\d))", "", abstract).replace("·", ".")
    seen = _numbers(theirs)
    return sorted((n for n in _numbers(ours) if n not in seen), key=float)


def facts(research: Path) -> list[tuple[str, str, str]]:
    """RESEARCH.md's table: (number, the fact, its source) of every row `| F1 | … | source |`."""
    if not research.exists():
        return []
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in research.read_text(encoding="utf-8").splitlines()]
    return [(r[0], " ".join(r[1:-1]), r[-1]) for r in rows if len(r) >= 3 and re.match(r"F\d", r[0])]


def check(*specs: Path) -> int:
    """0 = every PMID is real, named rightly and not retracted. Prints what a person still has to read."""
    cited: list[tuple[str, str, str]] = []
    for spec in specs:
        video = f"{spec.parent.name} " if len(specs) > 1 else ""
        sources = json.loads(spec.read_text(encoding="utf-8")).get("sources") or []
        cited += [(video + "sources", "", s) for s in sources]
        cited += [(video + number, fact, s) for number, fact, s in facts(spec.parent / "RESEARCH.md")]
    pmids = sorted({p for _, _, s in cited for p in PMID.findall(s)})
    try:
        known = fetch(pmids)
    except OSError as e:
        print(f"[sources] not checked, PubMed did not answer ({e}); try again")
        return 1
    bad = 0
    for where, fact, source in cited:
        for problem in citation_problems(source, known):
            bad += 1
            print(f"[sources] {where}: {problem}")
        papers = [known[p] for p in PMID.findall(source) if p in known]
        told = " ".join(f"{r.title} {r.year} {r.abstract}" for r in papers)
        if papers and (missing := unseen_numbers(PMID.sub("", fact), told)):
            print(f"[read]    {where}: not in the abstract, look in the full text: {', '.join(missing)}")
        if not PMID.search(source):
            print(f"[open]    {where}: {source}")
    print(f"[sources] {len(pmids)} papers looked up in PubMed, {bad} wrong; a real paper can still say something else: read it")
    return 1 if bad else 0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--max", type=int, default=10)
    sub.add_parser("show").add_argument("pmids")
    sub.add_parser("check").add_argument("job", nargs="+")
    a = ap.parse_args()
    if a.cmd == "check":
        raise SystemExit(check(*(Path(j) if j.endswith(".json") else ROOT / "data" / "jobs" / j / "shots.json" for j in a.job)))
    if a.cmd == "search":
        ids = json.loads(_get("esearch", term=a.query, retmax=str(a.max), sort="relevance", retmode="json"))["esearchresult"]["idlist"]
    else:
        ids = re.findall(r"\d+", a.pmids)
    found = fetch(ids)
    for pmid in ids:
        r = found.get(pmid)
        print(f"PMID {pmid}: not in PubMed" if r is None else f"{'RETRACTED ' if r.retracted else ''}{r}")
        if r is not None and a.cmd == "show":
            print(f"    {r.abstract or 'no abstract: open the paper'}\n")


if __name__ == "__main__":
    main()
