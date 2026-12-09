"""Count transitions, then generate Loop Studio patterns against one chord progression."""
import collections, json, random, sys

REST = 7
TRACKS = ["melody", "piano", "bass"]
ROMAN = ["I", "ii", "iii", "IV", "V", "vi", "vii"]
TRIADS = [[(d + k) % 7 for k in (0, 2, 4)] for d in range(7)]

rows = json.load(open(sys.argv[1]))

# ---- counting -------------------------------------------------------------
chord_ct = collections.defaultdict(collections.Counter)      # (prev, bar) -> chord
full     = {t: collections.defaultdict(collections.Counter) for t in TRACKS}  # (chord,pos,prev)
mid      = {t: collections.defaultdict(collections.Counter) for t in TRACKS}  # (pos,prev)
low      = {t: collections.defaultdict(collections.Counter) for t in TRACKS}  # (prev,)
uni      = {t: collections.Counter() for t in TRACKS}

for r in rows:
    prev_c = "S"
    for b, c in enumerate(r["chords"]):
        chord_ct[(prev_c, b)][c] += 1
        prev_c = c
    for t in TRACKS:
        seq, prev = r[t], REST
        for s, sym in enumerate(seq):
            ch, pos = r["chords"][s // 8], s % 8
            full[t][(ch, pos, prev)][sym] += 1
            mid[t][(pos, prev)][sym] += 1
            low[t][(prev,)][sym] += 1
            uni[t][sym] += 1
            prev = sym

def pick(rng, counters, allowed=None):
    """first counter with enough mass wins; backoff order is caller's"""
    for c in counters:
        if not c:
            continue
        items = [(k, v) for k, v in c.items() if allowed is None or k in allowed]
        tot = sum(v for _, v in items)
        if tot >= 4:
            x = rng.random() * tot
            for k, v in items:
                x -= v
                if x <= 0:
                    return k
    return rng.choice(sorted(allowed)) if allowed else REST

def gen_chords(rng):
    out, prev = [], "S"
    for b in range(4):
        c = pick(rng, [chord_ct[(prev, b)], chord_ct[(prev, 0)]])
        out.append(c); prev = c
    return out

# How hard each track is pulled onto the chord. The counts alone do not carry this:
# folding every voice into one octave throws away register, which is most of what made
# the corpus bass a bass. So the harmony is imposed where it is heard — on the beat.
PULL = {"melody": {0: 2.5, 4: 2.0}, "piano": {0: 3.0, 4: 2.5}, "bass": {0: 8.0, 4: 5.0}}

def gen_voice(t, chords, rng, rest_bias=1.0):
    seq, prev = [], REST
    for s in range(32):
        ch, pos = chords[s // 8], s % 8
        c = collections.Counter(full[t][(ch, pos, prev)])
        if sum(c.values()) < 4:
            c = collections.Counter(mid[t][(pos, prev)])
        if sum(c.values()) < 4:
            c = collections.Counter(low[t][(prev,)])
        if sum(c.values()) < 4:
            c = collections.Counter(uni[t])
        if rest_bias != 1.0 and c[REST]:
            c[REST] = max(1, int(c[REST] * rest_bias))
        f = PULL[t].get(pos, 1.0)
        if f > 1.0:
            tones = TRIADS[ch]
            c = collections.Counter({k: v * (f if k in tones else 1.0) for k, v in c.items()})
        if t == "bass" and pos == 0 and s > 0:
            c = collections.Counter({chords[s // 8]: 1})      # root under every bar
        tot = sum(c.values()); x = rng.random() * tot
        sym = REST
        for k, v in c.items():
            x -= v
            if x <= 0:
                sym = k; break
        seq.append(sym); prev = sym
    return seq

def to_grid(seq, chords, base_row, octave_ok=True):
    """degrees 0-6 -> grid rows 0-7. Degree 0 can sit low or an octave up, whichever is
       the smaller leap — but never for the bass, which stays where a bass belongs."""
    notes, last = [], base_row
    for s, sym in enumerate(seq):
        if sym == REST:
            continue
        row = sym if sym != 0 else (0 if (not octave_ok or abs(0 - last) <= abs(7 - last)) else 7)
        notes.append([s, row]); last = row
    return notes

def cadence(notes, chords):
    """land the last note on a tone of the final chord, root preferred"""
    if not notes:
        return notes
    tones = TRIADS[chords[3]]
    s, row = notes[-1]
    deg = 0 if row == 7 else row
    if deg not in tones:
        want = min(tones, key=lambda d: abs(d - deg))
        notes[-1] = [s, want if want != 0 else (7 if row == 7 else 0)]
    return notes

def generate(seed, chords):
    rng = random.Random(seed)
    out = {}
    for t, bias, base in (("melody", 1.6, 4), ("piano", 1.7, 2), ("bass", 3.2, 0)):
        seq = gen_voice(t, chords, rng, bias)
        if t == "bass":
            seq[0] = chords[0]                                # and under the first bar
        if t == "melody" and rng.random() < 0.5:
            seq[16:24] = seq[0:8]                 # bar 3 answers bar 1
        out[t] = cadence(to_grid(seq, chords, base, t != "bass"), chords)
    return out

LIMITS = {"melody": (6, 17), "piano": (6, 17), "bass": (3, 12)}

def ok(t, notes):
    n = len(notes)
    lo, hi = LIMITS[t]
    if not (lo <= n <= hi):
        return False
    rows = [r for _, r in notes]
    if len(set(rows)) < 3:
        return False
    if max(collections.Counter(rows).values()) > 0.6 * n:
        return False
    return True

def spread(cands, k):
    """greedy: keep the one most unlike everything kept so far"""
    def vec(notes):
        v = [-1] * 32
        for s, r in notes:
            v[s] = r
        return v
    kept = [cands[0]]
    while len(kept) < k and len(kept) < len(cands):
        best, bd = None, -1
        for c in cands:
            if c in kept:
                continue
            d = min(sum(1 for a, b in zip(vec(c), vec(x)) if a != b) for x in kept)
            if d > bd:
                best, bd = c, d
        kept.append(best)
    return kept

if __name__ == "__main__":
    print("windows: %d\n" % len(rows))
    dist = collections.Counter()
    for r in rows:
        dist[tuple(r["chords"])] += 1
    print("most common 4-bar progressions in the corpus:")
    for prog, n in dist.most_common(6):
        print("   %-22s %d" % (" ".join(ROMAN[c] for c in prog), n))

    # The chain's own favourite progression is "I I I I": bar-level chord estimation on
    # dense keyboard writing keeps landing on the tonic. So take the corpus mode among
    # progressions that start on I and actually move, which is an empirical choice too.
    moving = [(p, n) for p, n in dist.most_common()
              if p[0] == 0 and len(set(p)) > 1 and p[-1] in (0, 4, 3, 5)]
    prog = list(moving[0][0])
    print("\nprogression for the bank (corpus mode among those that move): %s  [%d windows]\n"
          % (" ".join(ROMAN[c] for c in prog), moving[0][1]))

    pools = {t: [] for t in TRACKS}
    for seed in range(40000):
        g = generate(seed, prog)
        for t in TRACKS:
            if ok(t, g[t]) and g[t] not in pools[t]:
                pools[t].append(g[t])
    bank = {}
    for t in TRACKS:
        print("%-7s %d candidates passed screening" % (t, len(pools[t])))
        # take from sparse, middling and busy in turn, so the bank is not all one density
        pool = sorted(pools[t], key=len)
        n = len(pool)
        bands = [pool[:n // 3], pool[n // 3: 2 * n // 3], pool[2 * n // 3:]]
        bank[t] = spread(bands[0], 3) + spread(bands[1], 3) + spread(bands[2], 4)
        if len(bank[t]) < 10:                       # a thin band: top up from the rest
            rest = [c for c in pool if c not in bank[t]]
            bank[t] += spread(rest, 10 - len(bank[t])) if rest else []
        print("        note counts: %s" % sorted(len(x) for x in bank[t]))
    for t in TRACKS:
        print("\n  %s, first three:" % t)
        for notes in bank[t][:3]:
            print("    " + str(notes))
    json.dump({"progression": prog, "bank": bank},
              open(sys.argv[2], "w"), separators=(",", ":"))
    print("\nwritten to", sys.argv[2])
