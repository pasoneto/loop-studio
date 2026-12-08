# Where these sounds come from

All 81 files here were trimmed, level-matched and re-encoded from two freely
licensed sources. Nothing was recorded for this project.

## Pitched instruments — 72 files

FluidR3_GM, by Frank Wen, as packaged by
[gleitz/midi-js-soundfonts](https://github.com/gleitz/midi-js-soundfonts) (MIT).

| Folder | GM program |
|---|---|
| `guitar` | acoustic guitar (nylon) |
| `sax` | alto sax |
| `violin` | violin |
| `grand` | acoustic grand piano |
| `rhodes` | electric piano 1 |
| `harpsichord` | harpsichord |
| `electric` | electric bass (finger) |
| `upright` | acoustic bass |
| `synth` | synth bass 1 |

Each folder holds only the eight pitches its track can reach, named by MIDI
number: melody 72–84, piano 60–72, bass 36–48, all C major degrees.

## Drum kits — 9 files

Google's [web-audio-samples](https://github.com/GoogleChromeLabs/web-audio-samples)
kits (Apache-2.0), via [Tonejs/audio](https://github.com/Tonejs/audio).

| Folder | Kit |
|---|---|
| `acoustic` | acoustic-kit |
| `electronic` | Techno |
| `percussion` | Bongos |

Each holds `kick.ogg`, `snare.ogg` and `hat.ogg`, one per lane of the drum track.

## What was done to them

Decoded, cut to 1.8 s (0.9 s for drums) with a short fade, mixed to mono at
32 kHz, re-encoded as Ogg Vorbis, and gain-matched so that one instrument is no
louder than another. A further per-instrument correction lives in `LEVEL` in
`index.html`, measured as RMS over the first 0.45 s of each sample, so that
choosing a timbre does not also change how loud a composition is.

The whole set is about 900 KB.
