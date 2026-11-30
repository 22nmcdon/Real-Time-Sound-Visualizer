"""The study's four measures on sounds whose answers are known, each check with its null (CLAUDE.md:
a check never seen to fail is not believed).

    python3 web/docs/listening/simple-plane/validate.py      writes validate.json, exits 1 on a failure

The measures are the Plane and Space study's copies of the sound audit's (common.py): Chord
grit, Stair, richness and the level. Each is read on references made in numpy at 48 kHz and
every check must hold. Then each check is read again with its measure broken on purpose - the
audit's two nulls (common.NULL: nothing counted off the comb and no jump a jump; common.NULL_HIGH:
everything off it and every peak a jump), or a known-wrong literal where a measure has no
switch - and every check must go red. One that stays green under its null is a failure.
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C

FS = C.FS
t = np.arange(int(C.HELD_END * FS)) / FS
f0 = 220.0
TUNE3 = [(275.0, 330.0)]

def held(y):
    y = np.array(y, float); y[: int(C.HELD_ON * FS)] = 0
    return np.stack([y, y], 1)

def saw(f, a=0.25):
    x = np.zeros_like(t)
    for k in range(1, int(FS / 2 / f) + 1): x += np.sin(2 * np.pi * k * f * t) / k
    return a * x

def clipped(f, at=0.12, a=0.25):
    """A saw clipped at `at`, made from its harmonics below 20 kHz: one cycle clipped finely,
    then summed back at 48 kHz, so it has no aliasing of its own for the grit to read."""
    ph = np.arange(4096) / 4096
    cyc = np.clip(a * sum(np.sin(2 * np.pi * k * ph) / k for k in range(1, 200)), -at, at)
    h = np.fft.rfft(cyc) / 2048
    return sum(np.abs(h[k]) * np.cos(2 * np.pi * k * f * t + np.angle(h[k])) for k in range(1, int(20000 / f) + 1))

triad = saw(220) + saw(275) + saw(330)
REFS = {
    "sine": held(0.5 * np.sin(2 * np.pi * f0 * t)),
    "saw": held(saw(220, 0.4)),
    "sine at 8 levels": held(np.round(0.5 * np.sin(2 * np.pi * f0 * t) * 8) / 8),
    "a just triad of saws": held(triad),
    "the triad summed, then clipped hard": held(np.clip(triad, -0.25, 0.25)),
    "each note clipped, then summed": held(sum(clipped(f) for f in (220, 275, 330))),
}

def read(name, x):
    return {"grit": C.chord(x, f0, TUNE3), "stair": C.stair(x, f0)["stair"], "rich": C.richness(x, f0)["rich"], "loud": C.loud(x)}

CHECKS = [
    # (what, measure, test on the readings)
    ("a triad's own grit is under -40 dB", "grit", lambda r: r["a just triad of saws"]["grit"] < -40),
    ("clipped after the sum, its grit is over -20 dB", "grit", lambda r: r["the triad summed, then clipped hard"]["grit"] > -20),
    ("each note clipped before the sum stays under -40 dB", "grit", lambda r: r["each note clipped, then summed"]["grit"] < -40),
    ("a sine has no stair (under -50)", "stair", lambda r: r["sine"]["stair"] < -50),
    ("a sine at 8 levels has one (over -35)", "stair", lambda r: r["sine at 8 levels"]["stair"] > -35),
    ("a sine has no harmonics (richness under -40)", "rich", lambda r: r["sine"]["rich"] < -40),
    ("a saw's richness is pi^2/6 - 1, -1.9 dB", "rich", lambda r: abs(r["saw"]["rich"] + 1.90) < 0.3),
    ("twice the amplitude reads 6 dB louder", "loud", lambda r: abs(r["twice"]["loud"] - r["sine"]["loud"] - 6.02) < 0.05),
]

def readings(null=None):
    C.NULL = null == "null"; C.NULL_HIGH = null == "high"
    r = {k: read(k, x) for k, x in REFS.items()}
    r["twice"] = read("twice", 2 * REFS["sine"])
    C.NULL = C.NULL_HIGH = False
    # the measures with no switch: a known-wrong literal in place of the reading, each way
    if null == "literal":
        for v in r.values(): v["rich"] = -1.9; v["loud"] = -10.0; v["stair"] = 0.0
    if null == "literal, the other way":
        for v in r.values(): v["rich"] = -60.0; v["loud"] = -10.0; v["stair"] = -60.0
    return r

def main():
    out = {"readings": readings(), "checks": []}
    nulls = {k: readings(k) for k in ("null", "high", "literal", "literal, the other way")}
    ok = True
    for what, m, test in CHECKS:
        holds = bool(test(out["readings"]))
        reds = {k: not bool(test(r)) for k, r in nulls.items()}
        seen = any(reds.values())
        out["checks"].append({"what": what, "measure": m, "holds": holds, "red_under_null": [k for k, v in reds.items() if v]})
        ok &= holds and seen
        print("%-55s %s  null: %s" % (what, "ok " if holds else "FAIL", ", ".join(k for k, v in reds.items() if v) or "NEVER RED"))
    out["readings"] = {k: {m: round(v, 2) for m, v in r.items()} for k, r in out["readings"].items()}
    out["ok"] = ok
    json.dump(out, open(os.path.join(HERE, "validate.json"), "w"), indent=1)
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
