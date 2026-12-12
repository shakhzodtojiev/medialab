"""Uzbek TTS hard-word lexicon and related text checks."""


def test_hard_word_lexicon_flags_known_failures(tmp_path, monkeypatch):
    import json

    import src.voice.tts_lexicon as lx

    lex = tmp_path / "lex.json"
    lex.write_text(json.dumps({"words": {
        "kateteri": {"fail_rate": 0.89, "attempts": 27, "heard": ["kateri"], "suggestion": "naycha"},
        "siydik": {"fail_rate": 0.15, "attempts": 134, "heard": [], "suggestion": ""},
    }}), encoding="utf-8")
    monkeypatch.setattr(lx, "load_lexicon", lambda path=str(lex): json.loads(lex.read_text())["words"])
    hits = lx.find_hard_words("So'ng siydik kateteri qo'yiladi.")
    assert [h.word for h in hits] == ["kateteri"]  # 'siydik' is below the 40 % fail threshold
    assert hits[0].suggestion == "naycha"


