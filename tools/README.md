# How the suggestion bank is made

The melody, piano and bass banks in `../index.html` are generated. These two scripts
are the whole method; the drum bank is still hand-written.

```bash
# 1. read the score corpus off its notated tick grid
python extract_corpus.py <dir of score MIDI> rows.json

# 2. count transitions, generate, screen, keep ten per track
python train_bank.py rows.json bank.json
```

Needs `mido` for step 1. Step 2 is standard library only.

## What step 1 keeps

A file is used only if it is in 4/4, reads as major, and has at least 85% of its note
duration inside that major scale — so minor and heavily chromatic music is dropped
rather than mangled. Notes are placed on the eighth-note grid from the file's own
`ticks_per_beat`, not from wall-clock seconds, so tempo markings cannot shift them.

Each 4-bar window becomes four chords (the best-fitting diatonic triad per bar, by
duration-weighted pitch class) and three 32-step voices: highest onset per step for
melody, lowest for bass, median for piano. Symbols are scale degrees 0–6, or 7 for rest.

On the DCML and humdrum corpora: 938 of 1963 files usable, 13,410 windows.

## What step 2 does

Counts `(chord, position in bar, previous degree) -> next degree`, with backoff to
`(position, previous)`, then `(previous)`, then the unigram, whenever a context has
fewer than four observations.

Generation then imposes what the counts cannot carry. Folding every voice into one
octave throws away register, which is most of what made the corpus bass a bass — so
the harmony is put back where it is heard: chord tones are weighted up on strong
beats, and the bass takes the chord root under every bar. Half of melodies answer
bar 1 with bar 3, since a two-step memory cannot repeat a motif on its own.

Every line is generated against a single progression. A participant can take a
suggestion on one track and not another, so any two lines drawn from this bank have
to agree with each other, which only holds if they share one harmonic plan.

40,000 candidates are screened on note count, number of distinct degrees and the
share taken by the commonest one. Survivors are split into three density bands and
the most dissimilar are kept from each, so the bank is not all one texture.

## What it cannot do

The chain has a two-step memory. It produces locally plausible lines with no
long-range shape, which is why the bar-1/bar-3 answer and the cadence are templates
rather than something the model learned.
