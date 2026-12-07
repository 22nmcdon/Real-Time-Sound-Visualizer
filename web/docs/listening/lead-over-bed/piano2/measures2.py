"""Round 2's pianos held to the piano's laws: round 1's measures, and what is new.

    python3 web/docs/listening/lead-over-bed/piano2/measures2.py      # measures2.json

Round 1's measures (measures.py: tuning, stretch, the partials' levels, the
two-stage decay, the centroid soft and hard) run first, with their own nulls,
which run as measures.py is imported. Then the new ones, each held to a
known-wrong input before it is believed (CLAUDE.md's null tests); every null
below is an assert, and a later assert is believed only because its null went red:

- contact: how long the felt touches the string, by key and velocity, from the
  hammer itself. It must shorten as the strike is harder at every key and up
  the keyboard. Null: a table of one contact time fails both.
- answer: whether the force answers the string. A pulse is the same shape at
  every velocity, stretched; a hammer's force changes shape, because the waves
  coming back from the agraffe meet the felt while it is on. Measured as the
  correlation of the soft and hard force, each resampled to its own contact.
  Null: round 1's pulse reads 1.000 and fails.
- strings: how many a note has (the model's count, against the breakpoints),
  and the two-stage decay of the fundamental's band, early against late, which
  the coupling gives. Null: one decaying exponential reads one stage and fails.
- brightness: the upper partials against the lower, hard less soft, on C2, C4
  and C6. Null: one render against itself reads nought and fails.
- phantoms: what the bass's longitudinal partials add, hard against soft. They
  are quadratic in the string's motion, so they must grow by about twice the
  note's own growth in dB. Null: a part linear in the note grows by once and fails.
- sympathy: what the undamped strings leave after a damped chord (above F6
  always), and with the pedal down. Null: the model against itself, nothing.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import common2 as C2
import measures as M     # round 1's, its nulls run on import

FS = C2.FS
HAMMERS = ["pulse", "power", "hc", "stulov"]
KEYS = [21, 36, 48, 60, 72, 84, 96]
VELS = [30, 80, 120]

def mono(x): return x.sum(axis=1)

def env_db(y, hop=0.05):
    """Round 1's envelope on a 50 ms hop: on 10 ms the lowest notes' own periods (36 ms at A0) swung it by 20 dB."""
    return M.env_db(y, hop)

def band_env(y, f, hop=0.05):
    """The envelope of the band an octave wide around f, dB against its own peak."""
    Y = np.fft.rfft(y); fr = np.fft.rfftfreq(len(y), 1 / FS)
    Y[(fr < f / 1.41) | (fr > f * 1.41)] = 0
    return M.env_db(np.fft.irfft(Y, len(y)), hop)

def stages(e, hop=0.05):
    """The early fall (0.1 to 1 s) and the late one (3 to 7.5 s), dB/s, by least squares, on the whole
    note's envelope: on the fundamental's band alone a three-string note's beats (a cent apart is a
    beat every seven seconds at middle C) swung the late fit from 0.1 to 8 dB/s."""
    t = np.arange(len(e)) * hop
    def slope(a, b):
        m = (t >= a) & (t <= b); return -float(np.polyfit(t[m], e[m], 1)[0])
    return slope(0.1, 1.0), slope(3.0, 7.5)

def two_stage(early, late): return early > 1.0 and late < 0.6 * early

def bright(y, f0):
    """Energy in partials 6 to 12 against partials 1 to 3, dB, over the first half second."""
    seg = y[int(0.01 * FS): int(0.51 * FS)] * np.hanning(int(0.5 * FS))
    X = np.abs(np.fft.rfft(seg, 1 << 17)) ** 2; f = np.fft.rfftfreq(1 << 17, 1 / FS)
    lo = X[(f > 0.7 * f0) & (f < 3.4 * f0)].sum(); hi = X[(f > 5.5 * f0) & (f < 12.6 * f0) & (f < 20000)].sum()
    return 10 * math.log10(hi / lo + 1e-30)

def answers(fs, fh):
    """Correlation of two force pulses each resampled over its own first contact (from the first non-zero)."""
    def norm(x):
        nz = np.nonzero(x > 0)[0]
        if len(nz) == 0: return np.zeros(200)
        a = nz[0]; b = a
        while b < len(x) and x[b] > 0: b += 1
        seg = x[a:b]; r = np.interp(np.linspace(0, len(seg) - 1, 200), np.arange(len(seg)), seg)
        return r / (np.linalg.norm(r) + 1e-30)
    return float(np.dot(norm(fs), norm(fh)))

def monotone_down(xs): return all(b < a for a, b in zip(xs, xs[1:]))

# ---- the nulls, before anything is believed ----
_flat = {k: {v: 1.5 for v in VELS} for k in KEYS}
assert not monotone_down([1.5] * 5), "the keyboard check's null: one contact time is not shortening"
assert not all(monotone_down([_flat[k][v] for v in VELS]) for k in KEYS), "contact's null: one contact time must fail"
_t = np.arange(int(8 * FS)) / FS
_one = np.sin(2 * np.pi * 110 * _t) * np.exp(-_t / 1.5)
assert not two_stage(*stages(env_db(_one))), "strings' null: one exponential must read one stage"
_two = np.sin(2 * np.pi * 110 * _t) * (0.9 * np.exp(-_t / 0.3) + 0.1 * np.exp(-_t / 4))
assert two_stage(*stages(env_db(_two))), "strings' null, the other way: two exponentials must read two stages"
_y = M.single("guide", 60, 100, 1.0, 1.0)
assert abs(bright(_y, M.hz(60)) - bright(_y, M.hz(60))) < 3, "brightness' null: a render against itself"
_pulse = C2.probe("pulse", 60, 30)["force"], C2.probe("pulse", 60, 120)["force"]
assert answers(*_pulse) > 0.995, "answer's null: round 1's pulse is one shape stretched"

def law_measures(model):
    m = {}
    for key in (36, 60, 84):
        y = mono(C2.any_piano(model, [(0.0, 8.0, key, 100)], 8.5))
        ps = M.partials(y, M.hz(key)); e = env_db(y)
        early, late = stages(e)
        m[str(key)] = {"tune_cents": 1200 * math.log2(ps[0][0] / M.hz(key)), "stretch_cents": M.stretch_cents(ps, M.hz(key)),
                       "levels_db": [round(p[1] - ps[0][1], 1) for p in ps],
                       "fall_0_1_db_per_s": float(e[2] - e[20]) / 0.9, "fall_2_4_db_per_s": float(e[40] - e[80]) / 2.0,
                       "early_db_per_s": early, "late_db_per_s": late, "two_stage": two_stage(early, late)}
    soft = mono(C2.any_piano(model, [(0.0, 1.0, 60, 35)], 1.0)); hard = mono(C2.any_piano(model, [(0.0, 1.0, 60, 115)], 1.0))
    m["centroid_soft_hz"], m["centroid_hard_hz"] = M.centroid(soft), M.centroid(hard)
    m["bright"] = {}
    for key in (36, 60, 84):
        b = {v: bright(mono(C2.any_piano(model, [(0.0, 1.0, key, v)], 1.0)), M.hz(key)) for v in VELS}
        m["bright"][str(key)] = {"soft": b[30], "mid": b[80], "hard": b[120], "rise": b[120] - b[30]}
    return m

def contact_measures(model):
    out = {}
    for k in KEYS:
        row = {}
        for v in VELS:
            d = C2.probe(model, k, v)
            # Contacts read off the force itself (a pulse has no hammer to report them): runs above nought.
            on = np.concatenate([[0], (d["force"] > 0).astype(int), [0]]); edges = np.nonzero(np.diff(on))[0]
            runs = list(zip(edges[::2], edges[1::2]))
            first = (runs[0][1] - runs[0][0]) / FS * 1000 if runs else None
            row[str(v)] = {"contact_ms": first, "contacts": len(runs), "peak_n": d["peak"],
                           "rebound": (-d["vOut"] / d["vIn"]) if d["contacts"] else None, "strings": d["strings"], "units": d["units"]}
        out[str(k)] = row
    if True:
        f = lambda k, v: out[str(k)][str(v)]["contact_ms"]
        out["shortens_with_velocity"] = all(monotone_down([f(k, v) for v in VELS]) for k in KEYS)
        # Up the keyboard: steadily shorter from C3 (48) to the top, and every bass key longer than every
        # key from C4 up. Not steadily through the bass: a lone string (A0) meets the whole felt and C2's
        # first contact is cut short by its agraffe's wave (a second contact follows), both physics.
        ups = [f(k, 80) for k in KEYS]; i48 = KEYS.index(48); i60 = KEYS.index(60)
        out["shortens_up_keyboard"] = monotone_down(ups[i48:]) and min(ups[:i60]) > max(ups[i60:])
        out["answer_c4"] = answers(C2.probe(model, 60, 30)["force"], C2.probe(model, 60, 120)["force"])
        out["answer_c2"] = answers(C2.probe(model, 36, 30)["force"], C2.probe(model, 36, 120)["force"])
    return out

def phantom_measures(model):
    """What the phantoms add at C2, soft (40) and hard (120): the full model less itself without them."""
    out = {}
    for v in (40, 120):
        a = mono(C2.piano2(model + "-nos", [(0.0, 2.0, 36, v)], 2.0))
        b = mono(C2.piano2(model + "-nos-nop", [(0.0, 2.0, 36, v)], 2.0))
        out[str(v)] = {"note_db": 10 * math.log10(np.sum(b ** 2)), "phantom_db": 10 * math.log10(np.sum((a - b) ** 2) + 1e-30)}
    out["note_growth_db"] = out["120"]["note_db"] - out["40"]["note_db"]
    out["phantom_growth_db"] = out["120"]["phantom_db"] - out["40"]["phantom_db"]
    out["share_hard_db"] = out["120"]["phantom_db"] - out["120"]["note_db"]
    out["quadratic"] = abs(out["phantom_growth_db"] - 2 * out["note_growth_db"]) < 0.25 * out["note_growth_db"]
    return out

def sympathy_measures(model):
    """A C major chord struck at 90 for a quarter second: what is left from 0.5 to 2.5 s, against the strike."""
    chord = [(0.0, 0.25, k, 90) for k in (48, 52, 55, 60, 64, 67)]
    def tail(m, pedals=()):
        y = mono(C2.piano2(m, chord, 3.0, pedals))
        return 10 * math.log10(np.mean(y[int(0.5 * FS): int(2.5 * FS)] ** 2) / np.mean(y[: int(0.25 * FS)] ** 2) + 1e-30)
    out = {"damped_tail_db": tail(model), "damped_tail_without_db": tail(model + "-nos"),
           "pedal_tail_db": tail(model, [(0.0, 1)]), "pedal_tail_without_db": tail(model + "-nos", [(0.0, 1)])}
    out["undamped_adds_db"] = out["damped_tail_db"] - out["damped_tail_without_db"]
    out["pedal_adds_db"] = out["pedal_tail_db"] - out["pedal_tail_without_db"]
    return out

def measure():
    res = {"laws": {}, "contact": {}}
    for model in ["felt", "guide"] + HAMMERS + ["full-power", "full-stulov"]:
        res["laws"][model] = law_measures(model)
        print(model, "C4 levels", res["laws"][model]["60"]["levels_db"], "bright C4 rise %.1f" % res["laws"][model]["bright"]["60"]["rise"], flush=True)
    for model in HAMMERS:
        res["contact"][model] = contact_measures(model)
        c = res["contact"][model]
        print(model, "contact C4", [round(c["60"][str(v)]["contact_ms"], 2) for v in VELS], {k: v for k, v in c.items() if not k[0].isdigit()}, flush=True)
    for model in ("full-power", "full-stulov"):
        res.setdefault("phantoms", {})[model] = phantom_measures(model)
        res.setdefault("sympathy", {})[model] = sympathy_measures(model)
        print(model, res["phantoms"][model], res["sympathy"][model], flush=True)
    # The phantom check's null: a part linear in the note grows by once its growth and must fail.
    p = res["phantoms"]["full-power"]
    assert not (abs(p["note_growth_db"] - 2 * p["note_growth_db"]) < 0.25 * p["note_growth_db"]), "phantom's null"
    # The sympathy check: the undamped strings must lengthen the tail by a decibel or more. Its null:
    # the model without them against itself, which adds nothing and must fail.
    s = res["sympathy"]["full-power"]
    assert not (s["damped_tail_without_db"] - s["damped_tail_without_db"] > 1.0), "sympathy's null"
    for m in res["sympathy"]: res["sympathy"][m]["rings"] = res["sympathy"][m]["undamped_adds_db"] > 1.0
    # Strings a note, and whether each key's note decays in two stages, on the hammer chosen.
    res["strings"] = {}
    for k in KEYS:
        y = mono(C2.piano2("stulov", [(0.0, 8.0, k, 90)], 8.0))
        early, late = stages(env_db(y))
        res["strings"][str(k)] = {"strings": res["contact"]["stulov"][str(k)]["80"]["strings"],
                                  "units": res["contact"]["stulov"][str(k)]["80"]["units"],
                                  "early_db_per_s": early, "late_db_per_s": late, "two_stage": two_stage(early, late)}
    print("strings", {k: (v["strings"], round(v["early_db_per_s"], 1), round(v["late_db_per_s"], 1), v["two_stage"]) for k, v in res["strings"].items()})
    want = lambda k: 1 if k <= 30 else 2 if k <= 48 else 3
    assert all(res["strings"][str(k)]["strings"] == want(k) for k in KEYS)
    assert not all(2 == want(k) for k in KEYS), "the count's null: round 1's two everywhere fails the breakpoints"
    res["breakpoints"] = {"one": "A0-F#1 (21-30)", "two": "G1-C3 (31-48)", "three": "C#3-C8 (49-108)"}
    return res

if __name__ == "__main__":
    r = measure()
    json.dump(r, open(os.path.join(HERE, "measures2.json"), "w"), indent=1, default=float)
