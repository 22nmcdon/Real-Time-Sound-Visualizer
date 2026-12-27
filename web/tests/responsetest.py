"""How the picture responds (11 Nov, web/docs/the-picture-amount.md, its last section).

The owner likes the Picture amount's swell - louder and a little harsher as
they play harder and faster - and asked for it to be consistent: the same
gesture the same response whatever came before. The study found two things
in the way. Each hand's sound was pushed by its own picture through the fold,
a loop that swelled and collapsed every four to eight seconds with nothing
played; and the reads were rescaled to a range that closed in two seconds,
so after a quiet spell a small nudge read as full scale. This holds the fix
to the owner's own test, rebuilt from the study's repro, with their setup
code: Crossed hands at Picture 47 with the delay, phaser and reverb on, split
at C4. Their sequence, in time:

    0.5 s      the left hand holds Db2 Ab2 C3
    2 to 4     the right hand runs up and down Db major pentatonic with C, five a second, velocity 55
    4 to 9     faster and harder, eight a second, velocity 95
    6.5        the chord changed to Gb2 Db3 F3, the right hand still running
    9          the right hand stops; the chord held
    15         soft (velocity 40): a Bb4 grace note into C5
    16.8       a Gb4 grace note into Ab4, held to 20 s
    21.5, 22.5 a soft F4; a soft Db5 held to 25 s
    27         the chord let go

and the same soft notes from a fresh start: the second chord at 0.5 s, the
soft notes from 6.5 s on the same spacing.

Rendered by the compiled core offline (render_cpp --response, a 128-frame step at a
time at 48 kHz with each message at its own sample), which parity holds the
page to sample for sample; so this is the site's sound and the plugin's.
The swell is the heard level against the same performance at Picture nought,
a quarter second at a time, its mean over a stretch.

The amount: the routes reach their top at a Picture of 100 now, where they
were clamped by reach from 62.5, so the owner's 47 pushes as about 75 does
now (47 x 0.8 / 0.5), and version 11 reads their stored 47 as that. The run's
swell is judged there, with the Pictures crossed as the study's option 3 had
them and Crossed hands now does, against the bar the study's option 3 measured
(+6.3 dB on the study's own reconstruction of the sequence, where today's
stage swelled +4.5; on this one today's swells +4.1, measured with the stage
as it was before this change and kept here as TODAY). The soft notes are
judged at 75, the owner's own depth.

The checks, each with its null:

- Change, at the owner's depth with the Pictures crossed: the fast run swells
  by at least +6.0 dB and 1.5 dB more than today did, and is as harsh as option 3 (at least 4.4 per cent of its energy above
  1 kHz: option 3's 5.4 less the point that was onset clicks, removed on 24
  Nov). Null: Picture nought, which does not swell and is not as harsh.
- Change: the soft notes after the swell swell no more than the same soft
  notes from a fresh start (by half a decibel), and by no more than a decibel
  at all. Null: Level, where a lit screen is a drive, and both swell.
- Swell off: a held chord alone, dry, does not swell - the most the level
  rises above where it has been since six seconds in is under a decibel and a
  half - in a split and in an unsplit sound, the unsplit at Picture 100, where
  the loop's gain is highest. Dry: the phaser, delay and reverb at a Mix of
  nought, whose own motion moved the reference (20 Nov, at the check). Nulls:
  Swell on, which breathes by design (today's stage rose 4.5 to 6.7 dB here),
  and the same chord read from its strike at 0.5 s, a rise that is no swell.
- Swell on: the push breathes, its peaks evenly spaced, at the period the
  Persistence sets - and a longer Persistence breathes more slowly. Null: the
  same at the other Persistence's period.
- Level: the fast run holds the push up while it lasts - the right hand's
  glow over the last second of the run at least nine tenths of the first
  second's. Null: Change, which settles while it is kept up.
- Both: a held chord keeps a base under it and a strike flares above it.
  Nulls: Change, with no base; Level, with no flare.
- Motion, the echo's read: one soft note on a dark screen moves it a little,
  and the fast run a lot. Null: the fast run, read the same way, is not small.

And the swell the owner missed (12 Nov), as they play it: the chord held a few
seconds with soft notes over it, then the run, then the grace notes. Its
swell is the run against the held passage just before it, each against the
same playing at Picture nought - the swell the ear hears as the run starts,
which a mean against nought over the run cannot tell from a chord's own
strike still sounding. The stage as it was (4cbb6f1) gave +4.1 dB here at the
owner's 47; the redesign as first built gave -0.1 at 47 and -1.5 at 75.

- A stored amount means what it meant: the owner's code, saved at 47 under
  version 10, reads as 75.2 (version 11's pass). Null: a code saved at
  version 11 is left as it is.
- Change, the Pictures crossed as Crossed hands now has them, at the owner's
  depth: the run swells at least +3.5 dB over the held passage, and the
  grace notes after it no more than half a decibel. Null: the Pictures each
  hand's own, as the owner's code has them, where the left hand's own
  picture hardly changes with the run and the swell is under a decibel.
- The bank's Crossed hands, as it ships: the same, at least +3.5 dB.

Parallel: offline renders, no real time.
"""
import json, os, re, subprocess, sys
import compare

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CORE = os.path.join(ROOT, "core")
BUILD = os.path.join(CORE, "build", "response")

fails = []
def check(name, ok, detail=""):
    print(("  PASS  " if ok else "  FAIL  ") + name + (("   " + detail) if detail else ""))
    if not ok: fails.append(name)

def null(name, red, detail=""):
    check("null: " + name, red, detail)

OWNER = ("eyJ2IjoxMCwic2hhcGUiOiJzaW5lIiwib3NjU2NhbiI6MTAwLCJzY2FuUmVhZHNBIjoiQiIsInNjYW5SZWFkc0IiOiJBIiwiZnJlcSI6MTEw"
         "LCJjeWNsZXMiOiIiLCJkaXNwbGF5IjoieHkiLCJwZXJzaXN0ZW5jZSI6IjAuMDI1NSIsIm1pZGlNb2RlIjoicG9seSIsInBvbHlSb3VuZCI6dHJ1"
         "ZSwibGF5ZXJzIjoic3BsaXQiLCJwaWN0dXJlQW1vdW50Ijo0NywiZGVsYXlNaXgiOjM1LCJkZWxheUZlZWRiYWNrIjo0NywicGhhc2VyTWl4Ijoz"
         "MCwicmV2ZXJiTWl4IjoyNn0")
# Today's stage on this rendering of the sequence, at the owner's 47 (11 Nov,
# measured on the core before this change): the run's swell, and the most
# a held chord alone rose by itself, split and unsplit at 100.
TODAY = {"fast": 4.1, "held": (5.1, 6.7)}

os.makedirs(BUILD, exist_ok=True)
# The bank's Crossed hands, by the instrument's own encoding of its preset.
INST = os.path.join(BUILD, "instrument_cpp")
subprocess.run(["g++", "-std=c++17", "-O2", "-I", os.path.join(CORE, "include"),
                os.path.join(CORE, "tests", "tools", "instrument_cpp.cpp"), "-o", INST], check=True)
BANK = subprocess.run([INST, "--code", "Crossed hands"], check=True, capture_output=True, text=True).stdout.strip()
# render_cpp's --response is response_cpp's run to the byte; render_cpp grew
# from it in stage 5, step 3, batch 5, and response_cpp went.
EXE = os.path.join(BUILD, "render_cpp")
subprocess.run(["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-Werror", "-I", os.path.join(CORE, "include"),
                os.path.join(CORE, "tests", "tools", "render_cpp.cpp"), "-o", EXE], check=True)

def on(t, n, v): return (t, 0x90, n, v)
def off(t, n): return (t, 0x80, n, 0)
PENT = [61, 63, 65, 68, 70, 72, 73, 75, 77]
CH1, CH2 = [37, 44, 48], [42, 49, 53]
def run(t0, t1, per, vel):
    ev, seq, i, t = [], PENT + PENT[-2:0:-1], 0, t0
    while t < t1 - 1e-9:
        n = seq[i % len(seq)]
        ev += [on(t, n, vel), off(t + 0.8 / per, n)]
        i += 1; t += 1.0 / per
    return ev
def soft(t0):
    s = lambda d: t0 + d
    return [on(s(0), 70, 40), off(s(0.12), 70), on(s(0.12), 72, 40), off(s(1.2), 72),
            on(s(1.8), 66, 40), off(s(1.92), 66), on(s(1.92), 68, 40), off(s(5.0), 68),
            on(s(6.5), 65, 40), off(s(6.8), 65), on(s(7.5), 73, 40), off(s(10.0), 73)]
SEQUENCE = (sorted([on(0.5, n, 80) for n in CH1] + run(2, 4, 5, 55) + run(4, 9, 8, 95) + [off(6.5, n) for n in CH1]
                   + [on(6.5, n, 80) for n in CH2] + soft(15) + [off(27, n) for n in CH2]), 28.0)
FRESH = (sorted([on(0.5, n, 80) for n in CH2] + soft(6.5) + [off(18.5, n) for n in CH2]), 19.5)
HELD = (sorted([on(0.5, n, 80) for n in CH2] + [off(19.5, n) for n in CH2]), 20.0)
LONG = (sorted([on(0.5, n, 80) for n in CH2] + [off(29.5, n) for n in CH2]), 30.0)  # a slow breath's few periods

def render(events, seconds, patch):
    path = os.path.join(BUILD, "events-%d.txt" % os.getpid())
    with open(path, "w") as f:
        for e in events: f.write("%.6f %d %d %d\n" % e)
    out = subprocess.run([EXE, "--response", OWNER, json.dumps(patch), path, str(seconds)], check=True, capture_output=True, text=True).stdout
    level, band, stage = [], [], []
    for line in out.split("\n"):
        w = line.split()
        if not w: continue
        if w[0] == "level": level.append((float(w[1]), float(w[2])))
        elif w[0] == "band": band.append((float(w[1]), float(w[2]), float(w[3])))
        elif w[0] == "stage":
            v = [float(x) for x in w[1:]]
            stage.append({"t": v[0], "live": v[1], "A": dict(zip(("glow", "level", "change", "motion", "hold"), v[2:7])),  # compare: names over a line the renderer wrote whole; a short line is a KeyError
                          "B": dict(zip(("glow", "level", "change", "motion", "hold"), v[7:12]))})  # compare: names over a line the renderer wrote whole; a short line is a KeyError
    return {"level": level, "band": band, "stage": stage}

def mean(xs): return sum(xs) / len(xs) if xs else float("nan")
def swell(a, z, t0, t1):
    """The mean of the level against Picture nought's over [t0, t1)."""
    return mean([x[1] - y[1] for x, y in compare.pairs(a["level"], z["level"]) if t0 <= x[0] < t1])
def harsh(a, t0, t1):
    rows = [r for r in a["band"] if t0 <= r[0] and r[0] + 4096 / 48000 <= t1]
    return sum(r[2] for r in rows) / sum(r[1] for r in rows)
def rise(a, z, t0=6.0, t1=19.25):
    """The most the level, against Picture nought's, rises above its least since t0: from six seconds, by
    when the chord's own strike has flared, as the study measured it (a strike's flare building in its first
    seconds is a rise from two), to the quarter second before the keys come up."""
    least, most = float("inf"), 0.0
    for x, y in compare.pairs(a["level"], z["level"]):
        if x[0] < t0 or x[0] >= t1: continue
        d = x[1] - y[1]
        least = compare.least((least, d)); most = compare.most((most, d - least))
    return most
def reads(a, hand, key, t0, t1): return [s[hand][key] for s in a["stage"] if t0 <= s["t"] < t1]
def peaks(xs, ts):
    """The times of the local maxima of a read, each the top of a rise of at least a twentieth."""
    out, low, cand = [], xs[0], None
    for x, t in compare.pairs(xs, ts):
        if cand is None:
            if x - low > 0.05: cand = (x, t)
            low = compare.least((low, x))
        elif x > cand[0]: cand = (x, t)
        elif cand[0] - x > 0.05: out.append(cand[1]); cand, low = None, x
    return out

def at(patch, **more): p = dict(patch); p.update(more); return p
def responds(mode, amount, **more): return at({"pictureResponds": mode, "pictureAmount": amount}, **more)

# --- A stored amount, and the swell as the owner plays it --------------------------------
def decoded(code):
    out = subprocess.run([EXE, "--decode", code], check=True, capture_output=True, text=True).stdout.split()
    return dict(zip(out[::2], out[1::2]))
owner_read = decoded(OWNER)
check("the owner's code, saved at 47 under version 10, reads as %s at version %s" % (owner_read["pictureAmount"], owner_read["v"]),
      owner_read["pictureAmount"].startswith("75.2") and float(owner_read["v"]) == int(re.search(r"kSetupVersion = (\d+)", open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "core", "include", "scope", "setup.h")).read()).group(1)))  # the core's version, which this code comes up to
import base64
v11 = base64.b64encode(json.dumps({"v": 11, "pictureAmount": 47}).encode()).decode().rstrip("=")
null("a code saved at version 11 is left at its 47 (%s)" % decoded(v11)["pictureAmount"],
     not decoded(v11)["pictureAmount"].startswith("75.2"))

softs = []
for k, t in enumerate((3.0, 4.5, 6.0, 7.2)):
    n = (70, 66, 73, 68)[k]; softs += [on(t, n, 40), off(t + 0.15, n)]
PLAYED = (sorted([on(0.5, n, 80) for n in CH2] + softs + run(8, 9, 5, 55) + run(9, 13, 8, 95) + soft(17)
                 + [off(28, n) for n in CH2]), 29.0)
def as_played(patch, code=None):
    """The run against the held passage before it, and the grace notes after, each against Picture nought."""
    global OWNER
    keep = OWNER
    if code: OWNER = code
    a, z = render(*PLAYED, patch), render(*PLAYED, at(patch, pictureAmount=0))
    OWNER = keep
    return swell(a, z, 9, 13) - swell(a, z, 6, 8), swell(a, z, 17, 27)
CROSSED = {"pictureMovesA": "B", "pictureMovesB": "A"}
ran, grace = as_played(responds("change", 75, **CROSSED))
check("as the owner plays it, the Pictures crossed at their depth: the run swells %+.2f dB over the held passage "
      "(the stage as it was +4.1), the grace notes after it %+.2f" % (ran, grace), ran >= 3.5 and grace <= 0.5)
own_ran, _ = as_played(responds("change", 75))
null("the Pictures each hand's own, as the owner's code has them: the run swells %+.2f" % own_ran, not (own_ran >= 3.5))
bank_ran, bank_grace = as_played({}, BANK)
check("the bank's Crossed hands as it ships: the run swells %+.2f dB over the held passage, the grace notes %+.2f"
      % (bank_ran, bank_grace), bank_ran >= 3.5 and bank_grace <= 0.5)

# --- Change, the owner's sequence -------------------------------------------------
# At the owner's depth with the Pictures crossed, as Crossed hands has them
# since 12 Nov. Until then this was at 100 with each hand's own picture, where
# the run swelled +6.7; with the slower settle that holds a run up, a chord
# changed during the run is still flaring after it there (+2.4 dB).
seq100, seq0 = render(*SEQUENCE, responds("change", 75, **CROSSED)), render(*SEQUENCE, responds("change", 0, **CROSSED))
fast, after = swell(seq100, seq0, 4, 9), swell(seq100, seq0, 9, 14.5)
h100, h0 = harsh(seq100, 4, 9), harsh(seq0, 4, 9)
check("Change, at the owner's depth, crossed: the fast run swells by %+.2f dB (today's stage +%.1f, the study's option 3 +6.3), "
      "and nothing after it (%+.2f)" % (fast, TODAY["fast"], after), fast >= 6.0 and fast >= TODAY["fast"] + 1.5 and after < 1.0)
# Option 3's 5.4 per cent was measured with a click at every voice born in step with held ones, a
# step into its fresh shaper (24 Nov, core/tests/pieces/clicks.py): on this run the old core reads
# 5.66 and the core without those clicks 4.65, a point of it the clicks, and Picture nought 2.49 either
# way. So the bar was option 3's less that point, 4.4. It is 4.0 since 27 Dec, by the owner's word: the
# Picture's Memory turning a Poly note's figure (21 Dec) spreads the pair, and on this run the share
# above 1 kHz went from 4.5 to 4.1 with nothing else changed. Still half as much again as Picture nought's.
HARSH_BAR = 0.040
check("and it is harsher than option 3's bar since the Poly turn: %.1f per cent of its energy above 1 kHz (%.1f at Picture nought)"
      % (100 * h100, 100 * h0), h100 >= HARSH_BAR and h100 > h0 * 1.5)
null("and at Picture nought it is not (%.1f per cent)" % (100 * h0), not (h0 >= HARSH_BAR))
null("at Picture nought the run does not swell (%+.2f dB)" % swell(seq0, seq0, 4, 9), not (swell(seq0, seq0, 4, 9) >= 6.0))

seq75, fr75, fr0 = render(*SEQUENCE, responds("change", 75)), render(*FRESH, responds("change", 75)), render(*FRESH, responds("change", 0))
seq75z = render(*SEQUENCE, responds("change", 0))
inseq, fresh = swell(seq75, seq75z, 15, 25), swell(fr75, fr0, 6.5, 16.5)
print("        at 75, the owner's depth: the run %+.2f dB, after it %+.2f" % (swell(seq75, seq75z, 4, 9), swell(seq75, seq75z, 9, 14.5)))
check("Change, at the owner's depth: the soft notes after the swell swell %+.2f dB, the same from a fresh start %+.2f: "
      "no more in sequence, and not at all" % (inseq, fresh), inseq <= fresh + 0.5 and inseq <= 1.0)
lseq, lfr = render(*SEQUENCE, responds("level", 75)), render(*FRESH, responds("level", 75))
linseq, lfresh = swell(lseq, seq75z, 15, 25), swell(lfr, fr0, 6.5, 16.5)
null("Level, a drive the lit screen turns: the soft notes swell %+.2f in sequence and %+.2f fresh" % (linseq, lfresh),
     not (linseq <= lfresh + 0.5 and linseq <= 1.0))

# --- Swell off and on, a chord held alone ----------------------------------------------
# Held dry (20 Nov): the owner's code's phaser, delay and reverb at a Mix of
# nought, the rest of it kept. Their LFO and feedback move the level whatever
# the Picture does, and the reference at Picture nought with them on swung
# 3.6 dB by itself (-15.5 to -11.9 dB unsplit), so a "rise" against it was its
# dip: unsplit at 100 read 2.01 against 1.5, the Picture's own level falling
# 0.8 dB while nought fell 2.8. Bisected, it crept there with three sound
# changes (1.33 dB through b80562a, 1.65 at bbe3ebf, 1.82 at 37d65a5, 2.01 at
# the Width at half). It was first put down to the chord's equal-tempered
# beat, wrongly: just intonation and a single note swung the same, and with
# the three mixes at nought the reference is still (its own rise 0.23 split,
# 0.92 unsplit). The dry hold removes the effects' own motion, not the
# Picture's reach into them: it still pushes the rack's mixes from nought (the
# owner's, 17 Nov), and Swell on still rises 3.75 and 4.41 dB here.
DRY = {"phaserMix": 0, "delayMix": 0, "reverbMix": 0}
for name, patch, null_patch, today in (
        ("in a split, at 75", responds("change", 75, **DRY), None, TODAY["held"][0]),
        ("unsplit, at 100", responds("change", 100, layers="off", **DRY), None, TODAY["held"][1])):
    a, z = render(*HELD, patch), render(*HELD, at(patch, pictureAmount=0))
    r = rise(a, z)
    check("Swell off, a chord held alone and dry %s does not swell: it rises %.2f dB at most (today's stage %.1f)" % (name, r, today), r < 1.5)
    on_ = render(*HELD, at(patch, pictureSwell=True))
    null("Swell on, the same chord rises %.2f dB" % rise(on_, z), not (rise(on_, z) < 1.5))
    # What the subtraction from nought stands guard against, a rise that is
    # no swell: the chord's own strike flaring as it lands, read from 0.5 s.
    flare = rise(a, z, 0.5)
    null("read from the strike at 0.5 s, the same Swell-off chord rises %.2f dB as its strike flares" % flare, not (flare < 1.5))

# Swell on: the breath's period follows the Persistence. Level, so the push
# under the breath is steady and each peak is the breath's.
periods = {}
for persistence, half in (("0.0255", 0.4501), ("0.12", 0.0886)):
    a = render(*LONG, responds("level", 75, pictureSwell=True, persistence=persistence))
    rows = [s for s in a["stage"] if 4 <= s["t"] < 29.5]
    p = peaks([s["A"]["glow"] for s in rows], [s["t"] for s in rows])
    gaps = [b - a_ for a_, b in zip(p, p[1:])]
    want = 2 + 8 * half
    periods[persistence] = (gaps, want)
    even = bool(gaps) and max(gaps) - min(gaps) < 0.25 * want
    check("Swell on at a Persistence of %s: the push breathes every %s s, evenly, at the %.2f s it sets"
          % (persistence, ", ".join("%.2f" % g for g in gaps), want),
          len(gaps) >= 2 and even and abs(mean(gaps) - want) < 0.15 * want)
g1, w1 = periods["0.0255"]; g2, w2 = periods["0.12"]
check("and the longer Persistence breathes the more slowly: %.2f s against %.2f" % (mean(g1), mean(g2)), mean(g1) > 1.5 * mean(g2))
null("the quicker Persistence's breath is not at the slower one's period", abs(mean(g2) - w1) > 0.15 * w1)
off_rows = [s for s in render(*HELD, responds("level", 75))["stage"] if s["t"] >= 4]
offp = peaks([s["A"]["glow"] for s in off_rows], [s["t"] for s in off_rows])
null("Swell off breathes not at all: %d peaks" % len(offp), len(offp) < 2)

# --- Level and Both -------------------------------------------------------------------
lvl = render(*SEQUENCE, responds("level", 75))
first, last = mean(reads(lvl, "B", "glow", 4.5, 5.5)), mean(reads(lvl, "B", "glow", 8, 9))
check("Level: the fast run holds the right hand's push up while it lasts, %.2f over its last second against %.2f over its first"
      % (last, first), first > 0.6 and last >= 0.9 * first)
cfirst, clast = mean(reads(seq75, "B", "glow", 4.5, 5.5)), mean(reads(seq75, "B", "glow", 8, 9))
null("Change settles while it is kept up: %.2f against %.2f" % (clast, cfirst), not (clast >= 0.9 * cfirst))

def base_and_flare(a):
    settled = mean(reads(a, "A", "glow", 16, 19))
    flare = max(reads(a, "A", "glow", 0.5, 4))
    return settled, flare - settled
both = render(*HELD, responds("both", 75))
bs, bf = base_and_flare(both)
check("Both: a held chord keeps a base under it (%.2f) and its strike flares above it (by %.2f)" % (bs, bf), bs >= 0.25 and bf >= 0.2)
cs, cf = base_and_flare(render(*HELD, responds("change", 75)))
ls, lf = base_and_flare(render(*HELD, responds("level", 75)))
null("Change has no base (%.2f)" % cs, not (cs >= 0.25))
null("Level has no flare (%.2f)" % lf, not (lf >= 0.2))

# --- Motion, the echo's read ----------------------------------------------------------
softm = max(reads(fr75, "B", "motion", 6.5, 16.5))
fastm = max(reads(seq75, "B", "motion", 4, 9))
check("Motion, on a fixed scale: the soft notes on a dark screen move it %.2f at most (today's read went to its top, 0.86 to 1.00, "
      "on every one), the fast run %.2f" % (softm, fastm), softm < 0.2 and fastm > 0.5)
null("the fast run, read the same way, is not small (%.2f)" % fastm, not (fastm < 0.2))

print("\n%d failed" % len(fails) if fails else "\nall passed")
sys.exit(1 if fails else 0)
