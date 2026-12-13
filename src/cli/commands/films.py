"""Films rendered in Remotion: MedKit (storyboard -> MedExplainer, covers, Lambda) and article -> DocFilm drafts."""

from __future__ import annotations

import sys
from pathlib import Path


def cmd_article(args):
    """Draft a golden-style DocFilm shots.json from a clinic article (nothing is voiced or rendered)."""
    from src.films import article as art

    try:
        article = art.read_article(args.source)
        shots = art.build_shots(article, name=args.job, max_words=args.max_words, max_chapters=args.max_chapters)
        flags = {k: getattr(args, k, None) for k in ("engine", "voice", "model", "speaker")}
        if any(flags.values()):  # the film's own voice, chosen at draft time
            from src.films.docfilm import DEFAULT_TTS
            from src.voice.tts.choice import VoiceChoice

            shots["tts"] = VoiceChoice.from_spec({}, DEFAULT_TTS, **flags).block()
        path = art.write_job(article, shots, force=args.force)
    except (art.ArticleError, ValueError) as e:
        print(f"[article] {e}")
        sys.exit(1)
    job = shots["name"]
    chapters = sum(1 for s in shots["shots"] if s["kind"] == "chapter")
    print(f"[article] draft -> {path}")
    print(f"          {len(shots['shots'])} shots, {chapters} chapters, {art.narration_words(shots)} narration words")
    if shots.get("tts"):
        print(f"          voice: {shots['tts']}")
    print("          Next: pick real objects for the shots (studio/src/docfilm/CATALOG.md), then")
    print(f"            uv run python -m src.films.docfilm check  {job}")
    print(f"            uv run python -m src.films.docfilm stills {job}")


def cmd_remotion(args):
    """Remotion MedKit: render a Python storyboard with the React templates (studio/src/medkit)."""
    from src.films import remotion_medkit as mk

    sub = getattr(args, "remotion_cmd", None)
    if sub == "icons":
        names = mk.icon_names()
        print(f"[MedKit] {len(names)} pictograms (studio/src/medkit/art/icons.tsx, preview: Still \"MedIcons\"):")
        print("  " + ", ".join(names))
    elif sub == "export":
        mk.export_job(args.storyboard, args.audio, args.name)
    elif sub == "render":
        work = mk.work_dir(args.name)
        if args.draft or args.frames:
            # previews are never finished media: they stay in data/jobs/remotion/<name>/
            out = Path(args.output) if args.output else work / ("draft.mp4" if args.draft else f"frames_{args.frames}.mp4")
            if mk.in_output_dir(out.parent):
                out = work / out.name
            mk.render_job(args.name, out, draft=args.draft, frames=args.frames, concurrency=args.concurrency,
                          composition=args.composition)
            return
        final = Path(args.output) if args.output else mk.default_video_output(args.name, args.title)
        pending = work / (final.stem + ".qa_pending.mp4")
        cover = args.cover or next((c for c in (mk.cover_path(final), mk.OUTPUT_DIR / "thumbnail.jpg") if c.exists()), None)
        if args.use_lambda:
            mk.render_job_lambda(args.name, pending, scale=args.scale, frames_per_lambda=args.frames_per_lambda,
                                 max_lambdas=args.max_lambdas)
        else:
            mk.render_job(args.name, pending, scale=args.scale, concurrency=args.concurrency, composition=args.composition)
        report = mk.publish(pending, final, audio_source=args.audio_source, cover=cover)
        mk.clean_output_dir()
        if not report["passed"]:
            sys.exit(1)
    elif sub == "lambda-deploy":
        mk.deploy_lambda_site()
    elif sub == "thumbnail":
        # one cover per film, named after it (<film>.jpg) when the film is given
        default = mk.cover_path(args.video[0]) if args.video and len(args.video) == 1 else mk.OUTPUT_DIR / "thumbnail.jpg"
        cover = mk.render_thumbnail(args.output or default, variant=args.variant, brand_name=args.brand_name, tag=args.tag)
        if mk.in_output_dir(cover.parent) and not args.no_embed:
            mk.embed_cover(cover, args.video)
    elif sub == "publish":
        report = mk.publish(args.pending, args.output, audio_source=args.audio_source, cover=args.cover)
        if not report["passed"]:
            sys.exit(1)
    else:
        print("Usage: medialab remotion {icons|export|render|lambda-deploy|publish|thumbnail} ... (see docs/CLI_AND_WORKFLOWS.md, Recipe 22)")
