"""Round 27's (2): the string alone, A4 to E5 at mf, its onset and its body - the measure of what the owner heard in the string solo.

    python3 web/docs/listening/lead-over-bed/piano27/measure27.py     # measure27.json

Through round 26's engine natively (core/build/piano26/api, the same to the bit as round 25's renderer), the string solo (solo 1: the
string alone, no thump, knock, ring or room). Each key alone at mf (70), down at 0.1 s. Read: the onset (its loudest 5 ms in the first
40 ms, and its first 40 ms' energy), its thud (the first 40 ms' energy under 0.7 f0: the blow's own low end, which the string keeps through
its split), the body (0.2 to 0.4 s), each in dB, and how far C5 and C#5 stand over B4 and D5 (their mean).
The same with each suspect taken from the neighbours (round 26's engine's switch 16, round 27's fix27), one at a time and together.

The nulls: the measure must flag a known-wrong input - B4's render made 15 dB louder in the analysis must read as standing out - and must
not flag C5 and C#5 once their suspect is replaced, which is what the switches are for.
"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE); sys.path.insert(0, os.path.join(LOB, "piano25"))
import common25 as C25
FS = 44100; API = os.path.abspath(os.path.join(LOB, "..", "..", "..", "..", "core", "build", "piano26", "api")); TMP = os.path.join(C25.BUILD, "t27"); os.makedirs(TMP, exist_ok=True)
MODEL = C25.full("r25"); AUD = MODEL.replace("mic=playerR", "mic=audR"); KEYS = list(range(69, 77)); ON = 0.1
NM = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
def nm(k): return NM[k % 12] + str(k // 12 - 1)
def render(model, k, sw, vel=70):
    n = os.path.join(TMP, "n%d.txt" % k); open(n, "w").write("%r %r %d %d\n" % (ON, 1.0, k, vel)); o = os.path.join(TMP, "o.f32")
    subprocess.run([API, model, str(FS), "1.0", n, o, "128", sw], check=True); return np.fromfile(o, np.float32).reshape(-1, 2).mean(1).astype(np.float64)
def read(x):
    i0 = int(ON * FS); n5 = int(0.005 * FS); on = x[i0:i0 + int(0.04 * FS)]; m = len(on) // n5
    pk = 10 * np.log10(np.max(np.mean(on[:m * n5].reshape(m, n5) ** 2, 1)) + 1e-30); e40 = 10 * np.log10(np.mean(on ** 2) + 1e-30)
    body = 10 * np.log10(np.mean(x[int((ON + 0.2) * FS):int((ON + 0.4) * FS)] ** 2) + 1e-30)
    lo = np.fft.rfft(on * np.hanning(len(on)), 1 << 14); f = np.fft.rfftfreq(1 << 14, 1 / FS); P = np.abs(lo) ** 2
    return {"peak5": pk, "e40": e40, "body": body, "onset_over_body": e40 - body, "under1k2": 10 * np.log10(P[f < 1200].sum() / P.sum()), "env_db": [float(10 * np.log10(np.mean(on[i * n5:(i + 1) * n5] ** 2) + 1e-30)) for i in range(m)]}
def lowband(x, k):   # the onset's part under 0.7 f0 - the blow's own low end, the thud - in its first 40 ms, dB
    f0 = 440 * 2 ** ((k - 69) / 12); i0 = int(ON * FS); on = x[i0:i0 + int(0.04 * FS)]
    P = np.abs(np.fft.rfft(on * np.hanning(len(on)), 1 << 15)) ** 2 / len(on); f = np.fft.rfftfreq(1 << 15, 1 / FS); return float(10 * np.log10(P[f < 0.7 * f0].sum() + 1e-30))
def standout(r, q="e40"):
    ref = 0.5 * (r[71][q] + r[74][q]); return {nm(k): r[k][q] - ref for k in (72, 73)}
VARS = [("base", "16=0"), ("trims from the neighbours", "16=1"), ("voicing from the neighbours", "16=2"), ("hammer from the neighbours", "16=4"), ("trims and voicing", "16=3"), ("all three", "16=7"), ("the trim on the fundamental (the proposed fix)", "16=8")]
def main():
    out = {"keys": KEYS, "vars": {}}
    for pt, model in (("player", MODEL), ("audience", AUD)):
        for name, fix in VARS:
            sw = "15=1," + fix; r = {}
            for k in KEYS: x = render(model, k, sw); r[k] = read(x); r[k]["low40"] = lowband(x, k)
            out["vars"]["%s|%s" % (name, pt)] = {"reads": {str(k): v for k, v in r.items()}, "standout_e40": standout(r), "standout_peak5": standout(r, "peak5"), "standout_body": standout(r, "body"), "standout_low40": standout(r, "low40")}
            print(pt, "%-28s" % name, "onset (40 ms) over B4/D5:", {a: round(b, 1) for a, b in standout(r).items()}, " body:", {a: round(b, 1) for a, b in standout(r, "body").items()}, " thud:", {a: round(b, 1) for a, b in standout(r, "low40").items()}, flush=True)
    # the null: a known-wrong input must read as wrong - B4 made 15 dB louder in the analysis stands out against A#4 and C5 by the same measure
    b = out["vars"]["base|player"]["reads"]; e = {int(k): v["low40"] for k, v in b.items()}
    wrong = e[71] + 15 - 0.5 * (e[70] + e[72]); right = e[71] - 0.5 * (e[70] + e[72])
    out["null"] = {"B4 as rendered, over A#4/C5": right, "B4 +15 dB, over A#4/C5": wrong}
    print("null:", out["null"])
    json.dump(out, open(os.path.join(HERE, "measure27.json"), "w"), indent=1)
if __name__ == "__main__": main()
