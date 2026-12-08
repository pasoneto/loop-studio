# Loop Studio

A four-track browser sequencer built for a study on how the scope of AI
suggestions shapes the music-creation process.

Four bars, eighth-note grid, four tracks (melody, piano, bass, drums), per-track
timbre choice, tempo control, a draggable playhead, and an **AI suggestion**
button whose availability per track is the experimental manipulation. Every
action is logged, and the session ends with a two-stage rating phase: the
participant's own piece first, then a randomised set of existing pieces.

No build step, no dependencies — one self-contained `index.html` using the Web
Audio API, plus about 900 KB of instrument samples under `assets/sounds`
(see [its NOTICE](assets/sounds/NOTICE.md) for sources and licences). If those
cannot be fetched, the page falls back to synthesised voices and says so.

## Conditions

Set with URL parameters:

| URL | AI available on |
|---|---|
| `?cond=solo` | nothing (manual) |
| `?cond=low` | drums only |
| `?cond=high` | drums, bass, piano, melody |

`?pid=` sets the participant id, which also seeds the order in which the pieces
are presented in the rating phase. Omit it and one is generated.

## Data

`Copy log` on the finish screen puts the full event stream and the final
composition on the clipboard as JSON. Session logs are kept outside this
repository.

---

Built for the [Centre of Excellence in Music, Mind, Body and Brain](https://www.jyu.fi/hytk/fi/laitokset/mutku/en/coe-mmbb), University of Jyväskylä.
