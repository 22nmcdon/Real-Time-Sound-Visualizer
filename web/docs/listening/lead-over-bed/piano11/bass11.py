"""Round 11's darker bass (the owner on round 10's 6R: "the bass feels like it might be a little too bright").

    python3 web/docs/listening/lead-over-bed/piano11/bass11.py      # tables/hr_bs1.txt, hr_bs2.txt, bass11.json

No filter: the research hammer refitted to a darker target. Russell and Rossing's f_max at 1 and 4 m/s (their a v^b) is
scaled by s at and under C2, easing back to theirs by C4, toward the softer end of what voicing spans (their unvoiced soft
hammers had lower f_max; Stulov's makers span 2.7 times in stiffness at one key); each key's felt is solved again as
hammerR.py solves it (power law, Stulov's masses), interpolated as force at 0.5 and 1 mm, scoped to A0-B5. s is bisected so
that the bass's brightness - the energy above 1 kHz in the first 300 ms against all of it, A0, C1, E1 and C2, at 0.5 and
5 m/s, the mean in dB - moves a third and two thirds of the way from round 11's base back to round 10's base (the old
felt). The partials within 40 dB are reported beside it, and where the makers' spread in stiffness alone would take it.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano10", "piano7", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common11 as C11, common10 as C10, hammerR as HR, bass7 as B7, hammer10 as H10
FS = C11.FS
KEYS = (21, 24, 28, 36)

def above(y, cut, t=0.3):
    seg = y[:int(t * FS)] * np.hanning(int(t * FS)); X = np.abs(np.fft.rfft(seg)) ** 2; f = np.fft.rfftfreq(len(seg), 1 / FS)
    return 10 * math.log10(X[f > cut].sum() / X.sum() + 1e-30)
def brightness(any_piano, model):
    """The bass's brightness (dB, the mean of the eight) and its partials within 40 dB, by key and touch."""
    b, n = [], {}
    for k in KEYS:
        for tag, sp in (("pp", 0.5), ("ff", 5.0)):
            y = any_piano(model, [(0.0, 1.5, k, H10.vel_of(sp))], 1.5).mean(1); b.append(above(y, 1000))
            n["%d-%s" % (k, tag)] = B7.bandwidth(y, B7.hz(k))[0]
    return float(np.mean(b)), n

def scaled(name, s):
    fit = {r["note"]: r for r in json.load(open(os.path.join(LOB, "piano10", "hammerR.json")))["rr0"]["fit"]}
    rows = []
    for note, n, a, b in HR.RR:
        sc = s if n <= 16 else 1 + (s - 1) * max(0.0, (40 - n) / 24)
        if sc != 1: K, p, _, _ = HR.solve(n, a * sc, b, hyst=False)
        else: K, p = fit[note]["K"], fit[note]["p"]
        rows.append((n, K * 0.0005 ** p, K * 0.001 ** p))
    ns = np.array([r[0] for r in rows]); l05 = np.log([r[1] for r in rows]); l1 = np.log([r[2] for r in rows])
    with open(os.path.join(C11.TABLES, "hr_%s.txt" % name), "w") as f:
        for n in range(1, 64):
            F05, F1 = math.exp(np.interp(n, ns, l05)), math.exp(np.interp(n, ns, l1)); p = math.log(F1 / F05) / math.log(2)
            f.write("%d %.6g %.4f %.4g %.5f %.5f\n" % (n + 20, F1 / 0.001 ** p, p, 0.0, HR.mass(n), HR.beta(n)))

# ---- the nulls ----
assert abs(above(np.sin(2 * np.pi * 3000 * np.arange(FS) / FS), 1000)) < 0.1, "a 3 kHz tone is all above 1 kHz"

def main():
    old, n_old = brightness(C10.any_piano, "r10")
    new, n_new = brightness(C11.any_piano, "r11")
    out = {"old": {"brightness_db": old, "partials": n_old}, "base": {"brightness_db": new, "partials": n_new}, "steps": {}}
    print("old %.1f dB, base %.1f dB" % (old, new), flush=True)
    for name, frac in (("bs1", 1 / 3), ("bs2", 2 / 3)):
        want = new - frac * (new - old); lo, hi = 0.25, 1.0
        for _ in range(9):
            s = math.sqrt(lo * hi); scaled(name, s); got, _ = brightness(C11.any_piano, "r11+hr=" + name)
            (lo, hi) = (s, hi) if got < want else (lo, s)   # too dark: the scale was too small
        s = math.sqrt(lo * hi); scaled(name, s); got, n = brightness(C11.any_piano, "r11+hr=" + name)
        out["steps"][name] = {"scale": s, "fraction": frac, "brightness_db": got, "want_db": want, "partials": n}
        print(name, "f_max x %.2f: %.1f dB (want %.1f)" % (s, got, want), n, flush=True)
    # The published spread, for scale: Stulov's makers differ 2.7 times in stiffness at one key, and f_max goes as K^(1/(p+1)), p about 2.2.
    s = 2.7 ** (-1 / 3.2); scaled("bsr", s); got, n = brightness(C11.any_piano, "r11+hr=bsr")
    out["makers"] = {"scale": s, "brightness_db": got, "partials": n, "fraction": (new - got) / (new - old)}
    json.dump(out, open(os.path.join(HERE, "bass11.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
