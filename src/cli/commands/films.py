"""Films rendered in Remotion: MedKit (storyboard -> MedExplainer, covers, Lambda) and article -> DocFilm drafts."""

from __future__ import annotations

import sys
from pathlib import Path


def cmd_article(args):
    """Draft a golden-style DocFilm shots.json from a clinic article (nothing is voiced or rendered)."""
    from src.films import article as art

    try:
        article = art.read_article(args.source)
        shots = art.build_shots(article, args.project, name=args.job, max_words=args.max_words, max_chapters=args.max_chapters)
        path = art.write_job(article, shots, force=args.force)
    except art.ArticleError as e:
        print(f"[article] {e}")
        sys.exit(1)
    job = shots["name"]
    chapters = sum(1 for s in shots["shots"] if s["kind"] == "chapter")
    print(f"[article] draft -> {path}")
    print(f"          {len(shots['shots'])} shots, {chapters} chapters, {art.narration_words(shots)} narration words")
    print("          Next: pick real objects for the shots (studio/src/docfilm/CATALOG.md), then")
    print(f"            uv run python -m src.films.docfilm check  {job}")
    print(f"            uv run python -m src.films.docfilm stills {job}")


def cmd_remotion(args):
    """Remotion MedKit: render a Python storyboard with the React templates (studio/src/medkit)."""
    from src.core.projects import get_project
    from src.films import remotion_medkit as mk
    from src.qa.spec_check import title_problems

    sub = getattr(args, "remotion_cmd", None)
    if sub == "icons":
        names = mk.icon_names()
        print(f"[MedKit] {len(names)} pictograms (studio/src/medkit/art/icons.tsx, preview: Still \"MedIcons\"):")
        print("  " + ", ".join(names))
    elif sub == "export":
        mk.export_job(args.storyboard, args.audio, args.name)
    elif sub == "render":
        work = mk.work_dir(args.name)
        master = not (args.draft or args.frames or args.output)
        project = get_project(args.project, "--project") if args.project or master else None
        if args.draft or args.frames:
            # previews are never finished media: they stay in data/jobs/remotion/<name>/
            out = Path(args.output) if args.output else work / ("draft.mp4" if args.draft else f"frames_{args.frames}.mp4")
            if mk.in_output_dir(out.parent):
                out = work / out.name
            mk.render_job(args.name, out, draft=args.draft, frames=args.frames, concurrency=args.concurrency,
                          composition=args.composition, project=project)
            return
        if args.output:
            final = Path(args.output)
        else:
            if bad := title_problems(args.title or ""):
                sys.exit(f"[MedKit] --title {args.title!r}: {'; '.join(bad)}")
            final = mk.default_video_output(project.film_dir(args.title))
        pending = work / (final.stem + ".qa_pending.mp4")
        cover = args.cover or (mk.cover_path(final) if mk.cover_path(final).exists() else None)
        if args.use_lambda:
            mk.render_job_lambda(args.name, pending, scale=args.scale, frames_per_lambda=args.frames_per_lambda,
                                 max_lambdas=args.max_lambdas, project=project)
        else:
            mk.render_job(args.name, pending, scale=args.scale, concurrency=args.concurrency, composition=args.composition,
                          project=project)
        report = mk.publish(pending, final, audio_source=args.audio_source, cover=cover)
        if not report["passed"]:
            sys.exit(1)
    elif sub == "lambda-deploy":
        mk.deploy_lambda_site()
    elif sub == "thumbnail":
        # one cover per film, beside it and named after it (<film>.jpg)
        if not (args.output or args.video):
            sys.exit("[MedKit] thumbnail: name the film with --video (or a file with --output)")
        cover = mk.render_thumbnail(args.output or mk.cover_path(args.video[0]), variant=args.variant, brand_name=args.brand_name, tag=args.tag)
        if args.video and not args.no_embed:
            mk.embed_cover(cover, args.video)
    elif sub == "publish":
        report = mk.publish(args.pending, args.output, audio_source=args.audio_source, cover=args.cover)
        if not report["passed"]:
            sys.exit(1)
    else:
        print("Usage: medialab remotion {icons|export|render|lambda-deploy|publish|thumbnail} ... (see docs/CLI_AND_WORKFLOWS.md, Recipe 14)")
