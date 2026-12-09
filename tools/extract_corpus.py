"""Read score MIDI off the notated tick grid and emit Loop Studio training rows.

Each row is one 4-bar window: four chords (scale degree of the triad root) plus
three 32-step voices in symbols 0-6 (scale degrees) and 7 (rest).
"""
import collections, glob, json, os, sys
import mido

REST = 7
MAJOR = [0, 2, 4, 5, 7, 9, 11]
PC2DEG = {p: i for i, p in enumerate(MAJOR)}
KS = [6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]
TRIADS = [[(d + k) % 7 for k in (0, 2, 4)] for d in range(7)]   # diatonic triads, in degrees


def notes_of(path):
    """(start_tick, pitch, dur_tick) for every note, plus ticks per beat; None if unusable."""
    try:
        mid = mido.MidiFile(path)
    except Exception:
        return None
    tpb = mid.ticks_per_beat
    if not tpb or tpb < 24:
        return None
    on, out, num = {}, [], 4
    for tr in mid.tracks:
        t = 0
        for msg in tr:
            t += msg.time
            if msg.type == "time_signature":
                num = msg.numerator
                if (msg.numerator, msg.denominator) != (4, 4):
                    return None                      # 4/4 only: bars must be 8 eighths
            elif msg.type == "note_on" and msg.velocity > 0:
                on.setdefault(msg.note, []).append(t)
            elif msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0):
                if on.get(msg.note):
                    s = on[msg.note].pop(0)
                    if t > s:
                        out.append((s, msg.note, t - s))
    return (out, tpb) if len(out) >= 60 else None


def tonic_of(notes):
    w = [0.0] * 12
    for _, p, d in notes:
        w[p % 12] += d
    best, bi = -9e9, 0
    for t in range(12):
        prof = [KS[(i - t) % 12] for i in range(12)]
        mw, mp = sum(w) / 12, sum(prof) / 12
        num = sum((w[i] - mw) * (prof[i] - mp) for i in range(12))
        den = (sum((w[i] - mw) ** 2 for i in range(12)) * sum((p - mp) ** 2 for p in prof)) ** .5
        r = num / den if den else 0
        if r > best:
            best, bi = r, t
    diatonic = sum(d for _, p, d in notes if (p - bi) % 12 in MAJOR)
    return bi, diatonic / max(sum(d for _, _, d in notes), 1e-9)


def rows_from(path):
    got = notes_of(path)
    if not got:
        return []
    notes, tpb = got
    tonic, dia = tonic_of(notes)
    if dia < 0.85:                                   # minor or heavily chromatic: skip
        return []
    step = tpb // 2                                  # one eighth note
    if step < 12:
        return []

    onsets = collections.defaultdict(list)           # grid step -> [(pitch, dur)]
    weight = collections.defaultdict(float)          # grid step -> {degree: duration}
    bar_pc = collections.defaultdict(lambda: collections.defaultdict(float))
    for s, p, d in notes:
        if s % step > step * 0.15:                   # off the eighth grid: ignore
            continue
        g = s // step
        deg_pc = (p - tonic) % 12
        if deg_pc not in PC2DEG:
            continue
        onsets[g].append((p, PC2DEG[deg_pc]))
        bar_pc[g // 8][PC2DEG[deg_pc]] += d

    if not onsets:
        return []
    last = max(onsets)
    rows = []
    for start_bar in range(0, (last // 8) - 3, 4):   # non-overlapping 4-bar windows
        g0 = start_bar * 8
        chords = []
        for b in range(4):
            w = bar_pc.get(start_bar + b, {})
            if not w:
                break
            chords.append(max(range(7), key=lambda r: sum(w.get(k, 0.0) for k in TRIADS[r])))
        if len(chords) != 4:
            continue

        voices = {"melody": [], "piano": [], "bass": []}
        filled = 0
        for s in range(32):
            here = sorted(onsets.get(g0 + s, []))
            if not here:
                for v in voices:
                    voices[v].append(REST)
                continue
            filled += 1
            voices["bass"].append(here[0][1])
            voices["melody"].append(here[-1][1])
            voices["piano"].append(here[len(here) // 2][1])
        if filled < 10:
            continue
        rows.append({"chords": chords, **voices})
    return rows


if __name__ == "__main__":
    files = sorted(glob.glob(os.path.join(sys.argv[1], "*", "*", "*.mid")))
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else len(files)
    allrows, used = [], 0
    for i, f in enumerate(files[:limit]):
        r = rows_from(f)
        if r:
            used += 1
            allrows.extend(r)
        if (i + 1) % 250 == 0:
            print("  %d/%d files, %d windows" % (i + 1, limit, len(allrows)), flush=True)
    json.dump(allrows, open(sys.argv[2], "w"))
    print("files read: %d, usable: %d, windows: %d" % (min(limit, len(files)), used, len(allrows)))
