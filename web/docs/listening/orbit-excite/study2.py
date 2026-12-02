"""The Orbit exciter study, round 2 (2 Dec): gentle, tuned bursts, levels held to the onset.

    python3 web/docs/listening/orbit-excite/diag.py      round 1's onsets diagnosed: diag.json
    python3 web/docs/listening/orbit-excite/study2.py    render, measure: results2.json, audio2/
    python3 web/docs/listening/orbit-excite/page2.py     the page, round2.html

Round 1's blind round overturned its recommendation: the owner kept the
Strike and no burst at all, and heard the rest cut or peak at the onset.
Round 2 builds on what was liked - the Strike's shape, a burst quiet on most
notes - with the faults the diagnosis found taken out (excite2.h lists them).

The level of each candidate is not a guess and not a loudness: it is the
largest at which the onset stays within MARGIN dB of today's Orbit, in crest
(peak over RMS, each note-on's first 50 ms) and in peak, on every phrase of
the calibration set - the blind round's four and the sine played soft to
loud, so a velocity-following burst is held at its loudest note. A burst
adds linearly to what the modes hear, so two renders, at nought and at a
level of one, give the onset at any level without rendering it.

Then Orbit's trim counts the burst (excite2::trimBy): its k grows by a
constant fitted so the phrases are as loud as today's Orbit, as Orbit's own
trim was fitted, and every clip in a row is played at one gain, the none
clip's (-20 dB RMS over its phrase, peaks under -1 dB, round 1's gain_for):
nothing is matched clip by clip, so what a burst adds is heard as a build
would add it. Round 1 matched each clip alone, which turned a burst clip's
whole phrase down to pay for its onset, the "cut" the owner heard.
"""
import json, os, shutil, subprocess, sys, time, wave
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C
import build2
import study as S

C.RENDER.update(build2.build())
AUDIO = os.path.join(HERE, "audio2")
FS = C.FS
MARGIN = 2.0      # dB over today's Orbit, in onset crest and in onset peak
WIN = 0.050       # the onset window
BITRATE = "128k"  # round 1's 64 kb/s added -17 to -20 dB of error to a burst's first 50 ms (diag.json)

# ---------------------------------------------------------------- the phrases: round 1's blind three, and one for a mallet
def mallet():
    """A slow tune on the glass pluck, every note from silence: 1.5 s apart, held 0.4 s."""
    notes = [(76, 72), (79, 96), (74, 60), (72, 84), (81, 110), (76, 66), (72, 90)]
    return [(0.2 + i * 1.5, 0.6 + i * 1.5, n, v) for i, (n, v) in enumerate(notes)], 0.2 + len(notes) * 1.5
S.PHRASE["mallet"] = mallet
S.PHRASE_NAME["mallet"] = "a slow tune, each note from silence, at different strengths"
ROWS = [("sine", "melody", 55, 50), ("felt", "chords", 55, 50), ("softpad", "held", 85, 75), ("glass", "mallet", 55, 50)]
CAL = ROWS + [("sine", "dynamics", 55, 50)]

# ---------------------------------------------------------------- the candidates
def strike(fall, vel=False):
    return dict(PROTO2_EXC="strike", PROTO2_RISE=2, PROTO2_FALL=fall, **({"PROTO2_VEL": 2} if vel else {}))
CAND = {
    "none": ("No burst: Orbit as it is", "today's Orbit, the reference", None),
    "s25": ("Strike, 25 ms", "the note's first eight harmonics, turned as the voice turns, rising over 2 ms and falling away over 25 ms, a fixed share of the note", strike(25)),
    "s60": ("Strike, 60 ms", "the same, falling over 60 ms", strike(60)),
    "s150": ("Strike, 150 ms", "the same, falling over 150 ms", strike(150)),
    "v25": ("Strike by velocity, 25 ms", "the 25 ms Strike, its share of the note growing with the velocity squared: full at 127, two fifths at 80", strike(25, True)),
    "v60": ("Strike by velocity, 60 ms", "the 60 ms Strike by velocity", strike(60, True)),
    "v150": ("Strike by velocity, 150 ms", "the 150 ms Strike by velocity", strike(150, True)),
    "soft": ("Soft turning noise", "round 1's turning noise, band-limited to the modes' region (0.7 to 8.5 times the note) and rising over 15 ms, falling over 60 ms: noise without its suddenness", dict(PROTO2_EXC="soft", PROTO2_RISE=15, PROTO2_FALL=60)),
}
ORDER = list(CAND)
# Round 1's four, with excite2.h's fixes and nothing else changed, at round 1's own level rule.
FIXED = {"click": dict(PROTO2_EXC="click"), "noise": dict(PROTO2_EXC="noise"), "strike": dict(PROTO2_EXC="strike", PROTO2_RISE=2, PROTO2_FALL=25),
         "turn": dict(PROTO2_EXC="turn")}
RECOMMEND = "v60"
LEVEL, TRIMB, FIXLEVEL = {}, {}, {}

def env_of(kind, level=None, trim=True, knob=None):
    if kind == "none": return None
    base = dict(CAND[kind][2]) if kind in CAND else dict(FIXED[kind.split(":")[1]])
    base["PROTO2_LEVEL"] = LEVEL[kind] if level is None else level
    if trim and kind in TRIMB: base["PROTO2_TRIMB"] = TRIMB[kind]
    if knob is not None: base["PROTO2_KNOB"] = knob
    return base

def render(row, env):
    snd, phr, ring, col = row
    L, end = S.script(snd, phr, ring, col)
    return C.render(L, "proto2" if env else "stock", env), end

# ---------------------------------------------------------------- the onset's measures
def onsets(phrase):
    ev, _ = S.PHRASE[phrase]()
    return sorted({round(a, 4) for a, b, n, v in ev})

def onset(x, ts, win=WIN):
    """Over every note-on's first `win` seconds: the largest peak and the largest crest (peak over the window's RMS), dB."""
    pk, cr = 0, -99
    for t in ts:
        seg = x[int(t * FS):int((t + win) * FS)]
        p = np.abs(seg).max(); r = np.sqrt(np.mean(seg ** 2))
        pk = max(pk, p); cr = max(cr, 20 * np.log10(p / max(r, 1e-12)))
    return 20 * np.log10(max(pk, 1e-12)), cr

def step_db(x, ts):
    return 20 * np.log10(max(max(np.abs(np.diff(x[int(t * FS) - 2:int((t + WIN) * FS)], axis=0)).max() for t in ts), 1e-12))

def calibrate(kind):
    """The largest level whose onset is within MARGIN of today's Orbit on every row of CAL (no trim: it only lowers both)."""
    best = 1e9
    for row in CAL:
        x0, _ = render(row, None)
        x1, _ = render(row, env_of(kind, level=1.0, trim=False))
        d = x1 - x0
        ts = onsets(row[1])
        p0, c0 = onset(x0, ts)
        lo, hi = 0.0, 4.0
        for _ in range(40):
            mid = (lo + hi) / 2
            p, c = onset(x0 + mid * d, ts)
            if p <= p0 + MARGIN and c <= c0 + MARGIN: lo = mid
            else: hi = mid
        best = min(best, lo)
    return round(best, 5)

def orbit_from(ring, colour):
    """orbit.h's orbitFrom, its amount and trim k only."""
    r, c = ring / 100, colour / 100
    amount = 1.5 * r * np.sqrt(r)
    h = 0.5 * (2 * c - 1); wc, ww = 0.75 + h / 2, 0.75 - h / 2
    s = of = 0
    for k in range(1, 9):
        d = np.log2(k) - (4 * c - 0.5)
        wk = 0.2 + 0.8 * np.exp(-d * d / (2 * 0.64))
        s += wk * (wc + ww) / 2 / k ** 4; of += 1 / k ** 4
    return amount, 0.7 * s / of

TRIM_ROWS = [("sine", "melody", 55, 50), ("felt", "chords", 55, 50), ("glass", "mallet", 55, 50), ("sine", "dynamics", 55, 50)]
def fit_trim(kind):
    """The trim's count of the burst: the static factor that brings the phrases (Ring 55, Colour 50) back to today's loudness, on average."""
    over = []
    for row in TRIM_ROWS:
        x0, end = render(row, None); x, _ = render(row, env_of(kind, trim=False))
        over.append(C.loud(x, 0.2, end) - C.loud(x0, 0.2, end))
    tb = 10 ** (-np.mean(over) / 20)
    a, k = orbit_from(55, 50)
    return round(max(0.0, ((1 + 4 * a * k) / tb - 1) / (4 * a) - k), 6), round(float(np.mean(over)), 2)

def calibrate_fixed(kind):
    """Round 1's rule for its four: the ring the burst adds on a sine chord at Ring 55, Colour 50 peaks at 0.7 of the dry chord's peak."""
    x0, _ = render(("sine", "struck", 55, 50), None)
    dry, _ = render(("sine", "struck", 0, 50), None)
    x1, _ = render(("sine", "struck", 55, 50), env_of(kind, level=1.0, trim=False))
    n = int(1.6 * FS)
    return round(float(0.7 * np.abs(dry[:n]).max() / np.abs((x1 - x0)[:n]).max()), 6)

# ---------------------------------------------------------------- clips
def write_mp3(name, y):
    wav = os.path.join(C.BUILD, "s2-%s.wav" % name)
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(FS)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", BITRATE,
                    os.path.join(AUDIO, name + ".mp3")], check=True)
    os.remove(wav)
    return "audio2/%s.mp3" % name

def hz(n): return 440 * 2 ** ((n - 69) / 12)

def job(c):
    row = tuple(c["row"])
    env = env_of(c["kind"], knob=c.get("knob")) if c["kind"] != "none" else None
    if c.get("knob") == 0: env = env_of(c["kind"], knob=0)
    x, end = render(row, env)
    ref, _ = render(row, None)
    g = S.gain_for(ref, end)   # one gain a row: the none clip's
    ts = onsets(row[1])
    p, cr = onset(x, ts); p0, c0 = onset(ref, ts)
    ev, _ = S.PHRASE[row[1]]()
    first = [n for a, b, n, v in ev if a == ev[0][0]]
    out = dict(c)
    out["audio"] = write_mp3(c["id"], x * g)
    out["peak_out"] = round(20 * np.log10(np.abs(x * g).max()), 2)
    out["onset_peak"] = round(p - p0, 2)
    out["onset_crest"] = round(cr - c0, 2)
    out["step"] = round(step_db(x, ts) - step_db(ref, ts), 1)
    out["vs_orbit"] = round(C.loud(x, 0.2, end) - C.loud(ref, 0.2, end), 2)
    out["diff"] = round(C.db(np.mean((x - ref) ** 2) / np.mean(ref ** 2), 1e-12), 1) if env else None
    out["over"] = round(S.overtones(x, [hz(n) for n in first], ts[0] + 0.02, ts[0] + 0.52), 1)
    return out

def steps(kind, row, xs):
    """Each step of the knob against the one before: the change's power against the dry phrase's and the ring's, dB."""
    dry, _ = render((row[0], row[1], 0, 50), None)
    plain, _ = render(row, None)
    prev, of_dry, of_ring = None, [], []
    for x in xs:
        y, _ = render(row, env_of(kind, knob=x))
        if prev is not None:
            d = np.mean((y - prev) ** 2)
            of_dry.append(round(C.db(d / np.mean(dry ** 2), 1e-15), 1))
            of_ring.append(round(C.db(d / np.mean((plain - dry) ** 2), 1e-15), 1))
        prev = y
    return {"dry": of_dry, "ring": of_ring}

def cost():
    """CPU: sixteen bars of chords on the felt piano at Ring 85, with and without the costliest burst, best of five, seconds."""
    ev = []
    for bar in range(16):
        for n in S.AM_F_C_G[bar % 4]: ev.append((0.2 + bar * 0.5, 0.2 + bar * 0.5 + 0.45, n, 90))
    setup = dict(S.SOUND["felt"][1], **{"pl1.type": "orbit", "pl1.orbitRing": 85, "pl1.orbitColour": 50})
    L = [["make", FS, C.code_of(setup)], ["record", "prelimit", None]]
    for t, a, n, v in sorted([(a, 0x90, n, v) for a, b, n, v in ev] + [(b, 0x80, n, 0) for a, b, n, v in ev]):
        L += [["to", round(t, 4)], ["midi", a, n, v]]
    L += [["to", 30], ["record", "prelimit"]]
    def best(renderer, env):
        ts = []
        for _ in range(5):
            t = time.perf_counter(); C.raw_bytes(L, renderer, env); ts.append(time.perf_counter() - t)
        return round(min(ts), 3)
    return {"stock": best("stock", None), "idle": best("proto2", None), "v150": best("proto2", env_of("v150")),
            "soft": best("proto2", env_of("soft")), "notes": len(ev), "seconds_of_sound": 30}

def main():
    if os.path.isdir(AUDIO): shutil.rmtree(AUDIO)
    os.makedirs(AUDIO)
    rest = []
    for row in ROWS:
        L, _ = S.script(*row)
        same = C.raw_bytes(L, "stock") == C.raw_bytes(L, "proto2")
        LEVEL[RECOMMEND] = 1; TRIMB[RECOMMEND] = 1
        knob0 = C.raw_bytes(L, "stock") == C.raw_bytes(L, "proto2", env_of(RECOMMEND, knob=0))
        rest.append({"what": "%s, %s, Ring %d Colour %d" % (S.SOUND[row[0]][0], S.PHRASE_NAME[row[1]], row[2], row[3]),
                     "unset": same, "knob0": knob0})
    LEVEL.clear(); TRIMB.clear()
    print("at rest", rest, flush=True)
    for k in ORDER[1:]: LEVEL[k] = calibrate(k)
    print("levels", LEVEL, flush=True)
    loud_before = {}
    for k in ORDER[1:]: TRIMB[k], loud_before[k] = fit_trim(k)
    print("trim", TRIMB, loud_before, flush=True)
    for f in FIXED:
        FIXLEVEL[f] = LEVEL["fix:" + f] = calibrate_fixed("fix:" + f)
    for f in FIXED: TRIMB["fix:" + f], loud_before["fix:" + f] = fit_trim("fix:" + f)
    print("fixed", FIXLEVEL, flush=True)

    clips, letters = [], {}
    rng = np.random.default_rng(20261203)
    for i, row in enumerate(ROWS):
        order = list(rng.permutation(len(ORDER)))
        letters[str(i)] = []
        for j, k in enumerate(order):
            L = "ABCDEFGH"[j]
            letters[str(i)].append((L, ORDER[k]))
            clips.append(dict(id="r2b%d-%s" % (i + 1, L.lower()), row=row, kind=ORDER[k], section="blind"))
    for k in ("none", "s25", "v25", "s60", "v60", "s150", "v150", "soft"):
        clips.append(dict(id="r2vel-%s" % k, row=("sine", "dynamics", 55, 50), kind=k, section="vel"))
    for i, row in enumerate(S.BLIND):
        for f in FIXED:
            clips.append(dict(id="r2fix%d-%s" % (i + 1, f), row=row, kind="fix:" + f, section="fixed"))
    for x in range(0, 101, 10):
        clips.append(dict(id="r2lad-%03d" % x, row=("sine", "struck", 55, 50), kind=RECOMMEND, knob=x / 100, section="ladder"))
    with Pool(4) as pool:
        clips = pool.map(job, clips)
    xs = [k / 20 for k in range(21)]
    ladder = {}
    for row in (("sine", "struck", 55, 50), ("sine", "struck", 25, 50), ("sine", "struck", 85, 50), ("sine", "struck", 55, 0),
                ("sine", "struck", 55, 100), ("glass", "struck", 55, 50), ("felt", "struck", 55, 50)):
        ladder["%s r%d c%d" % (row[0], row[2], row[3])] = steps(RECOMMEND, row, xs)
    ladder["null: a knob that stops at 50"] = steps(RECOMMEND, ("sine", "struck", 55, 50), [min(x, 0.5) for x in xs])
    print("ladder worst", {k: (min(v["dry"]), min(v["ring"])) for k, v in ladder.items()}, flush=True)
    res = {"margin": MARGIN, "win": WIN, "bitrate": BITRATE, "at_rest": rest, "levels": LEVEL, "trimb": TRIMB, "loud_before_trim": loud_before,
           "clips": clips, "letters": letters, "rows": ROWS, "cands": {k: v[:2] for k, v in CAND.items()}, "recommend": RECOMMEND,
           "sounds": {k: [v[0], v[2]] for k, v in S.SOUND.items()}, "phrases": S.PHRASE_NAME, "ladder": ladder, "ladder_x": xs,
           "cost": cost()}
    json.dump(res, open(os.path.join(HERE, "results2.json"), "w"), indent=0, separators=(",", ":"), default=float)
    print("clips", len(clips), "cost", res["cost"])

if __name__ == "__main__":
    main()
