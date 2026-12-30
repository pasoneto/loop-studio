# Loop Studio

A four-track browser sequencer built for a study on how the scope of AI
suggestions shapes the music-creation process.

Four bars, eighth-note grid, four tracks (melody, piano, bass, drums), per-track
timbre choice, tempo control, a draggable playhead, and an **AI suggestion**
button whose availability per track is the experimental manipulation. Every
action is logged, and the session ends with a two-stage rating phase: the
participant's own piece first, then a randomised set of existing pieces.

No build step, no dependencies — one self-contained `index.html` using the Web
Audio API.

## Conditions

The plain link draws each participant into one of four cells: assistance (`low`, `high`)
crossed with the source the suggestions are attributed to (`ai`, `human`). The draw and a
random id are kept in a cookie, so a reload or a later visit is the same participant in
the same cell.

For testing, a cell can be forced with URL parameters. Such a link ignores the cookie:

| Parameter | Values |
|---|---|
| `cond` | `low` (drums only), `high` (all four tracks), `solo` (no suggestions, never drawn) |
| `src` | `ai`, `human` |
| `pid` | any participant id, which also seeds every random order |

## Data

`Copy log` on the finish screen puts the full event stream and the final
composition on the clipboard as JSON. `participant` is the person and `session` the run;
`visit` holds earlier runs on the same browser and the device details. Session logs are kept outside this
repository.

---

Built for the [Centre of Excellence in Music, Mind, Body and Brain](https://www.jyu.fi/hytk/fi/laitokset/mutku/en/coe-mmbb), University of Jyväskylä.
