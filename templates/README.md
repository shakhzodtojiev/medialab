# Style templates

One sample video of every style. Watch them, then name the style for a new video by its **unique name**
("lumen uslubida qilamiz"). The same names are in `studio/styles.json` and `./medialab styles <name>`.
Styles are chosen per video, by topic, on both channels (never one fixed style per channel).

## YouTube films (long, 1920x1080)

The same sample film (`youtube/sampler.json`, 16 shots of the kidney-stone film) in every DocFilm style, so the looks
can be compared side by side. Each folder also holds the film's vertical Short (`shorts/<name>.mp4`) and the
metadata (`<name>.json`). Finished videos in a style are in `~/Downloads/medialab/<title>/`. In a film: `"style": "<name>"` in shots.json (no style = golden).

| name | sample | what | best for | length | finished videos in this style | cover |
|---|---|---|---|---|---|---|
| **golden** | [golden](youtube/golden/golden.mp4) | Golden documentary | old vs modern treatment, history of a method, flagship clinic films | 108 s | Buyrak toshini lazer bilan maydalash<br>Простата аденомаси — эски ва замонавий даволаш усуллари<br>Простата аденомасини лазер билан даволаш — ХОЛЕП ва МИЛЕП | ![golden](youtube/golden/golden.jpg) |
| **lumen** | [lumen](youtube/lumen/lumen.mp4) | Lumen keynote | how a treatment works, what happens in surgery, step-by-step explainers | 108 s | — | ![lumen](youtube/lumen/lumen.jpg) |
| **notebook** | [notebook](youtube/notebook/notebook.mp4) | Doctor's notebook | myths and facts, diet and prevention, patient advice | 108 s | — | ![notebook](youtube/notebook/notebook.jpg) |
| **atlas** | [atlas](youtube/atlas/atlas.mp4) | Medical atlas | anatomy: how an organ works, how a disease develops, diagnostics | 108 s | — | ![atlas](youtube/atlas/atlas.jpg) |
| **editorial** | [editorial](youtube/editorial/editorial.mp4) | Editorial magazine | research and numbers, history and stories, news-like reports | 108 s | — | ![editorial](youtube/editorial/editorial.jpg) |

## Shorts (vertical, 1080x1920)

Each viral style's worked example (`studio/src/viral/samples.ts`); the published Short in that style is in
`~/Downloads/medialab/shorts/<title>/`. In a Short: `"style": "<name>"` in the spec.

| name | sample | what | best for | length | finished videos in this style | cover |
|---|---|---|---|---|---|---|
| **neon** | [neon](shorts/neon/neon.mp4) | Топ-3 | top-3 lists, signs and symptoms | 16 s | МИЛЕП — простата аденомасини даволашнинг 3 афзаллиги | ![neon](shorts/neon/neon.jpg) |
| **paper** | [paper](shorts/paper/paper.mp4) | Афсона ва ҳақиқат | myth, then fact | 27 s | Простата аденомаси ҳақида 3 афсона | ![paper](shorts/paper/paper.jpg) |
| **messenger** | [messenger](shorts/messenger/messenger.mp4) | Бемор сўрайди | patient questions, doctor answers | 27 s | Простата операциясидан кейин эркаклик кучи сақланадими | ![messenger](shorts/messenger/messenger.jpg) |
| **dusk** | [dusk](shorts/dusk/dusk.mp4) | Бир кун | a day with a condition, hour by hour | 23 s | Ҳар иккинчи эркакда простата аденомаси | ![dusk](shorts/dusk/dusk.jpg) |
| **hazard** | [hazard](shorts/hazard/hazard.mp4) | 3 хато | mistakes to avoid | 16 s | Простата аденомасида 3 та катта хато | ![hazard](shorts/hazard/hazard.jpg) |
| **arena** | [arena](shorts/arena/arena.mp4) | А ёки Б | A versus B comparisons | 19 s | Простата аденомаси — электр ҳалқа ёки лазер | ![arena](shorts/arena/arena.jpg) |
| **confetti** | [confetti](shorts/confetti/confetti.mp4) | Ўзингизни текширинг | self-test quizzes | 35 s | Буйрак тоши ҳақида 4 савол | ![confetti](shorts/confetti/confetti.jpg) |

## Rebuild

```bash
uv run python -m src.films.templates build                 # every sample (videos are local, gitignored)
uv run python -m src.films.templates build --only atlas    # one style
uv run python -m src.films.templates index                 # this README + the metadata
```

Samples are silent (no voice credits): timing is estimated from the narration and the channel score plays under it.
A new style gets its sample here the day it is added.
