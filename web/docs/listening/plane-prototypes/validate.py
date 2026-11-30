"""The study's measures on signals whose answers are known, each check with its null (CLAUDE.md: a
check never seen to fail is not believed).

    python3 web/docs/listening/plane-prototypes/validate.py      writes validate.json, exits 1 on a failure

Each measure is read on references made in numpy at 48 kHz and every check must hold. Then each is
read again broken on purpose - the audit's two nulls where the measure has them (common.NULL:
nothing counted; common.NULL_HIGH: everything counted; for `directions`, NULL swaps the two
directions), or a known-wrong input or literal where it has none - and every check that read it
must go red. A check that stays green under its null is a failure: it was carried by something else.
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C
import study as S

FS = C.FS
t = np.arange(int(C.HELD_END * FS)) / FS
f0 = 220.0

def held(y):
    y = np.array(y, float); y[: int(C.HELD_ON * FS)] = 0
    return y
def st(a, b=None): return np.stack([held(a), held(a if b is None else b)], 1)
def sine(f=f0, a=0.5, ph=0): return a * np.sin(2 * np.pi * f * t + ph)
def saw(f=f0, a=0.4):
    x = np.zeros_like(t)
    for k in range(1, int(FS / 2 / f) + 1): x += np.sin(2 * np.pi * k * f * t) / k
    return a * x

REFS = {
    "ccw circle": st(np.cos(2 * np.pi * f0 * t), np.sin(2 * np.pi * f0 * t)),
    "cw circle": st(np.sin(2 * np.pi * f0 * t), np.cos(2 * np.pi * f0 * t)),
    "line": st(saw()), "opposite": st(saw(), -saw()), "quadrature": st(sine(), sine(ph=np.pi / 2)),
    "saw": st(saw()), "saw + 1 kHz": st(saw() + 0.04 * np.sin(2 * np.pi * 1000 * t)),
    "triad": st(sine(a=0.2) + sine(275, 0.2) + sine(330, 0.2)),
    "triad summed, rectified": st(np.abs(sine(a=0.2) + sine(275, 0.2) + sine(330, 0.2))),
    "sine 0.5": st(sine()),
    "triad +20 Hz": st(sum(sine(f + 20, 0.2) + sine(2 * f + 20, 0.1) for f in (f0, 275, 330))),
}

def reads(nulls=""):
    C.NULL = nulls == "null"; C.NULL_HIGH = nulls == "high"
    R = {}
    R["dirs ccw"] = S.directions(REFS["ccw circle"])[0]
    R["dirs cw"] = S.directions(REFS["cw circle"])[0]
    R["added same"] = C.added(REFS["saw"], REFS["saw"])
    R["added partial"] = C.added(REFS["saw + 1 kHz"], REFS["saw"])
    R["grit clean"] = C.chord(REFS["triad"], f0, S.TUNE3)
    R["grit rectified"] = C.chord(REFS["triad summed, rectified"], f0, S.TUNE3)
    R["mono line"] = C.mono_loss(REFS["line"]); R["mono opposite"] = C.mono_loss(REFS["opposite"]); R["mono quad"] = C.mono_loss(REFS["quadrature"])
    R["loud sine"] = C.loud(REFS["sine 0.5"])
    R["shifted grit right"] = S.grit_shifted(REFS["triad +20 Hz"], lambda f: 20.0)
    R["shifted grit wrong"] = S.grit_shifted(REFS["triad +20 Hz"], lambda f: 0.0)
    C.NULL = C.NULL_HIGH = False
    return R

def checks(R):
    return {
        "a ccw circle reads counter-clockwise": R["dirs ccw"][0] > -1 and R["dirs ccw"][1] < -60,
        "a cw circle reads clockwise": R["dirs cw"][1] > -1 and R["dirs cw"][0] < -60,
        "nothing added to itself": R["added same"] < -60,
        "a partial at 1 kHz is added": R["added partial"] > -40,
        "a clean triad has no grit": R["grit clean"] < -40,
        "a rectified triad has grit": R["grit rectified"] > -20,
        "a line loses nothing in mono": abs(R["mono line"]) < 0.1,
        "opposite channels vanish in mono": R["mono opposite"] < -40,
        "a quadrature pair loses 3 dB": abs(R["mono quad"] + 3.01) < 0.1,
        "a sine of 0.5 reads -9.03 dB": abs(R["loud sine"] + 9.03) < 0.05,
        "a triad shifted 20 Hz is clean off its shifted places": R["shifted grit right"] < -40,
        "and gritty off its unshifted ones": R["shifted grit wrong"] > -10,
    }

def literal_nulls(R):
    """For the measures with no switch, a known-wrong literal in place of each reading."""
    W = dict(R)
    W["mono line"] = -3.0; W["mono opposite"] = 0.0; W["mono quad"] = 0.0; W["loud sine"] = 0.0
    return W

def image_checks(rows):
    by = {(int(a), float(b)): float(c) for a, b, c in rows}
    return {"four sections leave the image under -40 dB from 25 Hz up": all(v < -40 for (s, hz), v in by.items() if s == 4 and hz >= 25),
            "six sections leave it under -54 dB from 12 Hz up": all(v < -54 for (s, hz), v in by.items() if s == 6 and hz >= 12),
            "four sections leak above -30 dB at 12 Hz (the band's edge is real)": by[(4, 12.0)] > -30}

def ssb_checks(shift):
    x = st(sine())
    y = S.ssb(x, "%g>%g" % (shift, shift), 0, 1)
    p = C.spectrum(y)
    def at(f): k = int(round(f)); return p[max(0, k - 2):k + 3].sum()
    return {"the reference shifter moves 220 Hz to 270": at(270) > 100 * at(220), "and leaves no image at 170": at(170) < 1e-6 * at(270)}

def main():
    out, bad = {}, []
    R = reads(); ok = checks(R)
    out["reads"] = R; out["checks"] = ok
    bad += [k for k, v in ok.items() if not v]
    # each null must turn at least the checks that read it red
    nulls = {}
    for name, RR in (("null", reads("null")), ("high", reads("high")), ("literal", literal_nulls(R))):
        c = checks(RR)
        nulls[name] = {k: v for k, v in c.items()}
    # every check must go red under at least one null
    for k in ok:
        if all(nulls[n][k] for n in nulls):
            bad.append("stayed green under every null: " + k)
    out["nulls"] = nulls
    img = S.bench("image"); out["image"] = img; ic = image_checks(img); out["image_checks"] = ic
    bad += [k for k, v in ic.items() if not v]
    inull = image_checks(S.bench("null")); out["image_null"] = inull
    for k in ("four sections leave the image under -40 dB from 25 Hz up", "six sections leave it under -54 dB from 12 Hz up"):
        if inull[k]: bad.append("image stayed green under its null: " + k)
    sc = ssb_checks(50); out["ssb"] = sc; bad += [k for k, v in sc.items() if not v]
    sn = ssb_checks(0); out["ssb_null"] = sn
    if sn["the reference shifter moves 220 Hz to 270"]: bad.append("ssb stayed green under its null")
    out["failures"] = bad
    json.dump(out, open(os.path.join(HERE, "validate.json"), "w"), indent=1, default=lambda v: bool(v) if isinstance(v, np.bool_) else float(v))
    print("failures:", bad or "none")
    for n, c in nulls.items(): print(n, "red:", [k for k, v in c.items() if not v])
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
