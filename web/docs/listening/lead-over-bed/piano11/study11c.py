"""Round 11's update, the thump and the ladder (8 Dec).

    python3 web/docs/listening/lead-over-bed/piano11/study11c.py    # into results11.json
    python3 web/docs/listening/lead-over-bed/piano11/page11.py      # index.html

The owner: "some sort of thump after every key press ... in 'The Middle' it is super noticeable", which round 11's knock cut did not
touch. The middle run (A3 to E4 and back, 0.45 s a note, mf) is rendered with each part on alone or taken out, its notes held 0.2 s so a
release lands 250 ms before the next strike and the two are read apart. Every note A3 to E4 has its fundamental over 200 Hz, so what is
under 150 Hz in the first 100 ms after a strike is none of the notes' partials: it is read against the whole sound in the same 100 ms, and
against the next 100 ms (held) and the 100 ms after the release. Then Askenfelt's own scale: the knock's spectral peak against the
partials' peak in a note's first 100 ms (his "about 40 dB below the string partials").

And the owner's second rule: the changes as a ladder, base to the best, each rung voiced on its own model, and the best with each change
taken out; each change is still measured on the page, but has no clip of its own over the base.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOB = os.path.dirname(HERE)
for d in ("piano10", "piano9", "piano8", "piano7", "piano6", "piano5", "piano4"): sys.path.insert(0, os.path.join(LOB, d))
sys.path.insert(0, HERE)
import common11 as C11
import fit10 as F
import study10 as S10
import study7 as S7
import study11b as S11B
F.C10 = C11; S10.C10 = C11; S10.H.C10 = C11
C = C11.C; FS = C11.FS
RUN = list(range(57, 65)) + list(range(63, 56, -1))

def band(y, lo=30, hi=150):
    """Zero-phase: a fourth-order high pass at `lo` and a sixteenth-order low pass at `hi` (A3's 220 Hz 27 dB down), as magnitudes."""
    X = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / FS)
    return np.fft.irfft(X / np.sqrt(1 + (lo / np.maximum(f, 1e-9)) ** 8) / np.sqrt(1 + (f / hi) ** 32), len(y))
def e(x, a, b): return float(np.sum(x[int(a * FS):int(b * FS)] ** 2)) + 1e-30
def thump(model, length=0.2):
    ns = [(i * 0.45, length, k, 70) for i, k in enumerate(RUN)]; y = C11.any_piano(model, ns, len(RUN) * 0.45 + 1.5).sum(1); lo = band(y)
    ts = [n[0] for n in ns[1:]]     # the first strike has no release before it to separate
    db = lambda xs: float(np.mean([10 * math.log10(x) for x in xs]))
    return {"onset_db": db([e(lo, t, t + 0.1) / e(y, t, t + 0.1) for t in ts]), "held_db": db([e(lo, t + 0.1, t + 0.2) / e(y, t + 0.1, t + 0.2) for t in ts]),
            "release_db": db([e(lo, t + length, t + length + 0.1) / e(y, t, t + 0.1) for t in ts]), "onset_abs_db": db([e(lo, t, t + 0.1) for t in ts])}
def spec(y, t=0.1):
    n = int(t * FS); X = np.abs(np.fft.rfft(y[:n] * np.hanning(n), 8 * n)); return np.fft.rfftfreq(8 * n, 1 / FS), 20 * np.log10(X + 1e-20)
def askenfelt(kn=""):
    """The partials' spectral peak over the knock's in a note's first 100 ms (Askenfelt 1993: about 40 dB), by key and touch."""
    out = {}
    for k in (48, 57, 60, 64):
        for v in (35, 70, 110):
            f, S = spec(C11.any_piano("r11+kn=-300", [(0.0, 1.5, k, v)], 1.5).sum(1)); _, Q = spec(C11.any_piano("r11" + kn + "+solo=knock", [(0.0, 1.5, k, v)], 1.5).sum(1))
            out["%d-%d" % (k, v)] = {"db": float(S.max() - Q.max()), "knock_hz": float(f[np.argmax(Q)])}
    return out
def ring(model="r11+solo=knock"):
    q = C11.any_piano(model, [(0.0, 1.5, 60, 70)], 1.5).sum(1); env = np.sqrt(np.convolve(q ** 2, np.ones(441) / 441, "same")); i0 = int(env.argmax())
    return {str(d): 1000 * float(np.argmax(env[i0:] < env.max() * 10 ** (-d / 20))) / FS for d in (10, 20, 40)}

# ---- the nulls ----
_t = np.arange(2 * FS) / FS
assert e(band(np.sin(2 * np.pi * 220 * _t)), 0.5, 1.5) / e(np.sin(2 * np.pi * 220 * _t), 0.5, 1.5) < 10 ** (-2.5), "A3's fundamental is not the thump"
assert e(band(np.sin(2 * np.pi * 91 * _t)), 0.5, 1.5) / e(np.sin(2 * np.pi * 91 * _t), 0.5, 1.5) > 0.9, "a 91 Hz knock is"

def main():
    R = json.load(open(os.path.join(HERE, "results11.json"))); D1 = R["models"]["D1"]; BEST = R["models"]["BEST"]
    out = {"parts": {}, "levels": {}, "clips": {}, "fits": {}, "muffle": {}, "evenness": {}}
    PARTS = [("r11", "Everything (the base)"), ("r11+kn=-300", "Without the knock and its board"), ("r11+nolow", "Without the board's modes under 150 Hz"),
             ("r11+kn=-300+nolow", "Without either"), ("r11+solo=knock", "The knock alone"), ("r11+solo=dry", "The strings' direct path alone"),
             ("r11+solo=halo", "The halo alone"), ("r11+noise", "With round 7's key and damper noise")]
    for m, _ in PARTS: out["parts"][m] = thump(m)
    out["parts_labels"] = PARTS
    LV = [("r11", "As now"), ("r11+kn=-6", "Halved (-6 dB)"), ("r11+kn=-15", "At Askenfelt's level (-15 dB)"), ("r11+kn=-300", "Gone")]
    for m, _ in LV: out["levels"][m] = thump(m)
    out["levels_labels"] = LV
    out["askenfelt"] = {"r11": askenfelt(), "r11+kn=-9": askenfelt("+kn=-9"), "r11+kn=-15": askenfelt("+kn=-15")}
    out["ring_ms"] = ring()
    print("thump", json.dumps(out["parts"])[:600], flush=True)
    def save():   # after each stage, so a page can be built from what is done (a container restart lost a run at its last rungs)
        R = json.load(open(os.path.join(HERE, "results11.json"))); R["thump11"] = out
        json.dump(R, open(os.path.join(HERE, "results11.json"), "w"), indent=1, default=float)
    S7.C7.AUDIO = C11.AUDIO
    ph = C.phrase()
    def put(cid, x, label, kind, what, target): out["clips"][cid] = S7.clip(cid, S7.safe(x, target), label, kind, what=what)
    def pair(prefix, m, label):
        ns, secs = S10.middle_run(70); put(prefix + "-mid", C11.any_piano(m, ns, secs), label, "midmf", "The middle, mf", -29)
        put(prefix + "-ph", C11.any_piano(m, ph), label, "alone", "The phrase", -23)
    # The owner chose the bass a third darker (bs1): the base from here, the thump's clips included. The thump is the knock, so its
    # ladder is the knock's level on that base, on the base's voicing as round 11's knock levels were heard.
    NB = "r11+hr=bs1"; out["base"] = NB
    for i, (m, label) in enumerate(LV): pair("th%d" % i, m.replace("r11", NB) + "+vt=vbs1", label)
    # The key noise, heard as the owner asked: the knock at the diagnosis's level, then placed by key, then the key and damper noise,
    # then that noise 6 dB louder.
    KB = NB + "+kn=-15"
    KL = [(KB, "The knock at Askenfelt's level (-15 dB)"), (KB + "+kp", "+ placed by key"), (KB + "+kp+noise", "+ key and damper noise"),
          (KB + "+kp+noise+noise6", "+ the key noise 6 dB louder")]
    for i, (m, label) in enumerate(KL): pair("kn%d" % i, m + "+vt=vbs1", label)
    out["key_labels"] = KL
    out["key_parts"] = {m: thump(m + "+vt=vbs1") for m, _ in KL}
    save(); print("thump saved", flush=True)
    # The ladder on the new base, each rung voiced on its own model; the knock at -15 dB throughout (the thump the diagnosis allows).
    dd = D1.split("r11")[1]                     # the direct path demoted, with the board made up
    L1 = KB + dd; L2 = L1 + "+rad=sg"; L3 = L2 + "+mic=playerR"; L4 = L3 + "+lid=open"; L5 = L4 + "+kp"; L6 = L5 + "+noise"
    rungs = [("n0", KB, "Base: the bass a third darker, the knock at -15 dB"), ("n1", L1, "+ the direct path demoted (1)"), ("n2", L2, "+ the board's radiation (2)"),
             ("n3", L3, "+ at the player (3b)"), ("n4", L4, "+ the lid open (4)"), ("n5", L5, "+ the knock placed by key (5)"), ("n6", L6, "+ key and damper noise: the best")]
    minus = [("y1", L6.replace(dd, ""), "The best without 1 (the direct path as it was)"), ("y2", L6.replace("+rad=sg", "").replace("+mic=playerR", "+mic=player"), "The best without 2 (the radiation)"),
             ("y3", L6.replace("+mic=playerR", ""), "The best without 3b (no listening point)"), ("y4", L6.replace("+lid=open", ""), "The best without 4 (round 7's reflections, not the lid)"),
             ("y5", L6.replace("+kp", ""), "The best without 5 (the knock not placed)"), ("y6", L5, "The best without the key and damper noise")]
    ladder = []
    for nm, m, label in rungs + minus:
        # The player's weights with the radiation are mic_playerR (plate11.py), so the best without 2 hears the player's plain ones; the base is
        # voiced on itself, since the knock at -15 dB moves soft notes' loudness (on round 11's base voicing it read a 4.1 dB step at 40).
        vt = {"y6": "n5", "y2": "y2p"}.get(nm, nm)   # y2p: y2 refitted at the plain weights (vt_y2 was fitted at the radiated ones)
        if not os.path.exists(os.path.join(C11.TABLES, "vt_%s.txt" % vt)): out["fits"][vt] = F.fit_voicing(m, vt)
        full = m + "+vt=" + vt; ladder.append((nm, full, label))
        pair("la-" + nm, full, label)
        out["muffle"][full] = S11B.muffle(C11.any_piano, full); out["evenness"][full] = S10.evenness(full, vels=(40, 64, 110))
        print("rung", nm, full, flush=True)
        out["ladder"] = ladder; save()
    R = json.load(open(os.path.join(HERE, "results11.json"))); R["thump11"] = out
    json.dump(R, open(os.path.join(HERE, "results11.json"), "w"), indent=1, default=float)
    print("done", flush=True)

if __name__ == "__main__":
    main()
