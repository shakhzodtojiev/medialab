"""Sources are checked against PubMed's own records (src/qa/source_check.py); here with records written by hand, offline."""
import json

import pytest

from src.qa import source_check as sc

BORGHI = """
PMID- 8583588
DP  - 1996 Mar
TI  - Urinary volume, water and recurrences in idiopathic calcium nephrolithiasis: a 
      5-year randomized prospective study.
AB  - We studied 101 controls and 199 patients. Recurrences were noted within 5 years
      in 12 of 99 group 1 patients and in 27 of 100 group 2 patients; 1,057 +/- 238 ml.
AU  - Borghi L
AU  - Meschi T
PT  - Randomized Controlled Trial
TA  - J Urol
JT  - The Journal of urology
"""
WAKEFIELD = """
PMID- 9500320
DP  - 1998 Feb 28
TI  - Ileal-lymphoid-nodular hyperplasia, non-specific colitis, and pervasive developmental disorder in children.
AU  - Wakefield AJ
PT  - Journal Article
PT  - Retracted Publication
TA  - Lancet
"""
GOOD = ("Borghi L. et al. Urinary volume, water and recurrences in idiopathic calcium nephrolithiasis: a 5-year randomized "
        "prospective study. J Urol 1996. PMID 8583588")


@pytest.fixture
def pubmed(monkeypatch):
    asked = []
    monkeypatch.setattr(sc, "_get", lambda tool, **q: asked.append((tool, q)) or BORGHI + WAKEFIELD)
    return asked


def problems(text: str) -> str:
    return "\n".join(sc.citation_problems(text, sc.records(BORGHI + WAKEFIELD)))


def test_a_record_is_read_with_its_folded_lines():
    r = sc.records(BORGHI + WAKEFIELD)["8583588"]
    assert r.title.endswith("nephrolithiasis: a 5-year randomized prospective study.") and r.year == "1996"
    assert r.authors == ["Borghi L", "Meschi T"] and r.kinds == ["Randomized Controlled Trial"] and "27 of 100" in r.abstract


def test_a_true_citation_passes():
    assert problems(GOOD) == ""
    assert problems("Borghi, Meschi, Amato et al., J Urol 1996;155:839 — PMID 8583588") == ""


@pytest.mark.parametrize("text, says", [
    (GOOD.replace("8583588", "8583580"), "not in PubMed"),
    (GOOD.replace("1996", "2006"), "1996"),
    (GOOD.replace("Borghi L.", "Curhan G."), "Borghi"),
    ("Borghi L. et al. Coffee consumption and health in older men and women. J Urol 1996. PMID 8583588", "title"),
    ("Wakefield A. J. Lancet 1998. PMID 9500320", "retracted"),
])
def test_a_wrong_citation_is_named(text, says):
    assert says in problems(text)


def test_numbers_of_a_fact_that_the_abstract_lacks_are_listed():
    abstract = sc.records(BORGHI)["8583588"].abstract
    assert sc.unseen_numbers("199 bemor, 5 yil: 99 dan 12, 100 dan 27; 1 057 ml", abstract) == []
    assert sc.unseen_numbers("qaytalanish 12,5 % ga kamaydi, 199 bemor", abstract) == ["12.5"]
    assert sc.unseen_numbers("RR 0,85", "relative risk 0·85") == []       # the Lancet's decimal point


def test_the_papers_year_and_number_are_not_missing_numbers(tmp_path, pubmed, capsys):
    (tmp_path / "shots.json").write_text("{}", encoding="utf-8")
    (tmp_path / "RESEARCH.md").write_text("| F1 | 1996 yil, 199 bemor (PMID 8583588) | Borghi, J Urol 1996 — PMID 8583588 |\n", encoding="utf-8")
    assert sc.check(tmp_path / "shots.json") == 0
    assert "[read]" not in capsys.readouterr().out


def test_several_videos_are_checked_in_one_request(tmp_path, pubmed, capsys):
    for name, source in (("one", GOOD), ("two", "Wakefield A. J. Lancet 1998. PMID 9500320")):
        (tmp_path / name).mkdir()
        (tmp_path / name / "shots.json").write_text(json.dumps({"sources": [source]}), encoding="utf-8")
    assert sc.check(tmp_path / "one" / "shots.json", tmp_path / "two" / "shots.json") == 1
    out = capsys.readouterr().out
    assert len(pubmed) == 1 and "two" in out and "one sources" not in out


def test_a_job_is_checked_in_one_request(tmp_path, pubmed, capsys):
    (tmp_path / "shots.json").write_text(json.dumps({"sources": [GOOD, "FDA. https://www.fda.gov/x"]}), encoding="utf-8")
    (tmp_path / "RESEARCH.md").write_text("| № | Fakt | Manba |\n|---|---|---|\n| F1 | 199 bemor, 40 % kam | Borghi, J Urol 1996 — PMID 8583588 |\n",
                                          encoding="utf-8")
    assert sc.check(tmp_path / "shots.json") == 0
    out = capsys.readouterr().out
    assert len(pubmed) == 1 and pubmed[0][1]["id"] == "8583588"
    assert "F1" in out and "40" in out and "https://www.fda.gov/x" in out


def test_a_retracted_paper_fails_the_job(tmp_path, pubmed, capsys):
    (tmp_path / "shots.json").write_text(json.dumps({"sources": ["Wakefield A. J. Lancet 1998. PMID 9500320"]}), encoding="utf-8")
    assert sc.check(tmp_path / "shots.json") == 1
    assert "retracted" in capsys.readouterr().out


def test_no_answer_is_never_a_pass(tmp_path, monkeypatch, capsys):
    def down(tool, **q):
        raise OSError("offline")
    monkeypatch.setattr(sc, "_get", down)
    (tmp_path / "shots.json").write_text(json.dumps({"sources": [GOOD]}), encoding="utf-8")
    assert sc.check(tmp_path / "shots.json") == 1
    assert "not checked" in capsys.readouterr().out
