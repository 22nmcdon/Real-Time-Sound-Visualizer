"""Round 12, measured for the owner (measure only; nothing changed): why the audience point sounds tinny.

    python3 web/docs/listening/lead-over-bed/piano12/audience12.py     # audience12.json

Neither BiVib (a dummy head at the bench) nor Plath and Bader (a dummy head at the player) recorded an audience position, so the
audience is held to the research's figures: the player 3 to 8, 5 to 12 and 6 to 15 dB under the audience at 2, 4 and 8 kHz
(research-player.md), the lid's treble lobe about 10 dB over the off-lobe (Meyer via Robjohns), and the body (200 to 600 Hz)
carried at a 4 m seat by the hall as much as by the direct sound. Read on the best, long-term third octaves of the phrase and a
held chord from 63 Hz to 10 kHz, each against its own 1 kHz:
- the audience against the player;
- the suspects, each taken out in turn at the audience: the high band (hb off: the Rayleigh weights alone over 1.2 kHz), the
  lid's image and the rim's shadow (removed: neither), and the 250 Hz dip (open minus closed);
- the body against the treble: the power from 200 to 600 Hz against 2 to 8 kHz, for each, beside BiVib's bench and the model's;
- the room: the model has none past the lid's image and round 7's taps (gone with the rebuilt lid); its early decay at the
  audience against the bench's, and against BiVib's room.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano11", "piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common12 as C12, lidrec11 as LR
FS = C12.FS; C = C12.C
BEST = "r12+hb=1200+occ+lid12=open+kk=%.2f+vt=h3" % json.load(open(os.path.join(HERE, "kkcal12.json")))["kk_db"]
TH = [1000 * 2 ** (i / 3) for i in range(-12, 11)]       # 63 Hz to 10 kHz

def thirds(x):
    X = (np.abs(np.fft.rfft(x * np.hanning(len(x))[:, None], axis=0)) ** 2).mean(1); f = np.fft.rfftfreq(len(x), 1 / FS)
    L = np.array([10 * math.log10(X[(f >= c * 2 ** (-1 / 6)) & (f < c * 2 ** (1 / 6))].sum() + 1e-30) for c in TH])
    return L - L[TH.index(1000)]
def body_vs_treble(x, fs):
    X = (np.abs(np.fft.rfft(x * np.hanning(len(x))[:, None], axis=0)) ** 2).mean(1); f = np.fft.rfftfreq(len(x), 1 / fs)
    return 10 * math.log10(X[(f >= 200) & (f < 600)].sum() / X[(f >= 2000) & (f < 8000)].sum())

# ---- the null: pink noise is level in third octaves; white rises 3 dB an octave ----
_w = np.stack([np.random.default_rng(3).standard_normal(4 * FS)] * 2, 1)
assert abs(thirds(_w)[-1] - 10 * math.log10(TH[-1] / 1000)) < 1.5

def main():
    ph = C.phrase(); ch = ([(0.0, 3.0, k, 75) for k in (48, 55, 60, 64, 67, 72)], 3.5)
    AUD = BEST + "+mic=audR"
    V = {"audience": AUD, "player": BEST, "audience, no high band": AUD.replace("+hb=1200", ""), "audience, its high band 6 dB under": AUD + "+hbd=-6",
         "audience, lid removed": AUD.replace("+lid12=open", "+lid12=removed"), "audience, lid closed": AUD.replace("+lid12=open", "+lid12=closed"),
         "audience, round 11's lid": AUD.replace("+lid12=open", "+lid=open")}
    out = {"bands_hz": TH, "spectra": {}, "body_vs_treble_db": {}}
    for nm, m in V.items():
        xp = C12.any_piano(m, ph); xc = C12.any_piano(m, *ch)
        out["spectra"][nm] = {"phrase": thirds(xp).tolist(), "chord": thirds(xc).tolist()}
        out["body_vs_treble_db"][nm] = {"phrase": body_vs_treble(xp, FS), "chord": body_vs_treble(xc, FS)}
        print(nm, {k: round(v, 1) for k, v in out["body_vs_treble_db"][nm].items()}, flush=True)
    # BiVib's bench, the C notes as a stand-in for a phrase (the mean over notes of each note's ratio)
    root = sys.argv[1] if len(sys.argv) > 1 else None
    if root:
        bv = []
        for key in ("C2", "C3", "C4", "C5", "C6"):
            for vel in ("45_55", "100_110"):
                x, fs = LR.read(os.path.join(root, "Grand", "binaural samples", "grand-open", "%s_%s.wav" % (key, vel))); i = LR.onset(x, fs); bv.append(body_vs_treble(x[i:i + 2 * fs], fs))
        mv = [body_vs_treble(C12.any_piano(m, [(0.0, 2.5, n, v)], 2.5)[:2 * FS], FS) for m in (BEST, AUD) for n in (36, 48, 60, 72, 84) for v in (45, 100)]
        out["notes_body_vs_treble_db"] = {"bivib_bench": float(np.mean(bv)), "model_bench": float(np.mean(mv[:10])), "model_audience": float(np.mean(mv[10:]))}
    # the room: the early decay at C4 v100, the audience against the bench
    out["edt_c4"] = {nm: LR.edt(C12.any_piano(m, [(0.0, 6.0, 60, 100)], 6.0), FS) for nm, m in (("bench", BEST), ("audience", AUD))}
    json.dump(out, open(os.path.join(HERE, "audience12.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
