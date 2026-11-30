"""The study's measures on sounds whose answers are known, each check with its null (CLAUDE.md:
a check never seen to fail is not believed).

    python3 web/docs/listening/plane-space/validate.py      writes validate.json, exits 1 on a failure

Each measure is first read on references made in numpy at 48 kHz, as the audit's follow.py
read its own, and every check must hold. Then each is read again with the measure broken on
purpose - the audit's two nulls (common.NULL: the jump test made impossible and nothing
counted off the comb; common.NULL_HIGH: every peak a jump and everything off it), and for
the measures with no such switch a known-wrong literal in place of the reading - and every
check that read it must go red. A check that stays green under its null is reported as a
failure: it was being carried by something else.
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
def naive_saw(f=f0): return 0.5 * (2 * ((f * t) % 1) - 1)   # not band-limited: aliases at 48 kHz
def quant(x, levels): q = 1.0 / levels; return (np.floor(x / q) + 0.5) * q

REFS = {
    "sine": st(sine()), "saw": st(saw()), "naive saw": st(naive_saw()), "sine clipped hard": st(np.clip(sine(a=1), -0.3, 0.3)),
    "sine at 8 levels": st(quant(sine(), 8)), "FM bell, ratio 1.4": st(0.5 * np.sin(2 * np.pi * f0 * t + 3 * np.sin(2 * np.pi * f0 * 1.4 * t))), "two sines summed then rectified": st(np.abs(sine(a=0.3) + sine(275, 0.3))),
    "two sines each rectified": st(np.abs(sine(a=0.3)) + np.abs(sine(275, 0.3))),
    "two sines": st(sine(a=0.3) + sine(275, 0.3)),
    "a line (one signal both ears)": st(saw()), "opposite ears": st(saw(), -saw()),
    "quadrature": st(sine(), sine(ph=np.pi / 2)),
    "saw turned 45 degrees": None, "saw with a partial added at 1 kHz, -20 dB": st(saw() + 0.04 * np.sin(2 * np.pi * 1000 * t)),
}
s1 = saw(); s2 = np.interp(t - 1 / (8 * f0), t, s1)
REFS["saw, its left an eighth behind"] = st(s2, s1)
c, s = np.cos(np.pi / 4), np.sin(np.pi / 4)
REFS["saw turned 45 degrees"] = st(s2 * c - s1 * s, s2 * s + s1 * c)

def read_all():
    R = {k: v for k, v in REFS.items()}
    out = {}
    for k, x in R.items():
        out[k] = {"stair": C.stair(x, f0)["stair"], "above": C.above(x), "alias": C.alias1(x, f0),
                  "rich": C.richness(x, f0)["rich"], "mono": C.mono_loss(x), "corr": C.correlation(x),
                  "grit": C.chord(x, f0, S.TUNE[2])}
    ref = R["saw, its left an eighth behind"]
    out["added: the turned saw"] = C.added(R["saw turned 45 degrees"], ref)
    out["added: the saw with a partial"] = C.added(R["saw with a partial added at 1 kHz, -20 dB"], R["saw"])
    out["added: the saw against itself"] = C.added(R["saw"], R["saw"])
    m = lambda x: np.stack([x.sum(1), x.sum(1)], 1)
    out["comb: the turned saw's mono sum"] = C.comb_change(R["saw turned 45 degrees"], ref, [f0])
    out["comb: the saw against itself"] = C.comb_change(R["saw"], R["saw"], [f0])
    # the honesty movement: a steady saw, and one gliding a semitone over the hold
    glide = np.sin(2 * np.pi * np.cumsum(f0 * 2 ** (t / C.HELD_END / 12)) / FS)
    steady = saw()
    on = int(C.HELD_ON * FS)
    S.HOLD, S.AFTER = 3.0, 0.5
    out["move: a steady saw"] = S.summary(S.moving(lambda a, b: S.hspec(S.pw(steady[a:b])), len(t), on))["most"]
    out["move: a sine gliding a semitone"] = S.summary(S.moving(lambda a, b: S.hspec(S.pw(glide[a:b])), len(t), on))["most"]
    return out

def checks(r):
    g = lambda k, m: r[k][m]
    return [
        ("stair: the sine at 8 levels steps (over -45)", g("sine at 8 levels", "stair") > -45),
        ("stair: the sine, the saw and an FM bell do not (-55 or under)",
         g("sine", "stair") <= -55 and g("saw", "stair") <= -55 and g("FM bell, ratio 1.4", "stair") <= -55),
        ("above 10 kHz: the naive saw has it (over -30)", g("naive saw", "above") > -30),
        ("above 10 kHz: the sine has none (-55 or under)", g("sine", "above") <= -55),
        ("alias: the naive saw aliases (over -40)", g("naive saw", "alias") > -40),
        ("alias: the band-limited saw does not (-55 or under)", g("saw", "alias") <= -55),
        ("richness: the saw's harmonics over its fundamental, -1.9 dB within 0.3", abs(g("saw", "rich") + 1.9) < 0.3),
        ("richness: the sine has none (-50 or under)", g("sine", "rich") <= -50),
        ("mono: a line loses nothing (within 0.05 dB)", abs(g("a line (one signal both ears)", "mono")) < 0.05),
        ("mono: opposite ears lose everything (-60 or under)", g("opposite ears", "mono") <= -60),
        ("mono: a quadrature pair loses 3 dB (within 0.1)", abs(g("quadrature", "mono") + 3.01) < 0.1),
        ("correlation: a line is 1, opposite ears -1", g("a line (one signal both ears)", "corr") > 0.999 and g("opposite ears", "corr") < -0.999),
        ("chord grit: summed then rectified is gritty (over -15)", g("two sines summed then rectified", "grit") > -15),
        ("chord grit: each rectified then summed is clean (-50 or under)", g("two sines each rectified", "grit") <= -50),
        ("chord grit: the two sines alone are clean (-50 or under)", g("two sines", "grit") <= -50),
        ("added: a turn adds nothing across both ears (-60 or under)", r["added: the turned saw"] <= -60),
        ("added: the saw against itself, nothing (-60 or under)", r["added: the saw against itself"] <= -60),
        ("added: a partial at -20 dB is found (-26 to -14)", -26 <= r["added: the saw with a partial"] <= -14),
        ("comb: a turn moves a mono-sum harmonic by 3 dB or more", abs(r["comb: the turned saw's mono sum"]) >= 3),
        ("comb: the saw against itself moves nothing (under 0.01 dB)", abs(r["comb: the saw against itself"]) < 0.01),
        ("move: a steady saw does not move (under 0.002)", r["move: a steady saw"] < 0.002),
        ("move: a gliding sine does (over 0.01)", r["move: a sine gliding a semitone"] > 0.01),
    ]

# The nulls for the measures with no switch of their own: the reading replaced by a literal from
# the other side of its threshold. Each check that reads it must then fail.
LITERALS = {"mono": 0.0, "corr": 0.0, "rich": 0.0}

def main():
    real = read_all()
    got = checks(real)
    fails = [n for n, ok in got if not ok]
    for n, ok in got: print("  %s  %s" % ("ok  " if ok else "FAIL", n))
    nulls = []
    # the two switches: every check reading stair, above, alias, grit or added must go red under one of them
    for flag in ("NULL", "NULL_HIGH"):
        setattr(C, flag, True)
        r = read_all()
        setattr(C, flag, False)
        nulls.append((flag, {n: ok for n, ok in checks(r)}))
    # the literals: each check reading mono, correlation or richness, with its reading forced
    for key, lit in LITERALS.items():
        r = json.loads(json.dumps(real))
        for k in r:
            if isinstance(r[k], dict): r[k][key] = lit if key != "mono" else (lit if "opposite" in k else -40.0)
        nulls.append((key, {n: ok for n, ok in checks(r)}))
    # movement: the two references swapped
    r = json.loads(json.dumps(real)); r["comb: the turned saw's mono sum"], r["comb: the saw against itself"] = 0.0, -60.0
    nulls.append(("comb literals", {n: ok for n, ok in checks(r)}))
    r = json.loads(json.dumps(real)); r["move: a steady saw"], r["move: a sine gliding a semitone"] = real["move: a sine gliding a semitone"], real["move: a steady saw"]
    nulls.append(("move swapped", {n: ok for n, ok in checks(r)}))
    reddened = {n: [f for f, res in nulls if not res[n]] for n, _ in got}
    for n, by in reddened.items():
        if not by: fails.append("never red under a null: " + n)
        print("  null  %-72s red under %s" % (n[:72], ", ".join(by) or "NOTHING"))
    json.dump({"readings": real, "checks": [{"name": n, "ok": ok, "red_under": reddened[n]} for n, ok in got], "fails": fails},
              open(os.path.join(HERE, "validate.json"), "w"), indent=1, default=float)
    print("%d checks, %d failures" % (len(got), len(fails)))
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
